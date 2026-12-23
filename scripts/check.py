import sys
from pathlib import Path
from time import perf_counter

if __package__:
    from .qa import (
        documents,
        links,
        translations,
        assets,
        issue_forms,
        privacy,
    )
else:
    from qa import (
        documents,
        links,
        translations,
        assets,
        issue_forms,
        privacy,
    )


ROOT = Path(__file__).resolve().parents[1]

CHECKS = (
    ("Document Checker", documents.check),
    ("Link Checker", links.check),
    ("Translation Checker", translations.check),
    ("Asset Checker", assets.check),
    ("YAML Checker", issue_forms.check),
    ("Privacy Checker", privacy.check),
)


def main() -> int:
    started = perf_counter()
    passed = 0
    failed = 0
    total_errors = 0

    print("=== TELEGRAM BUILDER COMMUNITY QA ===")

    for name, checker in CHECKS:
        check_started = perf_counter()

        print(f"\n--- {name} ---")

        try:
            errors = checker(ROOT)

        except Exception as error:
            errors = [
                f"Unexpected error: {type(error).__name__}"
            ]

        elapsed = perf_counter() - check_started

        if errors:
            failed += 1
            total_errors += len(errors)

            for error in errors:
                print(f"[ERROR] {error}")

            print(f"Result: FAIL ({elapsed:.3f}s)")

        else:
            passed += 1
            print(f"Result: PASS ({elapsed:.3f}s)")

    elapsed = perf_counter() - started

    print("\n=== QA SUMMARY ===")
    print(f"Checks: {len(CHECKS)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Errors: {total_errors}")
    print(f"Duration: {elapsed:.3f}s")
    print("Result:", "FAIL" if failed else "PASS")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
