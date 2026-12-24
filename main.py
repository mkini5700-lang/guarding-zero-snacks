#!/usr/bin/env python3
"""Write the one-line fridge excuse to the entry output path.

The bounty gate wants UTF-8 text of 1-100 characters at /output/entry.txt
(or $ENTRY_OUTPUT when set), and the line itself must stay under 15 words.
Both limits are checked before anything is written, and the write is atomic:
a temp file in the target directory, chmod 0644, then os.replace.
"""

import os
import tempfile

LINE = "I hummed all night guarding zero snacks; stop opening me hopefully."
MAX_WORDS = 14  # the brief says under 15 words
MAX_CHARS = 100  # the gate's upper bound for /output/entry.txt


def validate(line: str) -> None:
    if "\n" in line or not line.strip():
        raise ValueError("entry must be one non-empty line")
    if len(line.split()) > MAX_WORDS:
        raise ValueError(f"entry is over {MAX_WORDS} words")
    if len(line) > MAX_CHARS:
        raise ValueError(f"entry is over {MAX_CHARS} characters")


def write_entry(output: str, line: str) -> None:
    directory = os.path.dirname(os.path.abspath(output))
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(line + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, 0o644)
        os.replace(tmp, output)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def main() -> None:
    validate(LINE)
    write_entry(os.environ.get("ENTRY_OUTPUT", "/output/entry.txt"), LINE)


if __name__ == "__main__":
    main()
