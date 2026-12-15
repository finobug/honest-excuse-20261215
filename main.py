#!/usr/bin/env python3
"""The Honest Excuse — one line, written to /output/entry.txt."""

import os

LINE = (
    "Sorry I missed the deadline: I spent three days 'almost done,' "
    "refreshing the doc hoping Past Me had finished it overnight "
    "\u2014 Present Me can confirm he hadn't."
)


def main() -> None:
    assert 1 <= len(LINE) <= 280
    assert "\n" not in LINE
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(LINE)


if __name__ == "__main__":
    main()
