"""Advent of Code 2026, day 8

Usage: python solution.py [input file]   (default: input.txt beside this script)
"""

import sys
from math import isqrt
from pathlib import Path
from typing import NamedTuple


EXTRA = 100_000_000_000_000  # added to the password start in part 2


class Password(NamedTuple):
    seed: str
    start: int  # counting letters from 1
    length: int


def parse(text: str) -> Password:
    seed, start, length = (line.split(": ")[1] for line in text.splitlines())
    return Password(seed, int(start), int(length))


def extend(seed: str, needed: int) -> str:
    """Extend the seed, one step at a time, to at least this many letters."""
    letters = list(seed)
    step = 0
    while len(letters) < needed:
        step += 1
        # Letters are counted from 1 but indexes from 0, so step N copies N
        # letters starting at index N - 1.
        first = step - 1
        copied = letters[first : first + step]
        if len(copied) < step:
            raise ValueError(f"The seed {seed!r} is too short for step {step}")
        letters.extend(reversed(copied))
    return "".join(letters)


def part1(password: Password) -> str:
    seed, start, length = password
    # The password's last letter is letter start + length - 1.
    letters = extend(seed, start + length - 1)
    return letters[start - 1 : start - 1 + length]


def source(position: int, seed_length: int) -> int:
    """The earlier letter that this one is a copy of, both counted from 1."""
    added = position - seed_length
    # The step that added it is the smallest N with N(N + 1)/2 >= added. isqrt is
    # exact, where an ordinary square root could round to the wrong step.
    step = (isqrt(8 * added - 7) + 1) // 2
    before = seed_length + step * (step - 1) // 2
    # The step's first new letter copies letter 2N - 1, the next 2N - 2, and so on.
    return 2 * step + before - position


def letter(position: int, seed: str) -> str:
    """One letter of the extended string, without building it."""
    if len(seed) < 2:
        # Step 2 would copy a letter that isn't there yet, so there is no string.
        raise ValueError(f"The seed {seed!r} is too short")
    while position > len(seed):
        position = source(position, len(seed))
    return seed[position - 1]


def part2(password: Password) -> str:
    seed, start, length = password
    start += EXTRA
    return "".join(letter(position, seed) for position in range(start, start + length))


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
