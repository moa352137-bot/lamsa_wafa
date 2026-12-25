from app.ingestion.chunker import chunk_markdown


def test_chunks_keep_section_heading() -> None:
    markdown = "# المركز\n\n## الرؤية\n\nمجتمع متماسك وفاعل.\n"
    chunks = chunk_markdown(markdown)

    assert len(chunks) == 1
    assert chunks[0].heading_path == ("المركز", "الرؤية")
    assert "مجتمع متماسك وفاعل." in chunks[0].text


def test_long_paragraph_is_split_without_losing_words() -> None:
    words = ["كلمة"] * 120
    paragraph = " ".join(words)
    chunks = chunk_markdown(f"# اختبار\n\n{paragraph}", max_chars=100)

    reconstructed_words = " ".join(
        chunk.text.split("\n", 1)[1] for chunk in chunks
    ).split()

    assert len(chunks) > 1
    assert reconstructed_words == words
    assert all(len(chunk.text) <= 100 for chunk in chunks)


def test_subheading_keeps_parent_heading() -> None:
    markdown = "# المركز\n\n## البرامج\n\n### التعليم\n\nدورات تعليمية.\n"
    chunks = chunk_markdown(markdown)

    assert chunks[0].heading_path == ("المركز", "البرامج", "التعليم")