"""Advent of Code 2026, day 10

Usage: python solution.py [input file]   (default: input.txt beside this script)
"""

import sys
from heapq import heappop, heappush
from math import prod
from pathlib import Path

Position = tuple[int, int]  # row, column
Region = dict[Position, str]  # every tile a robot can stand on

CRYSTAL, ROBOT, SHELTER = "#", "@", "S"


def parse(text: str) -> list[Region]:
    return [
        {
            (r, c): tile
            for r, line in enumerate(block.splitlines())
            for c, tile in enumerate(line)
            if tile != CRYSTAL
        }
        for block in text.strip().split("\n\n")
    ]


def distances(region: Region, start: Position) -> dict[Position, int]:
    """The fewest steps from the start to every tile that can be reached."""
    found = {start: 0}
    layer = [start]
    while layer:
        next_layer = []
        for r, c in layer:
            for tile in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if tile in region and tile not in found:
                    found[tile] = found[r, c] + 1
                    next_layer.append(tile)
        layer = next_layer
    return found


def ways_home(region: Region) -> dict[Position, dict[Position, int]]:
    """For each robot's start, the steps to its shelter from every tile it can reach."""
    homes = {}
    for start, tile in region.items():
        if tile != ROBOT:
            continue
        area = distances(region, start)
        robots = [place for place in area if region[place] == ROBOT]
        shelters = [place for place in area if region[place] == SHELTER]
        # The puzzle doesn't promise this, but it is what keeps robots from ever
        # meeting or competing for a shelter.
        if len(robots) != 1 or len(shelters) != 1:
            raise ValueError(f"The robot at {start} isn't alone with one shelter")
        homes[start] = distances(region, shelters[0])
    return homes


def separate_instructions(region: Region) -> int:
    """The fewest instructions when each one goes to a single robot."""
    return sum(home[start] for start, home in ways_home(region).items())


def broadcast_instructions(region: Region) -> int:
    """The fewest instructions when each one goes to every robot (A* search)."""
    homes = ways_home(region)
    steps_home = list(homes.values())

    def still_needed(robots: tuple[Position, ...]) -> int:
        # A broadcast brings each robot at most one step closer, so it takes at
        # least as many as the furthest robot needs. Never too high, so the first
        # finished node to come up is the best.
        return max(home[robot] for home, robot in zip(steps_home, robots))

    start = tuple(homes)
    fewest = {start: 0}
    explored = set()
    # Smallest possible total first. Among equals, take the one furthest along.
    queue = [(still_needed(start), 0, start)]
    while queue:
        _, sent, robots = heappop(queue)
        sent = -sent
        if robots in explored:
            continue
        explored.add(robots)
        if still_needed(robots) == 0:
            return sent
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            # A robot facing a crystal stays where it is.
            moved = tuple(
                (r + dr, c + dc) if (r + dr, c + dc) in region else (r, c)
                for r, c in robots
            )
            if sent + 1 < fewest.get(moved, sent + 2):
                fewest[moved] = sent + 1
                total = sent + 1 + still_needed(moved)
                heappush(queue, (total, -(sent + 1), moved))
    raise ValueError("No sequence of broadcasts gets every robot home")


def part1(regions: list[Region]) -> int:
    return prod(separate_instructions(region) for region in regions)


def part2(regions: list[Region]) -> int:
    return prod(broadcast_instructions(region) for region in regions)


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
