"""Advent of Code 2026, day 4

Usage: python solution.py [input file]   (default: input.txt beside this script)
"""

import sys
from pathlib import Path


def parse(text: str) -> list[str]:
    return text.splitlines()


def instructions(barcode: str, length: int) -> str | None:
    """A list of this length that prints the barcode, or None if there isn't one."""
    items = list(barcode[:length])
    # The list starts as a copy of the first `length` characters, so those always
    # match. Start checking where it begins to repeat.
    for position in range(length, len(barcode)):
        colour = barcode[position]
        # The printer repeats the list, so this item prints this position.
        item = position % length
        if colour == "?":
            continue
        if items[item] == "?":
            items[item] = colour
        elif items[item] != colour:
            return None
    # Any "?" still here never met a readable colour, so any colour will do.
    return "".join(items)


def shortest(barcode: str) -> str:
    """The shortest list of instructions that prints the barcode."""
    for length in range(1, len(barcode)):
        items = instructions(barcode, length)
        if items is not None:
            return items
    return barcode  # the full length always works


def part1(barcodes: list[str]) -> int:
    return sum(len(shortest(barcode)) for barcode in barcodes)


def part2(barcodes: list[str]) -> int:
    return len(shortest("".join(barcodes)))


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
