"""Advent of Code 2026, day 2

Usage: python solution.py [input file]   (default: input.txt beside this script)
"""

import sys
from collections import Counter
from pathlib import Path

COLOURS = "roygbv"


def parse(text: str) -> str:
    return text.strip()


def distance(source: str, destination: str) -> int:
    """Distance from one colour to the very next waypoint of another."""
    # The robot always moves, so matching colours mean a full lap, not 0.
    if source == destination:
        return len(COLOURS)
    # A negative difference wraps round, because % is never negative here.
    return (COLOURS.index(destination) - COLOURS.index(source)) % len(COLOURS)


def part1(program: str) -> int:
    total = 0
    current = "r"
    for colour in program:
        total += distance(current, colour)
        current = colour
    return total


def part2(program: str) -> int:
    counts = Counter(program)
    total = 0
    current = "r"
    # The furthest choice is always the current colour, then the pattern read
    # backwards. So each colour is used up in turn, in the order r v b g y o.
    for colour in COLOURS[0] + COLOURS[:0:-1]:
        if counts[colour]:
            # One move to arrive, then a full lap for each repeat.
            total += distance(current, colour) + (counts[colour] - 1) * len(COLOURS)
            current = colour
    return total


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
