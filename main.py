#!/usr/bin/env python3
"""The Honest Excuse — one line, written to /output/entry.txt.

Revision: the first version relied on bare ``assert`` statements for
its checks, which Python strips entirely under ``-O`` and which give
no useful message when they do fire. This version validates
explicitly (raising ``ValueError`` with a reason), verifies the line
survives a UTF-8 encode/decode round-trip unchanged — the em dash
makes that a real check, not a formality — and writes atomically via
a temporary file in the output directory followed by ``os.replace``,
so a crash mid-write can never leave a truncated entry behind. The
written file is then read back and compared byte-for-byte.
"""

import os
import tempfile

LINE = (
    "Sorry I missed the deadline: I spent three days 'almost done,' "
    "refreshing the doc hoping Past Me had finished it overnight "
    "\u2014 Present Me can confirm he hadn't."
)

MAX_CHARS = 280
OUTPUT_PATH = "/output/entry.txt"


def validate(line: str) -> bytes:
    """Return the UTF-8 bytes for ``line`` after checking every rule."""
    if not isinstance(line, str):
        raise ValueError(f"entry must be str, got {type(line).__name__}")
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(
            f"entry must be 1..{MAX_CHARS} characters, got {len(line)}"
        )
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line (no CR/LF)")
    if line != line.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    encoded = line.encode("utf-8")
    if encoded.decode("utf-8") != line:
        raise ValueError("entry does not survive a UTF-8 round-trip")
    return encoded


def main() -> None:
    encoded = validate(LINE)
    out_dir = os.path.dirname(OUTPUT_PATH)
    os.makedirs(out_dir, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(encoded)
            fh.flush()
            os.fsync(fh.fileno())
        # mkstemp creates 0o600; the grader may run as another user.
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, OUTPUT_PATH)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    with open(OUTPUT_PATH, "rb") as fh:
        written = fh.read()
    if written != encoded:
        raise ValueError(
            f"read-back mismatch: wrote {len(encoded)} bytes, "
            f"read {len(written)} bytes"
        )


if __name__ == "__main__":
    main()
