import re
from pathlib import Path


DOCUMENT_PAIRS = (
    ("README.md", "docs/ru/README.md"),
    ("CONTRIBUTING.md", "docs/ru/CONTRIBUTING.md"),
    ("CODE_OF_CONDUCT.md", "docs/ru/CODE_OF_CONDUCT.md"),
    ("docs/en/ABOUT.md", "docs/ru/ABOUT.md"),
    ("docs/en/ROADMAP.md", "docs/ru/ROADMAP.md"),
    ("docs/en/STATUS.md", "docs/ru/STATUS.md"),
    ("docs/en/FAQ.md", "docs/ru/FAQ.md"),
    ("devlog/en/README.md", "devlog/ru/README.md"),
    (
        "devlog/en/0001-project-foundation.md",
        "devlog/ru/0001-project-foundation.md",
    ),
    (
        "devlog/en/0002-core-foundation.md",
        "devlog/ru/0002-core-foundation.md",
    ),
    (
        "devlog/en/0003-community-infrastructure.md",
        "devlog/ru/0003-community-infrastructure.md",
    ),
)

REQUIRED_DOCUMENTS = tuple(
    filename
    for pair in DOCUMENT_PAIRS
    for filename in pair
)


def check(root: Path) -> list[str]:
    """Validate required Markdown documents."""
    root = root.resolve()
    errors = []

    for filename in REQUIRED_DOCUMENTS:
        path = root / filename

        try:
            if not path.resolve().is_relative_to(root):
                errors.append(f"Unsafe path: {filename}")
                continue

            if path.is_symlink():
                errors.append(f"Symbolic link: {filename}")
                continue

            if not path.is_file():
                errors.append(f"Missing document: {filename}")
                continue

            content = path.read_text(encoding="utf-8")

            if not content.strip():
                errors.append(f"Empty document: {filename}")
                continue

            if not re.search(r"^#\s+\S", content, re.MULTILINE):
                errors.append(f"Missing heading: {filename}")

        except UnicodeDecodeError:
            errors.append(f"Invalid UTF-8: {filename}")

        except (OSError, RuntimeError):
            errors.append(f"Cannot access document: {filename}")

    return errors
