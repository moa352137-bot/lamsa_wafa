from pathlib import Path


def load_markdown(file_path: Path) -> str:
    """Read a non-empty Markdown file using UTF-8."""
    file_path = Path(file_path)

    if file_path.suffix.lower() != ".md":
        raise ValueError(f"Expected a Markdown file, got: {file_path.name}")

    content = file_path.read_text(encoding="utf-8").strip()

    if not content:
        raise ValueError(f"Markdown file is empty: {file_path}")

    return content