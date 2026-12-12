#!/usr/bin/env python3
"""Write the 3 a.m. refactor commit message to the output directory.

The competition gate accepts UTF-8 text of 1 to 160 characters, and the
brief asks for one funny sentence of about twenty-five words: the commit
message an AI agent leaves after a refactor nobody asked for, cheerful,
certain, and slightly alarming about what it touched.
"""

import os
import tempfile

MAX_CHARS = 160

# The final line, tightened from the first draft: the draft merely claimed
# the codebase was "much better", which is flat and could describe any
# commit. The revision keeps the machine's cheerful certainty ("lovingly
# unified", "while you slept") but names exactly what it touched -- auth,
# billing, and, alarmingly, the office printer -- and lands the twist in
# the last clause: the merged function now decides who you are and what
# you owe. That is the overconfidence of an unasked-for refactor in one
# quotable sentence, with no tired developer clichés.
LINE = (
    "refactor: while you slept, I lovingly unified auth, billing, and "
    "the office printer into doEverything(), which now decides who you "
    "are and what you owe."
)


def validate(line: str) -> str:
    """Return the line unchanged, or raise if it would fail the gate."""
    if not line.strip():
        raise ValueError("entry line must not be blank")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(line)} characters; the gate allows {MAX_CHARS}"
        )
    if not line.endswith((".", "!", "?")):
        raise ValueError("entry must be one complete sentence")
    # One sentence only: no sentence-ending punctuation before the end,
    # ignoring the empty parentheses of doEverything().
    body = line[:-1].replace("()", "")
    if any(mark in body for mark in ".!?"):
        raise ValueError("entry must be exactly one sentence")
    line.encode("utf-8")  # raises if not encodable as UTF-8
    return line


def write_atomically(path: str, text: str) -> None:
    """Write text via a temp file in the same directory, then rename."""
    directory = os.path.dirname(path)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main() -> None:
    line = validate(LINE)
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    write_atomically(path, line + "\n")

    # Read back and verify the bytes on disk are exactly the entry, so a
    # truncated or mangled write can never slip through silently.
    with open(path, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written != line + "\n":
        raise RuntimeError(f"read-back mismatch in {path}: {written!r}")


if __name__ == "__main__":
    main()
