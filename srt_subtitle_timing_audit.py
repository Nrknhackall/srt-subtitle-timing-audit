"""Validate SubRip cue blocks and their timestamp ordering."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

TIME = re.compile(r"^(\d{2,}):(\d{2}):(\d{2}),(\d{3})\s+-->\s+(\d{2,}):(\d{2}):(\d{2}),(\d{3})(?:\s+.*)?$")


def _milliseconds(match: re.Match[str], offset: int) -> int:
    hours, minutes, seconds, millis = (int(match.group(offset + step)) for step in range(4))
    if minutes > 59 or seconds > 59:
        raise ValueError("minute/second field out of range")
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + millis


def audit(text: str) -> list[str]:
    issues: list[str] = []
    blocks = re.split(r"\r?\n[ \t]*\r?\n", text.strip()) if text.strip() else []
    seen: set[int] = set()
    prior_start: int | None = None
    prior_end: int | None = None
    for block_number, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if len(lines) < 3:
            issues.append(f"block {block_number}: expected cue number, timestamp, and text")
            continue
        try:
            cue_number = int(lines[0].strip())
        except ValueError:
            issues.append(f"block {block_number}: cue number is not an integer")
            continue
        if cue_number < 1:
            issues.append(f"cue {cue_number}: cue number must be positive")
        if cue_number in seen:
            issues.append(f"cue {cue_number}: duplicate cue number")
        seen.add(cue_number)
        match = TIME.fullmatch(lines[1].strip())
        if not match:
            issues.append(f"cue {cue_number}: invalid timestamp line")
            continue
        try:
            start, end = _milliseconds(match, 1), _milliseconds(match, 5)
        except ValueError as exc:
            issues.append(f"cue {cue_number}: {exc}")
            continue
        if start >= end:
            issues.append(f"cue {cue_number}: end time must be after start time")
        if prior_start is not None and start < prior_start:
            issues.append(f"cue {cue_number}: start time is earlier than previous cue")
        if prior_end is not None and start < prior_end:
            issues.append(f"cue {cue_number}: overlaps previous cue")
        prior_start, prior_end = start, end
        if not any(line.strip() for line in lines[2:]):
            issues.append(f"cue {cue_number}: subtitle text is empty")
    if not blocks:
        issues.append("file: no subtitle cue found")
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit SRT cue numbers and timing without modifying subtitles")
    parser.add_argument("file", type=Path)
    args = parser.parse_args(argv)
    try:
        text = args.file.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    issues = audit(text)
    if issues:
        print("\n".join(issues))
        return 1
    print("SRT audit passed: cue numbers, text, and timestamps are consistent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
