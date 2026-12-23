import re
from pathlib import Path
from urllib.parse import urlsplit

import yaml


REQUIRED_FORMS = (
    ".github/ISSUE_TEMPLATE/bug_report.yml",
    ".github/ISSUE_TEMPLATE/documentation.yml",
)

ALLOWED_TYPES = {
    "markdown",
    "input",
    "textarea",
    "dropdown",
    "checkboxes",
}

ID_PATTERN = re.compile(r"[a-zA-Z0-9_-]+")


def validate_form(data: object) -> list[str]:
    """Validate the structure of an issue form."""
    errors = []

    if not isinstance(data, dict):
        return ["Expected a mapping"]

    for key in ("name", "description", "title"):
        value = data.get(key)

        if not isinstance(value, str) or not value.strip():
            errors.append(f"Invalid or missing field: {key}")

    body = data.get("body")

    if not isinstance(body, list) or not body:
        return errors + ["Invalid form body"]

    ids = set()

    for index, field in enumerate(body, start=1):
        prefix = f"Field {index}"

        if not isinstance(field, dict):
            errors.append(f"{prefix}: Expected a mapping")
            continue

        field_type = field.get("type")

        if (
            not isinstance(field_type, str)
            or field_type not in ALLOWED_TYPES
        ):
            errors.append(f"{prefix}: Invalid field type")
            continue

        attributes = field.get("attributes")

        if not isinstance(attributes, dict):
            errors.append(f"{prefix}: Invalid attributes")
            continue

        if field_type == "markdown":
            value = attributes.get("value")

            if not isinstance(value, str) or not value.strip():
                errors.append(f"{prefix}: Missing markdown value")

            continue

        field_id = field.get("id")

        if (
            not isinstance(field_id, str)
            or not ID_PATTERN.fullmatch(field_id)
        ):
            errors.append(f"{prefix}: Invalid ID")

        elif field_id in ids:
            errors.append(f"{prefix}: Duplicate ID")

        else:
            ids.add(field_id)

        label = attributes.get("label")

        if not isinstance(label, str) or not label.strip():
            errors.append(f"{prefix}: Missing label")

        if field_type in {"dropdown", "checkboxes"}:
            options = attributes.get("options")

            if not isinstance(options, list) or not options:
                errors.append(f"{prefix}: Invalid options")

            else:
                for option in options:
                    if field_type == "dropdown":
                        if (
                            not isinstance(option, str)
                            or not option.strip()
                        ):
                            errors.append(
                                f"{prefix}: Invalid dropdown option"
                            )

                    else:
                        if not isinstance(option, dict):
                            errors.append(
                                f"{prefix}: Invalid checkbox option"
                            )
                            continue

                        label = option.get("label")

                        if not isinstance(label, str) or not label.strip():
                            errors.append(
                                f"{prefix}: Invalid checkbox label"
                            )

                        if not isinstance(
                            option.get("required", False), bool
                        ):
                            errors.append(
                                f"{prefix}: Invalid checkbox validation"
                            )

        validations = field.get("validations", {})

        if not isinstance(validations, dict):
            errors.append(f"{prefix}: Invalid validations")

        elif not isinstance(
            validations.get("required", False), bool
        ):
            errors.append(f"{prefix}: Invalid required value")

    return errors



CONFIG_FILE = ".github/ISSUE_TEMPLATE/config.yml"


def validate_config(data: object) -> list[str]:
    errors = []

    if not isinstance(data, dict):
        return ["Expected a mapping"]

    if data.get("blank_issues_enabled") is not False:
        errors.append("Blank issues must be disabled")

    links = data.get("contact_links")

    if not isinstance(links, list) or not links:
        return errors + ["Invalid contact links"]

    for index, link in enumerate(links, start=1):
        prefix = f"Contact link {index}"

        if not isinstance(link, dict):
            errors.append(f"{prefix}: Expected a mapping")
            continue

        for key in ("name", "url", "about"):
            value = link.get(key)

            if not isinstance(value, str) or not value.strip():
                errors.append(f"{prefix}: Invalid {key}")

        url = link.get("url")

        if isinstance(url, str):
            parsed = urlsplit(url)

            if parsed.scheme != "https" or not parsed.hostname:
                errors.append(f"{prefix}: Invalid HTTPS URL")

    return errors


def check(root: Path) -> list[str]:
    """Validate required GitHub issue forms."""
    root = root.resolve()
    errors = []

    for filename in (*REQUIRED_FORMS, CONFIG_FILE):
        path = root / filename

        try:
            if not path.resolve().is_relative_to(root):
                errors.append(f"Unsafe form: {filename}")
                continue

            if path.is_symlink():
                errors.append(f"Symbolic link: {filename}")
                continue

            if not path.is_file():
                errors.append(f"Missing form: {filename}")
                continue

            data = yaml.safe_load(
                path.read_text(encoding="utf-8")
            )

            validator = (
                validate_config
                if filename == CONFIG_FILE
                else validate_form
            )

            for error in validator(data):
                errors.append(f"{filename}: {error}")

        except yaml.YAMLError:
            errors.append(f"Invalid YAML: {filename}")

        except (OSError, UnicodeError, RuntimeError, ValueError):
            errors.append(f"Cannot read form: {filename}")

    return errors
