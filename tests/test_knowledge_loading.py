from pathlib import Path

import pytest

from app.ingestion.loader import load_markdown


PROJECT_ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE_FILE = PROJECT_ROOT / "knowledge" / "org_info.md"


def test_knowledge_file_loads_as_utf8_markdown() -> None:
    content = load_markdown(KNOWLEDGE_FILE)

    assert content.startswith("# مركز متطوعي لمسة وفاء الشبابي")
    assert len(content) > 500


def test_knowledge_file_contains_core_facts() -> None:
    content = load_markdown(KNOWLEDGE_FILE)

    expected_facts = [
        "سنة التأسيس:** 2013",
        "قطاع غزة",
        "## الرؤية",
        "## الرسالة",
        "## التواصل",
        "lamsetwafa.org@gmail.com",
    ]

    for fact in expected_facts:
        assert fact in content, f"Knowledge file is missing: {fact}"


def test_missing_markdown_file_raises_error() -> None:
    missing_file = PROJECT_ROOT / "knowledge" / "missing.md"

    with pytest.raises(FileNotFoundError):
        load_markdown(missing_file)


def test_non_markdown_file_is_rejected() -> None:
    text_file = PROJECT_ROOT / "knowledge" / "notes.txt"

    with pytest.raises(ValueError):
        load_markdown(text_file)