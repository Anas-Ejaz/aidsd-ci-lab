import sys
from pathlib import Path


def matching_test(changed):
    """Return the test file for a changed file, or None if there is none."""
    path = Path(changed.replace("\\", "/"))
    if path.suffix != ".py":
        return None
    if path.parent.name == "tests" and path.name.startswith("test_"):
        test = path
    elif path.parent.name == "app":
        test = Path("tests") / f"test_{path.name}"
    else:
        return None
    return test.as_posix() if test.exists() else None


def build_command(changed_files):
    tests = [matching_test(f) for f in changed_files]
    # any unmapped file (or no files) means the full suite, to be safe
    if not tests or None in tests:
        return "python -m pytest tests"
    return "python -m pytest " + " ".join(sorted(set(tests)))


if __name__ == "__main__":
    print(build_command(sys.argv[1:]))  