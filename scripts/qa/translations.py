import re
from collections import Counter
from pathlib import Path

from .documents import DOCUMENT_PAIRS


HEADING_PATTERN = re.compile(
    r"^(#{1,6})[ \t]+\S",
    re.MULTILINE,
)

TABLE_DOCUMENTS = {
    "docs/en/ROADMAP.md",
    "docs/en/STATUS.md",
    "devlog/en/0002-core-foundation.md",
}


def get_headings(content: str) -> Counter:
    """Count Markdown headings by level."""
    return Counter(
        len(match.group(1))
        for match in HEADING_PATTERN.finditer(content)
    )


def get_table_rows(content: str) -> list[str]:
    """Extract Markdown table rows."""
    return [
        line.strip()
        for line in content.splitlines()
        if line.strip().startswith("|")
    ]


def check(root: Path) -> list[str]:
    """Validate consistency between language versions."""
    root = root.resolve()
    errors = []

    for en_name, ru_name in DOCUMENT_PAIRS:
        en_path = root / en_name
        ru_path = root / ru_name

        try:
            for path in (en_path, ru_path):
                if (
                    not path.resolve().is_relative_to(root)
                    or path.is_symlink()
                    or not path.is_file()
                ):
                    raise ValueError("Unavailable or unsafe document")

            en_content = en_path.read_text(encoding="utf-8")
            ru_content = ru_path.read_text(encoding="utf-8")

        except (OSError, UnicodeError, ValueError, RuntimeError):
            errors.append(
                f"Cannot compare: {en_name} / {ru_name}"
            )
            continue

        en_headings = get_headings(en_content)
        ru_headings = get_headings(ru_content)

        if en_headings != ru_headings:
            errors.append(
                f"Heading mismatch: {en_name} / {ru_name}"
            )

        if en_name in TABLE_DOCUMENTS:
            en_rows = get_table_rows(en_content)
            ru_rows = get_table_rows(ru_content)

            if not en_rows or not ru_rows:
                errors.append(
                    f"Missing table: {en_name} / {ru_name}"
                )

            elif en_rows != ru_rows:
                errors.append(
                    f"Table mismatch: {en_name} / {ru_name}"
                )

    return errors
