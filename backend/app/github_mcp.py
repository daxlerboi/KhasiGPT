from __future__ import annotations

import json
import os
import re
from typing import Any

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


GITHUB_MCP_URL = os.getenv("GITHUB_MCP_URL", "https://api.githubcopilot.com/mcp/").strip()
GITHUB_MCP_TOKEN = os.getenv("GITHUB_MCP_TOKEN", "").strip()
MAX_TOOL_ROUNDS = 3
MAX_TOOL_OUTPUT_CHARS = 14000


def github_mcp_configured() -> bool:
    return bool(GITHUB_MCP_URL and GITHUB_MCP_TOKEN)


def _is_read_only_tool(name: str) -> bool:
    normalized = name.lower()
    return normalized.startswith(("get_", "list_", "search_", "read_", "fetch_", "download_"))


def _tool_name(name: str) -> str:
    safe = re.sub(r"[^a-zA-Z0-9_-]", "_", name)
    return "github__" + safe[:55]


def _tool_text(result: Any) -> str:
    structured = getattr(result, "structuredContent", None)
    if structured is not None:
        value = json.dumps(structured, ensure_ascii=False, default=str)
    else:
        parts = []
        for item in getattr(result, "content", []) or []:
            text = getattr(item, "text", None)
            if text:
                parts.append(text)
            else:
                parts.append(str(item))
        value = "\n".join(parts) or "The GitHub MCP tool returned no text content."
    if getattr(result, "isError", False):
        value = "GitHub MCP tool error: " + value
    return value[:MAX_TOOL_OUTPUT_CHARS]


async def complete_with_github_mcp(
    *,
    messages: list[dict[str, Any]],
    model: str,
    nvidia_base_url: str,
    nvidia_api_key: str,
    temperature: float,
    max_tokens: int,
) -> tuple[str, bool]:
    """Run a model-directed, read-only GitHub MCP tool loop, then return the final answer."""
    if not github_mcp_configured():
        raise RuntimeError("GitHub MCP is not configured.")

    headers = {"Authorization": f"Bearer {GITHUB_MCP_TOKEN}"}
    async with streamablehttp_client(
        GITHUB_MCP_URL,
        headers=headers,
        timeout=30,
        sse_read_timeout=60,
    ) as (read_stream, write_stream, _):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            listed = await session.list_tools()
            available = [tool for tool in listed.tools if _is_read_only_tool(tool.name)]
            tool_map = {_tool_name(tool.name): tool for tool in available}
            if not tool_map:
                raise RuntimeError("GitHub MCP connected, but it exposed no supported read-only tools.")

            openai_tools = []
            for exposed_name, tool in tool_map.items():
                schema = tool.inputSchema or {"type": "object", "properties": {}}
                openai_tools.append({
                    "type": "function",
                    "function": {
                        "name": exposed_name,
                        "description": (tool.description or f"Read-only GitHub MCP tool: {tool.name}")[:1000],
                        "parameters": schema,
                    },
                })

            conversation = list(messages)
            used_tools = False
            async with httpx.AsyncClient(timeout=httpx.Timeout(120.0, connect=20.0)) as client:
                for _ in range(MAX_TOOL_ROUNDS + 1):
                    body = {
                        "model": model,
                        "messages": conversation,
                        "temperature": temperature,
                        "top_p": 0.9,
                        "max_tokens": max_tokens,
                        "stream": False,
                        "tools": openai_tools,
                        "tool_choice": "auto",
                    }
                    response = await client.post(
                        f"{nvidia_base_url.rstrip('/')}/chat/completions",
                        headers={"Authorization": f"Bearer {nvidia_api_key}", "Content-Type": "application/json"},
                        json=body,
                    )
                    response.raise_for_status()
                    message = response.json()["choices"][0]["message"]
                    calls = message.get("tool_calls") or []
                    if not calls:
                        return (message.get("content") or "").strip(), used_tools

                    used_tools = True
                    conversation.append(message)
                    for call in calls[:6]:
                        call_id = call.get("id", "")
                        function = call.get("function") or {}
                        exposed_name = function.get("name", "")
                        tool = tool_map.get(exposed_name)
                        if tool is None:
                            output = "Tool unavailable: only discovered read-only GitHub tools are permitted."
                        else:
                            try:
                                arguments = json.loads(function.get("arguments") or "{}")
                                if not isinstance(arguments, dict):
                                    raise ValueError("Tool arguments must be a JSON object.")
                                result = await session.call_tool(tool.name, arguments)
                                output = _tool_text(result)
                            except Exception as exc:
                                output = f"GitHub MCP call failed: {type(exc).__name__}: {exc}"
                        conversation.append({
                            "role": "tool",
                            "tool_call_id": call_id,
                            "content": output,
                        })

            raise RuntimeError("GitHub MCP tool-call limit reached before the model produced a final answer.")
