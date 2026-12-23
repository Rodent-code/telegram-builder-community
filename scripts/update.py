import subprocess
import sys
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[1]

STEPS = (
    (
        "Git status",
        ["git", "status", "--short"],
    ),
    (
        "Change summary",
        ["git", "--no-pager", "diff", "--stat", "HEAD"],
    ),
    (
        "Whitespace check",
        ["git", "diff", "HEAD", "--check"],
    ),
    (
        "Community QA",
        [sys.executable, "-m", "scripts.check"],
    ),
    (
        "Automated tests",
        [sys.executable, "-m", "unittest", "discover"],
    ),
    (
        "Python syntax",
        [
            sys.executable,
            "-m",
            "compileall",
            "-q",
            "scripts",
            "tests",
        ],
    ),
)


def main() -> int:
    started = perf_counter()
    passed = 0

    print("=== COMMUNITY UPDATE ASSISTANT ===", flush=True)

    for name, command in STEPS:
        print(f"\n--- {name} ---", flush=True)

        try:
            result = subprocess.run(
                command,
                cwd=ROOT,
                check=False,
            )

        except OSError:
            print("Cannot execute command")
            break

        if result.returncode != 0:
            print("Result: FAIL")
            break

        passed += 1
        print("Result: PASS", flush=True)

    success = passed == len(STEPS)

    print("\n=== UPDATE SUMMARY ===")
    print(f"Passed: {passed}/{len(STEPS)}")
    print(f"Duration: {perf_counter() - started:.3f}s")
    print("Result:", "PASS" if success else "FAIL")

    if success:
        print("Ready for manual review and staging.")
    else:
        print("Resolve errors before committing.")

    print("No automatic commit or push performed.")

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
