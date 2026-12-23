"""Gradio entry point for the existing KhasiGPT backend.

The FastAPI chat/retrieval implementation remains in backend.app.main;
this file provides the free Hugging Face Gradio Space interface.
"""
from __future__ import annotations

import gradio as gr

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


async def respond(message: str, history: list[dict], model: str, language: str) -> str:
    """Pass Gradio chat turns through the existing KhasiGPT API logic."""
    previous = []
    for item in (history or [])[-20:]:
        role = item.get("role")
        content = item.get("content")
        if role in {"user", "assistant"} and isinstance(content, str) and content.strip():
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


with gr.Blocks(theme=gr.themes.Soft(), title="KhasiGPT") as demo:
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
        type="messages",
        chatbot=gr.Chatbot(type="messages", height=520),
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


if __name__ == "__main__":
    demo.queue().launch(server_name="0.0.0.0", server_port=7860)
