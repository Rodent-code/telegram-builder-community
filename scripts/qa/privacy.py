import re
import subprocess
from pathlib import Path


PATTERNS = {
    "Telegram token": (
        r"\b\d{6,15}:[A-Za-z0-9_-]{30,}\b"
    ),
    "GitHub token": (
        r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}"
        r"|github_pat_[A-Za-z0-9_]{20,})\b"
    ),
    "Private key": (
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----"
    ),
    "Email address": (
        r"\b[A-Za-z0-9._%+-]+@"
        r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),
    "Private filesystem path": (
        r"/(?:data/data|data/user/0|"
        r"storage/emulated/0|home)/"
    ),
}

ALLOWED_BINARY = {
    "assets/logo.png",
    "assets/banner.png",
}


def find_sensitive(content: str) -> list[str]:
    return [
        category
        for category, pattern in PATTERNS.items()
        if re.search(pattern, content)
    ]


def check(
    root: Path,
    staged: bool = False,
) -> list[str]:
    root = root.resolve()
    errors = []

    command = ["git", "ls-files", "-z"]

    if not staged:
        command.extend([
            "--cached",
            "--others",
            "--exclude-standard",
        ])

    try:
        result = subprocess.check_output(
            command,
            cwd=root,
            stderr=subprocess.DEVNULL,
        )

        files = set(
            result.decode("utf-8").split("\0")
        )
        files.discard("")

    except (OSError, UnicodeError,
            subprocess.CalledProcessError):
        return ["Cannot read Git file list"]

    for filename in sorted(files):
        path = root / filename

        try:
            if not path.resolve().is_relative_to(root):
                errors.append(
                    f"Unsafe path: {filename}"
                )
                continue

            if path.is_symlink():
                errors.append(
                    f"Symbolic link: {filename}"
                )
                continue

            if staged:
                data = subprocess.check_output(
                    ["git", "show", f":{filename}"],
                    cwd=root,
                    stderr=subprocess.DEVNULL,
                )
            else:
                if not path.is_file():
                    errors.append(
                        f"Unavailable file: {filename}"
                    )
                    continue

                data = path.read_bytes()

            if filename in ALLOWED_BINARY:
                continue

            content = data.decode("utf-8")

            for category in find_sensitive(content):
                errors.append(
                    f"{filename}: {category}"
                )

        except UnicodeDecodeError:
            errors.append(
                f"Unexpected binary: {filename}"
            )

        except (OSError, RuntimeError,
                subprocess.CalledProcessError):
            errors.append(
                f"Cannot inspect: {filename}"
            )

    return errors
