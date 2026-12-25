import re
from dataclasses import dataclass


@dataclass(frozen=True)
class KnowledgeChunk:
    heading_path: tuple[str, ...]
    text: str


def _split_long_text(text: str, max_chars: int) -> list[str]:
    """Split long text at word boundaries without dropping words."""
    words = text.split()
    parts: list[str] = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()

        if current and len(candidate) > max_chars:
            parts.append(current)
            current = word
        else:
            current = candidate

    if current:
        parts.append(current)

    return parts


def chunk_markdown(markdown: str, max_chars: int = 900) -> list[KnowledgeChunk]:
    """Split Markdown into size-limited chunks while preserving heading paths."""
    if max_chars < 100:
        raise ValueError("max_chars must be at least 100")

    heading_stack: list[str] = []
    chunks: list[KnowledgeChunk] = []
    paragraph_lines: list[str] = []

    def flush_paragraph() -> None:
        if not paragraph_lines:
            return

        paragraph = " ".join(line.strip() for line in paragraph_lines).strip()
        paragraph_lines.clear()

        if not paragraph:
            return

        heading_path = tuple(heading_stack)
        heading_prefix = " / ".join(heading_path)
        prefix = f"{heading_prefix}\n" if heading_prefix else ""
        body_limit = max(1, max_chars - len(prefix))

        for part in _split_long_text(paragraph, body_limit):
            chunks.append(
                KnowledgeChunk(
                    heading_path=heading_path,
                    text=f"{prefix}{part}".strip(),
                )
            )

    for line in markdown.splitlines():
        heading_match = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)

        if heading_match:
            flush_paragraph()
            level = len(heading_match.group(1))
            title = heading_match.group(2).strip()

            heading_stack[:] = heading_stack[: level - 1]
            heading_stack.append(title)
        elif line.strip():
            paragraph_lines.append(line)
        else:
            flush_paragraph()

    flush_paragraph()
    return chunks
