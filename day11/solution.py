"""Advent of Code 2026, day 11

Usage: python solution.py [input file]   (default: input.txt beside this script)
"""

import re
import sys
from math import inf
from pathlib import Path
from typing import NamedTuple

Range = tuple[float, float]  # lowest and highest whole number, both included

ITEM = 2026
EVERYTHING = (-inf, inf)
LINE = re.compile(
    r"acc = (?:acc \+ (?P<add>-?\d+)|(?P<minuend>-?\d+) - acc)"
    r"(?: if acc (?P<test>[<>]) (?P<limit>-?\d+))?"
)


class Instruction(NamedTuple):
    """acc = sign * acc + number, if the test passes."""

    sign: int
    number: int
    test: str | None = None  # "<", ">" or no condition
    limit: int = 0

    def applies(self, acc: int) -> bool:
        if self.test == "<":
            return acc < self.limit
        if self.test == ">":
            return acc > self.limit
        return True


def parse(text: str) -> list[Instruction]:
    program = []
    for line in text.splitlines():
        match = LINE.fullmatch(line)
        if not match:
            raise ValueError(f"Can't read {line!r}")
        add, minuend, test, limit = match.groups()
        sign, number = (1, int(add)) if add else (-1, int(minuend))
        program.append(Instruction(sign, number, test, int(limit or 0)))
    return program


def run(program: list[Instruction], acc: int) -> int:
    for instruction in program:
        if instruction.applies(acc):
            acc = instruction.sign * acc + instruction.number
    return acc


def part1(program: list[Instruction]) -> int:
    return run(program, ITEM)


def overlap(a: Range, b: Range) -> list[Range]:
    """The part two ranges share, as a list of one range or none."""
    low, high = max(a[0], b[0]), min(a[1], b[1])
    return [(low, high)] if low <= high else []


def tidy(ranges: list[Range]) -> list[Range]:
    """The same numbers in as few ranges as possible."""
    joined: list[Range] = []
    for low, high in sorted(ranges):
        if joined and low <= joined[-1][1] + 1:
            joined[-1] = (joined[-1][0], max(high, joined[-1][1]))
        else:
            joined.append((low, high))
    return joined


def before(instruction: Instruction, after: Range) -> list[Range]:
    """Every value that this instruction turns into one in the range."""
    sign, number, test, limit = instruction
    runs, skips = {
        None: (EVERYTHING, None),
        "<": ((-inf, limit - 1), (limit, inf)),
        ">": ((limit + 1, inf), (-inf, limit)),
    }[test]
    # Undoing a subtraction turns the range round, so sort the ends.
    low, high = sorted(sign * (end - number) for end in after)
    possible = overlap((low, high), runs)
    if skips:
        possible += overlap(after, skips)
    return possible


def starting_values(program: list[Instruction], result: int) -> list[Range]:
    """Every value of acc that makes the program finish with this result."""
    ranges: list[Range] = [(result, result)]
    for instruction in reversed(program):
        ranges = tidy([r for after in ranges for r in before(instruction, after)])
    return ranges


def part2(program: list[Instruction]) -> int:
    return sum(high - low + 1 for low, high in starting_values(program, ITEM))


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
