"""Advent of Code 2026, day 12

Usage: python solution.py [input file]   (default: input.txt beside this script)
"""

import sys
from collections import deque
from heapq import heappop, heappush
from pathlib import Path
from typing import Iterator, NamedTuple

START = "T"
EXPANSIONS = 8

# The step that leaves a room through each side.
SIDES = {"left": (0, -1), "right": (0, 1), "ceiling": (-1, 0), "floor": (1, 0)}
OPPOSITE = {"left": "right", "right": "left", "ceiling": "floor", "floor": "ceiling"}

Crossings = dict[str, dict[str, int]]  # crossings["left"]["floor"] = steps
Door = tuple[int, int, str]  # row and column of a room in the grid, and a side of it


class Room(NamedTuple):
    names: list[str]  # the recursive diagram: a grid of room names
    plan: list[str]  # the mundane diagram: walls and empty spaces


def parse(text: str) -> dict[str, Room]:
    rooms = {}
    for block in text.split("\n\n\n"):
        header, names, plan = block.split("\n\n")
        rooms[header[len('Room "')]] = Room(names.split("\n"), plan.split("\n"))
    return rooms


def edge(side: str, size: int) -> list[tuple[int, int]]:
    """Every position along one side of a square."""
    last = size - 1
    return {
        "left": [(i, 0) for i in range(size)],
        "right": [(i, last) for i in range(size)],
        "ceiling": [(0, i) for i in range(size)],
        "floor": [(last, i) for i in range(size)],
    }[side]


def cross_plan(plan: list[str]) -> Crossings:
    """Steps between the doors of one floor plan, leaving out blocked pairs."""
    size = len(plan)
    doors = {}
    for side in SIDES:
        openings = [(r, c) for r, c in edge(side, size) if plan[r][c] == "."]
        if openings != [edge(side, size)[size // 2]]:
            raise ValueError(f"Expected one door in the middle of the {side}")
        doors[side] = openings[0]

    crossings = {}
    for side, door in doors.items():
        # Every step costs 1 here, so breadth-first search is enough.
        steps = {door: 0}
        queue = deque([door])
        while queue:
            r, c = queue.popleft()
            for dr, dc in SIDES.values():
                space = r + dr, c + dc
                inside = 0 <= space[0] < size and 0 <= space[1] < size
                if inside and plan[space[0]][space[1]] == "." and space not in steps:
                    steps[space] = steps[r, c] + 1
                    queue.append(space)
        crossings[side] = {
            other: steps[end] for other, end in doors.items() if other != side and end in steps
        }
    return crossings


def hops(door: Door, names: list[str], table: dict[str, Crossings]) -> Iterator[tuple[Door, int]]:
    """Every door one hop away in a grid of rooms, and the steps it takes."""
    row, column, side = door
    for other, steps in table[names[row][column]][side].items():
        yield (row, column, other), steps
    dr, dc = SIDES[side]
    if 0 <= row + dr < len(names) and 0 <= column + dc < len(names):
        yield (row + dr, column + dc, OPPOSITE[side]), 1


def fewest_steps(start: Door, names: list[str], table: dict[str, Crossings]) -> dict[Door, int]:
    """Dijkstra's algorithm: the fewest steps to every door that can be reached."""
    final: dict[Door, int] = {}
    waiting = [(0, start)]
    while waiting:
        steps, door = heappop(waiting)
        if door in final:
            continue
        final[door] = steps
        for neighbour, cost in hops(door, names, table):
            if neighbour not in final:
                heappush(waiting, (steps + cost, neighbour))
    return final


def cross_names(names: list[str], table: dict[str, Crossings]) -> Crossings:
    """Steps between the sides of a grid of rooms, given how to cross each room."""
    size = len(names)
    edge_doors = {(r, c, side) for side in SIDES for r, c in edge(side, size)}
    middles = {side: (*edge(side, size)[size // 2], side) for side in SIDES}

    crossings = {}
    for door in edge_doors:
        steps = fewest_steps(door, names, table)
        exits = (edge_doors & steps.keys()) - {door}
        # One number per pair of sides is only enough if every way through uses
        # the middle doors. The puzzle doesn't promise that, so check it.
        if exits and not exits | {door} <= set(middles.values()):
            raise ValueError("A route leaves the grid by a door that isn't in the middle")
        if door in middles.values():
            crossings[door[2]] = {end[2]: steps[end] for end in exits}
    return crossings


def crossing_table(rooms: dict[str, Room], layers: int) -> dict[str, Crossings]:
    """How to cross every room when it holds this many layers of rooms."""
    table = {name: cross_plan(room.plan) for name, room in rooms.items()}
    for _ in range(layers):
        table = {name: cross_names(room.names, table) for name, room in rooms.items()}
    return table


def part1(rooms: dict[str, Room], expansions: int = EXPANSIONS) -> int:
    # With no expansions, the workshop is already one layer of rooms.
    return crossing_table(rooms, expansions + 1)[START]["left"]["right"]


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    if not path.exists():
        sys.exit(f"No input found at {path}")
    # Only trailing newlines are stripped: leading spaces can matter.
    data = parse(path.read_text().rstrip("\n"))
    print("Part 1:", part1(data))


if __name__ == "__main__":
    main()
