"""Advent of Code 2026, day 1

Usage: python solution.py [input file]   (default: input.txt beside this script)
"""

import sys
from collections import Counter
from math import prod
from pathlib import Path


def parse(text: str) -> list[int]:
    return [int(line) for line in text.splitlines()]


def part1(ids: list[int]) -> int:
    counts: dict[int, int] = {}
    top: dict[int, int] = {}  # up to three IDs and their counts

    for current in ids:
        count = counts.get(current, 0) + 1
        counts[current] = count

        # Check membership first, or an ID could fill more than one slot.
        if current in top:
            top[current] = count
        elif len(top) < 3:
            top[current] = count
        else:
            lowest = min(top, key=top.get)
            if count > top[lowest]:
                del top[lowest]
                top[current] = count

    # The puzzle implies a clear top three. If third place is tied, there is no
    # single right answer, so stop rather than pick one silently.
    third = min(top.values())
    tied = [i for i, count in counts.items() if count == third and i not in top]
    if tied:
        raise ValueError(f"Third place is tied: {tied} also appear {third} times")

    return prod(top)


def part2(ids: list[int]) -> int:
    # Unlike part 1, this can't be done while counting. A rising count can push
    # an ID out of the bottom three, and its replacement could be any ID seen
    # earlier. So finish counting before choosing.
    counts = Counter(ids)
    bottom: dict[int, int] = {}  # up to three IDs and their counts

    for current, count in counts.items():
        if len(bottom) < 3:
            bottom[current] = count
        else:
            highest = max(bottom, key=bottom.get)
            if count < bottom[highest]:
                del bottom[highest]
                bottom[current] = count

    third = max(bottom.values())
    tied = [i for i, count in counts.items() if count == third and i not in bottom]
    if tied:
        raise ValueError(f"Third place is tied: {tied} also appear {third} times")

    return prod(bottom)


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
