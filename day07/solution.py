"""Advent of Code 2026, day 7

Usage: python solution.py [input file]   (default: input.txt beside this script)
"""

import sys
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

Point = tuple[int, int]
Document = dict[str, list[str]]  # each place and every description of it


def parse(text: str) -> Document:
    document: Document = defaultdict(list)
    for line in text.splitlines():
        place, description = line.split(" is ")
        document[place].append(description)
    return dict(document)


def point(text: str) -> Point:
    x, y = text.split(",")
    return int(x), int(y)


def halfway(a: Point, b: Point) -> Point:
    x, y = a[0] + b[0], a[1] + b[1]
    if x % 2 or y % 2:
        raise ValueError(f"Halfway between {a} and {b} is not a whole number")
    return x // 2, y // 2


def find(place: str, document: Document, trail: tuple[str, ...] = ()) -> Point | None:
    """The coordinates of a place, or None if the document doesn't settle them."""
    if place in trail:
        return None  # going round in a loop, so this way won't help
    trail += (place,)

    # Any one description that works is enough. A place that is mentioned but
    # never described has none.
    for description in document.get(place, []):
        match description.split():
            case ["at", where]:
                return point(where)
            case [step, "from", other]:
                start = find(other, document, trail)
                if start:
                    dx, dy = point(step)
                    return start[0] + dx, start[1] + dy
            case ["between", first, "and", second]:
                a = find(first, document, trail)
                b = find(second, document, trail) if a else None
                if a and b:
                    return halfway(a, b)
    return None


def part1(document: Document) -> str:
    where = find("SHOVEL", document)
    if where is None:
        raise ValueError("The document doesn't say where the shovel is")
    return f"{where[0]},{where[1]}"


@dataclass
class Equation:
    """Some places, each with a multiplier, adding up to a point.

    The x and y equations have the same left-hand side, so they are kept together.
    """

    terms: dict[str, Fraction]
    x: Fraction
    y: Fraction

    def add(self, other: "Equation", times: Fraction) -> None:
        for place, amount in other.terms.items():
            total = self.terms.get(place, 0) + amount * times
            if total:
                self.terms[place] = total
            else:
                self.terms.pop(place, None)
        self.x += other.x * times
        self.y += other.y * times


def equation(place: str, description: str) -> Equation:
    match description.split():
        case ["at", where]:
            terms, (x, y) = {place: 1}, point(where)
        case [step, "from", other]:
            terms, (x, y) = {place: 1, other: -1}, point(step)
        case ["between", first, "and", second]:
            terms, (x, y) = {place: 2, first: -1, second: -1}, (0, 0)
        case _:
            raise ValueError(f"Can't read {description!r}")
    return Equation({k: Fraction(v) for k, v in terms.items()}, Fraction(x), Fraction(y))


def solve(document: Document) -> dict[str, tuple[Fraction, Fraction]]:
    """Every place the document settles, by Gaussian elimination."""
    # Each equation here is the only one that mentions its place.
    used: dict[str, Equation] = {}
    for name, descriptions in document.items():
        for description in descriptions:
            new = equation(name, description)
            for place in [place for place in new.terms if place in used]:
                new.add(used[place], -new.terms[place])
            if not new.terms:
                if new.x or new.y:
                    raise ValueError(f"{name} is {description} contradicts other lines")
                continue  # says nothing new

            # Remove one of its places from every other equation.
            place, amount = next(iter(new.terms.items()))
            scaled = Equation({}, Fraction(0), Fraction(0))
            scaled.add(new, 1 / amount)
            for other in used.values():
                if place in other.terms:
                    other.add(scaled, -other.terms[place])
            used[place] = scaled
    return {place: (e.x, e.y) for place, e in used.items() if len(e.terms) == 1}


def part2(document: Document) -> str:
    settled = solve(document)
    if "X" not in settled:
        raise ValueError("The document doesn't say where X is")
    x, y = settled["X"]
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(f"X is at {x},{y}, which is not whole")
    return f"{x},{y}"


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
