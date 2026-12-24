"""Gradio entry point for the existing KhasiGPT backend.

The FastAPI chat/retrieval implementation remains in backend.app.main;
this file provides the free Hugging Face Gradio Space interface.
"""
from __future__ import annotations

import gradio as gr
import spaces

from backend.app.main import (
    AVAILABLE_MODELS,
    DEFAULT_MODEL,
    ChatMessage,
    ChatRequest,
    chat as backend_chat,
)

LANGUAGES = [
    ("Auto detect", "auto"),
    ("Khasi", "khasi"),
    ("English", "english"),
    ("Khasi + English", "bilingual"),
]


def _text_from_gradio_content(content: object) -> str:
    """Normalize Gradio 5 string content and Gradio 6 content blocks."""
    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict):
                text = block.get("text")
                if isinstance(text, str):
                    parts.append(text)
        return "\n".join(part for part in parts if part.strip()).strip()

    return ""


async def respond(message: str, history: list[dict], model: str, language: str) -> str:
    """Pass Gradio chat turns through the existing KhasiGPT API logic."""
    previous = []
    for item in (history or [])[-20:]:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = _text_from_gradio_content(item.get("content"))
        if role in {"user", "assistant"} and content:
            previous.append(ChatMessage(role=role, content=content))

    result = await backend_chat(
        ChatRequest(
            message=message,
            history=previous,
            model=model or DEFAULT_MODEL,
            language=language or "auto",
        )
    )
    return result["answer"]


with gr.Blocks(title="KhasiGPT") as demo:
    gr.Markdown(
        """
        # 🌿 KhasiGPT
        ### Knowledge, rooted in Khasi.

        Ask questions in Khasi or English. Explore language, history, culture
        and research. Answers use the existing KhasiGPT retrieval and NVIDIA
        inference backend when configured.
        """
    )
    gr.Markdown(
        "Khasi language quality is experimental. Verify important cultural "
        "and historical claims with original sources and knowledgeable community members."
    )
    gr.ChatInterface(
        fn=respond,
        chatbot=gr.Chatbot(height=520),
        additional_inputs=[
            gr.Dropdown(
                choices=AVAILABLE_MODELS,
                value=DEFAULT_MODEL,
                label="Model",
            ),
            gr.Dropdown(
                choices=LANGUAGES,
                value="auto",
                label="Response language",
            ),
        ],
        additional_inputs_accordion="Settings",
        textbox=gr.Textbox(
            placeholder="Ask KhasiGPT anything… / Kylli ïa KhasiGPT…",
            container=False,
            lines=2,
            max_lines=6,
            submit_btn=True,
        ),
        examples=[
            ["What does the current research say about the Khasi language?"],
            ["Khublei! Kumno phi long?"],
            ["Explain Khasi matriliny and distinguish it from matriarchy."],
        ],
        cache_examples=False,
    )
    gr.Markdown(
        "Built by **daxler boi** · Research-grounded Khasi language project"
    )

    # ZeroGPU requires at least one registered @spaces.GPU event handler.
    # KhasiGPT uses external NVIDIA inference, so this hidden no-op never
    # requests a GPU during normal chat usage.
    @spaces.GPU(duration=1)
    def _zerogpu_startup_compatibility() -> None:
        return None

    gr.Button(visible=False).click(
        fn=_zerogpu_startup_compatibility,
        inputs=[],
        outputs=[],
    )


if __name__ == "__main__":
    demo.queue().launch(
        server_name="0.0.0.0",
        server_port=7860,
        theme=gr.themes.Soft(),
    )
