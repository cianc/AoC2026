"""Advent of Code 2026, day 11

Usage: python solution.py [input file]   (default: input.txt beside this script)
"""

import sys
from pathlib import Path


def parse(text: str) -> list[str]:
    return text.splitlines()


def part1(data: list[str]) -> int | None:
    return None


def part2(data: list[str]) -> int | None:
    return None


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    if not path.exists():
        sys.exit(f"No input found at {path}")
    # Only trailing newlines are stripped: leading spaces can matter.
    data = parse(path.read_text().rstrip("\n"))
    print("Part 1:", part1(data))
    print("Part 2:", part2(data))


if __name__ == "__main__":
    main()
