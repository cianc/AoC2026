"""Advent of Code 2026, day 3

Usage: python solution.py [input file]   (default: input.txt beside this script)
"""

import sys
from collections import defaultdict
from itertools import combinations, permutations
from pathlib import Path

Position = tuple[int, int]  # row, column


def parse(text: str) -> set[Position]:
    return {
        (r, c)
        for r, line in enumerate(text.splitlines())
        for c, cell in enumerate(line)
        if cell == "#"
    }


def part1(trees: set[Position]) -> int:
    rows: dict[int, list[int]] = defaultdict(list)
    for r, c in sorted(trees):
        rows[r].append(c)

    squares = 0
    for r, columns in rows.items():
        # Every square has exactly one top edge, so checking each pair of trees
        # in a row as a top edge finds every square once.
        for c1, c2 in combinations(columns, 2):
            bottom = r + c2 - c1
            # Positions off the map are never in the set, so need no check.
            if (bottom, c1) in trees and (bottom, c2) in trees:
                squares += 1
    return squares


def part2(trees: set[Position]) -> int:
    found = 0
    for (r1, c1), (r2, c2) in permutations(trees, 2):
        # Treat the pair as one side, and turn its step (dr, dc) clockwise to
        # (dc, -dr) to reach the other two corners.
        dr, dc = r2 - r1, c2 - c1
        if (r2 + dc, c2 - dr) in trees and (r1 + dc, c1 - dr) in trees:
            found += 1

    # Every square is found once from each of its four sides.
    assert found % 4 == 0
    return found // 4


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
