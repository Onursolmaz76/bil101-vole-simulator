

import difflib
import os
import subprocess
import sys

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
VOLE = os.path.join(os.path.dirname(TESTS_DIR), "vole.py")


def extra_args(program_path):
    with open(program_path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            text = line.strip()
            if text.upper().startswith("; ARGS:"):
                return text.split(":", 1)[1].split()
    return []


def normalize(text):
    return [line.rstrip() for line in text.strip().splitlines()]


def main():
    names = sorted(f[:-4] for f in os.listdir(TESTS_DIR) if f.endswith(".txt"))
    passed = failed = 0
    for name in names:
        program = os.path.join(TESTS_DIR, name + ".txt")
        expected_path = os.path.join(TESTS_DIR, name + ".expected")
        if not os.path.exists(expected_path):
            print(f"SKIP  {name} (no .expected file)")
            continue
        result = subprocess.run([sys.executable, VOLE, program] + extra_args(program),
                                capture_output=True, text=True, timeout=30)
        with open(expected_path, encoding="utf-8") as handle:
            expected = normalize(handle.read())
        actual = normalize(result.stdout)
        if actual == expected:
            passed += 1
            print(f"PASS  {name}")
        else:
            failed += 1
            print(f"FAIL  {name}")
            for line in difflib.unified_diff(expected, actual, "expected", "actual", lineterm=""):
                print("      " + line)
    print(f"\n{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
