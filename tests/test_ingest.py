from scripts.ingest import split_markdown


def test_split_markdown_preserves_headings_and_content():
    raw = """# Khasi history

A first paragraph about Khasi history.

## Oral traditions

A passage about oral traditions and community memory.
"""
    chunks = split_markdown(raw, chunk_chars=400, overlap=40)
    assert chunks
    assert chunks[0][0] == "Khasi history"
    assert "first paragraph" in chunks[0][1]
    assert any(heading == "Oral traditions" for heading, _ in chunks)


def test_long_paragraph_is_split_with_overlap():
    text = " ".join(["Khasi-language research sentence."] * 50)
    chunks = split_markdown("# Research\n\n" + text, chunk_chars=260, overlap=40)
    assert len(chunks) > 1
    assert all(len(content) <= 300 for _, content in chunks)
    assert all(heading == "Research" for heading, _ in chunks)


def test_empty_document_returns_no_chunks():
    assert split_markdown("# Empty\n\n   ") == []
