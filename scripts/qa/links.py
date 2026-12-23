import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

from .documents import REQUIRED_DOCUMENTS


LINK_PATTERN = re.compile(
    r"!?\[[^\]]*\]\(([^)]+)\)"
)


def check(root: Path) -> list[str]:
    """Validate local Markdown links."""
    root = root.resolve()
    errors = []

    for filename in REQUIRED_DOCUMENTS:
        document = root / filename

        try:
            if not document.resolve().is_relative_to(root):
                errors.append(f"Unsafe document: {filename}")
                continue

            if document.is_symlink() or not document.is_file():
                errors.append(f"Unavailable document: {filename}")
                continue

            content = document.read_text(encoding="utf-8")

        except (OSError, UnicodeError, RuntimeError):
            errors.append(f"Cannot read document: {filename}")
            continue

        for match in LINK_PATTERN.finditer(content):
            target = match.group(1).strip()

            try:
                parsed = urlsplit(target)

                if parsed.scheme or parsed.netloc:
                    continue

                relative_path = unquote(parsed.path)

                if not relative_path:
                    continue

                destination = (
                    document.parent / relative_path
                ).resolve()

                if not destination.is_relative_to(root):
                    errors.append(
                        f"{filename}: Unsafe link: {target}"
                    )
                    continue

                if not destination.exists():
                    errors.append(
                        f"{filename}: Broken link: {target}"
                    )

            except (OSError, ValueError, RuntimeError):
                errors.append(
                    f"{filename}: Invalid link: {target}"
                )

    return errors
