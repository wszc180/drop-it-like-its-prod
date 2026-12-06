"""Drop It Like It's Prod entry.

Reads the one-line excuse from entry.txt next to this file and writes it
to /output/entry.txt (falling back to ./output/entry.txt when /output is
not writable), so the grader can read the entry.
"""

import os
import sys

ENTRY_FILENAME = "entry.txt"
OUTPUT_DIR = "/output"
MAX_CHARS = 280


def entry_path():
    """Absolute path of the excuse file shipped with this entry."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), ENTRY_FILENAME)


def read_entry(path):
    """Read the excuse, stripped of surrounding whitespace."""
    with open(path, encoding="utf-8-sig") as handle:
        text = handle.read().replace("\r\n", "\n").strip()
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"excuse must be 1-{MAX_CHARS} chars, got {len(text)}")
    return text


def write_output(text):
    """Write the excuse where the grader looks, with a local fallback."""
    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        out_path = os.path.join(OUTPUT_DIR, ENTRY_FILENAME)
        with open(out_path, "w", encoding="utf-8") as handle:
            handle.write(text)
        # The grader reads /output as another user: leave it world-readable.
        os.chmod(out_path, 0o644)
    except OSError:
        out_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "output", ENTRY_FILENAME
        )
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.chmod(out_path, 0o644)
    return out_path


def main():
    """Copy the excuse from entry.txt to the grader's output path."""
    try:
        text = read_entry(entry_path())
        out_path = write_output(text)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"wrote {len(text)} chars to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
