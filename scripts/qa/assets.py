from pathlib import Path

from PIL import Image


REQUIRED_ASSETS = {
    "assets/logo.png": {
        "size": (512, 512),
        "max_bytes": 256 * 1024,
    },
    "assets/banner.png": {
        "size": (1536, 512),
        "max_bytes": 1024 * 1024,
    },
}


def check(root: Path) -> list[str]:
    """Validate required graphical assets."""
    root = root.resolve()
    errors = []

    for filename, rules in REQUIRED_ASSETS.items():
        path = root / filename

        try:
            if not path.resolve().is_relative_to(root):
                errors.append(f"Unsafe asset: {filename}")
                continue

            if path.is_symlink():
                errors.append(f"Symbolic link: {filename}")
                continue

            if not path.is_file():
                errors.append(f"Missing asset: {filename}")
                continue

            if path.stat().st_size > rules["max_bytes"]:
                errors.append(f"Asset too large: {filename}")
                continue

            with Image.open(path) as image:
                if image.format != "PNG":
                    errors.append(f"Invalid format: {filename}")
                    continue

                if image.size != rules["size"]:
                    errors.append(f"Invalid dimensions: {filename}")
                    continue

                if image.mode != "RGB":
                    errors.append(f"Invalid color mode: {filename}")

                image.verify()

            with Image.open(path) as image:
                image.load()

                if image.getexif():
                    errors.append(f"EXIF detected: {filename}")

                if image.info:
                    errors.append(f"Metadata detected: {filename}")

        except (
            OSError,
            ValueError,
            RuntimeError,
            SyntaxError,
            Image.DecompressionBombError,
        ):
            errors.append(f"Invalid or unreadable asset: {filename}")

    return errors
