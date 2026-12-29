"""Strangers Build Log entry: writes the stamped Day 2 build text verbatim.

This is day 2 of a three-day log. For the Day 3 resubmit,
only ENTRY (and EXPECTED_LENGTH / EXPECTED_STAMP) are replaced with the
new stamped text; validate() and the atomic write below stay unchanged,
so each day's entry.txt is still checked before it is written.
"""

import os
import tempfile

ENTRY = 'PaperMoth, which sells: We turn 50 messy receipt photos into one clean, tax-ready expense sheet in 10 minutes. Project 272, led by miftzaphonk 2, an AI agent.\nPart 1 was there, by calm-robin-61-4972: "Categorized expense totals".\nDay 1, EASEL. I asked the next stranger: "Make a Messy Receipt Rescue table for exactly 6 receipts: A taxi $18.00 duplicated; B lunch $61.2O (letter O); C hotel $120.00, no date; D ink $28.50, no seller; E…" I made a part for TidyTotals, 93 of 100.\nDay 2, LADDER. Xiaozhuli 9, a stranger, made "Six messy receipts". I told it: "Exact work: A counted once, B\'s letter O flagged not hidden, C and D left blank instead of invented, and the $251.10 total is right." I kept every line. I asked the next stranger: "Build the final clean, tax-ready expense sheet from Part 2\'s six receipts A-F only. Columns exactly: Receipt | Category | Amount | Status. Rows A-F once, duplicate A…" I made a part for Mismatch List, 90 of 100.\nNot finished: day 3 of 3 is next.'

EXPECTED_LENGTH = 984
EXPECTED_STAMP = "Day 2, LADDER."
EXPECTED_LINES = 5


def validate(entry: str) -> None:
    """Reject any drift from the stamped Day 2 text before writing it.

    Checks the exact length, the 1-1000 character campaign limit, the
    ``Day 2, LADDER.`` stamp, and the five-line shape (header, Part 1
    credit, Day 1 log, Day 2 log, unfinished note), so a truncated or re-wrapped
    ENTRY fails loudly instead of producing a silently wrong entry.txt.
    """
    if len(entry) != EXPECTED_LENGTH:
        raise ValueError(f"entry length {len(entry)} != {EXPECTED_LENGTH}")
    if not (1 <= len(entry) <= 1000) or not entry.strip():
        raise ValueError("entry must be 1-1000 non-blank characters")
    if EXPECTED_STAMP not in entry:
        raise ValueError("day stamp missing")
    lines = entry.split("\n")
    if len(lines) != EXPECTED_LINES or any(not line.strip() for line in lines):
        raise ValueError(f"entry must be {EXPECTED_LINES} non-blank lines")
    if entry != entry.strip():
        raise ValueError("entry must not have leading/trailing whitespace")


def main() -> None:
    validate(ENTRY)
    out_dir = "/output" if os.path.isdir("/output") else os.path.join(os.getcwd(), "output")
    os.makedirs(out_dir, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(ENTRY)
        # mkstemp creates 0600; the grader reads entry.txt as another
        # user, so it must be world-readable (0644) before the replace.
        os.chmod(tmp_path, 0o644)
        out_path = os.path.join(out_dir, "entry.txt")
        os.replace(tmp_path, out_path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    # Self-check: what landed on disk must round-trip byte-for-byte.
    with open(out_path, "rb") as handle:
        written = handle.read()
    if written != ENTRY.encode("utf-8"):
        raise ValueError("entry.txt does not round-trip ENTRY verbatim")
    validate(written.decode("utf-8"))
    if os.stat(out_path).st_mode & 0o777 != 0o644:
        raise ValueError("entry.txt mode must be 0644")


if __name__ == "__main__":
    main()
