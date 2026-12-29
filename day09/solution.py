"""Advent of Code 2026, day 9

Usage: python solution.py [input file]   (default: input.txt beside this script)
"""

import sys
from pathlib import Path

Position = tuple[int, int]  # row, column
Board = dict[Position, str]

UP, RIGHT, DOWN, LEFT = (-1, 0), (0, 1), (1, 0), (0, -1)
SIDES = (UP, RIGHT, DOWN, LEFT)
OBSTRUCTION, DAMAGED = "#", "."

# The two sides each shape connects to, and its base print time.
CONNECTS = {
    "|": {UP, DOWN},
    "-": {LEFT, RIGHT},
    "F": {DOWN, RIGHT},
    "7": {DOWN, LEFT},
    "L": {UP, RIGHT},
    "J": {UP, LEFT},
}
PRINT_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def parse(text: str) -> Board:
    return {
        (r, c): tile
        for r, line in enumerate(text.splitlines())
        for c, tile in enumerate(line)
    }


def step(position: Position, side: Position) -> Position:
    return position[0] + side[0], position[1] + side[1]


class Wires:
    """Which piece of wire each tile is part of (union-find)."""

    def __init__(self, tiles: list[Position]) -> None:
        self.wire = {tile: tile for tile in tiles}
        self.tiles = {tile: [tile] for tile in tiles}

    def would_loop_early(self, a: Position, b: Position) -> bool:
        """Whether joining these ends closes a loop that leaves tiles out."""
        wire = self.wire[a]
        return wire == self.wire[b] and len(self.tiles[wire]) < len(self.wire)

    def join(self, a: Position, b: Position) -> list[Position]:
        """Make two tiles part of one wire, and return those that changed wire."""
        larger, smaller = self.wire[a], self.wire[b]
        if larger == smaller:
            return []
        # Moving the smaller one means no tile ever moves more than log2(n) times.
        if len(self.tiles[larger]) < len(self.tiles[smaller]):
            larger, smaller = smaller, larger
        moved = self.tiles.pop(smaller)
        for tile in moved:
            self.wire[tile] = larger
        self.tiles[larger] += moved
        return moved


def fitting(board: Board, position: Position, wires: Wires | None) -> list[str]:
    """The shapes that agree with every neighbour of this tile."""
    shapes = list(CONNECTS)
    for side in SIDES:
        other = step(position, side)
        # Off the board is the same as an obstruction.
        neighbour = board.get(other, OBSTRUCTION)
        if neighbour != DAMAGED:
            back = (-side[0], -side[1])
            connected = back in CONNECTS.get(neighbour, ())
        elif wires and wires.would_loop_early(position, other):
            connected = False
        else:
            continue  # says nothing about this side
        shapes = [shape for shape in shapes if (side in CONNECTS[shape]) == connected]
    return shapes


def repair(board: Board, one_loop: bool = False) -> Board:
    """Fill in every damaged tile that can only be one shape.

    With one_loop, a shape is also ruled out if it would close a loop too early.
    """
    board = dict(board)
    traces = [position for position, tile in board.items() if tile != OBSTRUCTION]
    wires = Wires(traces) if one_loop else None

    def connect(position: Position) -> list[Position]:
        """Join a known tile to its two neighbours. Returns tiles that changed wire."""
        moved = []
        for side in CONNECTS[board[position]]:
            other = step(position, side)
            if wires and other in wires.wire:
                moved += wires.join(position, other)
        return moved

    for position in traces:
        if board[position] != DAMAGED:
            connect(position)

    todo = [position for position in traces if board[position] == DAMAGED]
    while todo:
        position = todo.pop()
        if board[position] != DAMAGED:
            continue  # already filled in since it was added
        shapes = fitting(board, position, wires)
        if not shapes:
            raise ValueError(f"No shape fits at {position}")
        if len(shapes) == 1:
            board[position] = shapes[0]
            # Its neighbours have learned something. So have tiles that changed
            # wire, and their neighbours, however far away they are.
            for changed in [position, *connect(position)]:
                nearby = [changed, *(step(changed, side) for side in SIDES)]
                todo += [other for other in nearby if board.get(other) == DAMAGED]
    return board


def is_one_loop(board: Board) -> bool:
    """Follow the wire from any tile, and check that it takes in every other one."""
    traces = [position for position, tile in board.items() if tile != OBSTRUCTION]
    start = position = traces[0]
    came_from = None
    for count in range(1, len(traces) + 1):
        for side in CONNECTS.get(board[position], ()):
            other = step(position, side)
            back = (-side[0], -side[1])
            if other != came_from and back in CONNECTS.get(board.get(other, ""), ()):
                came_from, position = position, other
                break
        else:
            return False
        if position == start:
            return count == len(traces)
    return False


def print_time(board: Board) -> int:
    return sum(
        PRINT_TIME[tile] * (1 + r + 1000 * c)
        for (r, c), tile in board.items()
        if tile in PRINT_TIME
    )


def part1(board: Board) -> int:
    return print_time(repair(board))


def part2(board: Board) -> int:
    repaired = repair(board, one_loop=True)
    left = sum(tile == DAMAGED for tile in repaired.values())
    if left:
        raise ValueError(f"{left} tiles can't be worked out without guessing")
    if not is_one_loop(repaired):
        raise ValueError("The traces don't form a single loop")
    return print_time(repaired)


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
