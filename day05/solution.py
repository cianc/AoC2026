"""Advent of Code 2026, day 5

Usage: python solution.py [input file]   (default: input.txt beside this script)
"""

import sys
from math import inf
from pathlib import Path


def parse(text: str) -> list[str]:
    return [label.strip("[]") for label in text.split()]


def press(button: str, value: int) -> int:
    """The number on the screen after pressing one button."""
    if button == "oct":
        return int(f"{value:o}")
    if button == "bksp":
        return value // 10
    if "->" in button:
        old, new = button.split("->")
        return int(str(value).replace(old, new))
    if button[0] == "*":
        return value * int(button[1:])
    if button[0] == "/":
        return value // int(button[1:])
    # A plain number is added to the end. After a 0, int() drops the leading
    # zero, which is the same as replacing it.
    return int(f"{value}{button}")


def reachable(
    buttons: list[str], presses: float = inf, largest: float = inf
) -> set[int]:
    """Every number that can be shown, starting from 0.

    With no limit on presses there must be a largest number, or this may never end.
    """
    seen = {0}
    new = {0}
    rounds = 0
    while new and rounds < presses:
        results = {press(button, value) for value in new for button in buttons}
        # Only numbers that are new need exploring. A number seen in an earlier
        # round has already had every button pressed. A press that goes over the
        # limit does nothing, so it leaves a number that has been seen too.
        new = {value for value in results - seen if value <= largest}
        seen |= new
        rounds += 1
    return seen


def part1(buttons: list[str]) -> int:
    return sum(reachable(buttons, presses=3))


def part2(buttons: list[str]) -> int:
    return sum(reachable(buttons, largest=9999))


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
