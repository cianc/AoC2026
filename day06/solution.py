"""Advent of Code 2026, day 6

Usage: python solution.py [input file]   (default: input.txt beside this script)
"""

import sys
from collections import defaultdict
from pathlib import Path

Wires = dict[int, set[int]]  # each light and the lights it is connected to
Point = tuple[int, int]  # x, y

KNOWN = {1: (47, 30), 2: (29, 59), 3: (56, 35)}


def parse(text: str) -> Wires:
    wires: Wires = defaultdict(set)
    for line in text.splitlines():
        light, others = line.split("-")
        for other in others.split(","):
            # Each wire is listed once, but works in both directions.
            wires[int(light)].add(int(other))
            wires[int(other)].add(int(light))
    return dict(wires)


def layers(wires: Wires) -> list[set[int]]:
    """The lights grouped by their distance from the edge, starting with the edge."""
    # Lights inside the grid have four connections, and only the edge has fewer.
    layer = {light for light, others in wires.items() if len(others) < 4}
    seen = set(layer)
    found = []
    while layer:
        found.append(layer)
        # Leave out everything seen, not just this layer, or the search would go
        # back out towards the edge.
        layer = {other for light in layer for other in wires[light]} - seen
        seen |= layer
    return found


def part1(wires: Wires) -> int:
    middle = layers(wires)[-1]
    if len(middle) != 1:
        raise ValueError(f"Expected one light in the middle, but found {len(middle)}")
    return middle.pop()


def distances(wires: Wires, start: int) -> dict[int, int]:
    """The fewest wires from one light to every other light."""
    found = {start: 0}
    layer = {start}
    while layer:
        steps = found[next(iter(layer))] + 1
        layer = {other for light in layer for other in wires[light]} - found.keys()
        found.update((light, steps) for light in layer)
    return found


def diamond(centre: Point, steps: int) -> set[Point]:
    """Every point this many steps away, moving only along x or y."""
    x, y = centre
    return {
        (x + across, y + side * (steps - abs(across)))
        for across in range(-steps, steps + 1)
        for side in (1, -1)
    }


def locate(wires: Wires, known: dict[int, Point], target: int) -> Point:
    """Where a light ends up, given the final positions of a few others.

    The fewest wires between two lights is the difference in x plus the difference
    in y, and turning or flipping the grid doesn't change it. So each known light
    puts the target somewhere on a diamond, and the target is where they all meet.
    """
    if target in known:
        return known[target]
    placed = dict(known)
    steps = {light: distances(wires, light) for light in placed}

    def positions(light: int) -> set[Point]:
        return set.intersection(
            *(diamond(point, steps[marker][light]) for marker, point in placed.items())
        )

    possible = positions(target)
    progress = True
    while len(possible) > 1 and progress:
        progress = False
        for light in sorted(wires.keys() - placed.keys() - {target}):
            where = positions(light)
            if len(where) == 1:
                # This light can only be in one place, so it is a new marker.
                placed[light] = where.pop()
                steps[light] = distances(wires, light)
                possible &= diamond(placed[light], steps[light][target])
                progress = True
                if len(possible) == 1:
                    break
    if len(possible) != 1:
        raise ValueError(f"Light {target} could be at {len(possible)} positions")
    return possible.pop()


def part2(wires: Wires) -> str:
    x, y = locate(wires, KNOWN, 2026)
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
