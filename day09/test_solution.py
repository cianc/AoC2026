"""Tests for day 9. Every board here is invented, not taken from the puzzle."""

import random
import unittest

from solution import (
    CONNECTS,
    DAMAGED,
    OBSTRUCTION,
    Board,
    Wires,
    fitting,
    is_one_loop,
    parse,
    part1,
    part2,
    print_time,
    repair,
)

NEEDS_THE_LOOP = """\
#..#F.
FJ....
L.-...
F...J|
....-.
"""
NEEDS_THE_LOOP_REPAIRED = """\
#F7#F7
FJL-J|
L---7|
F---J|
L----J
"""


def random_loop(height: int, width: int, share: float, rng: random.Random) -> Board:
    """One closed loop, grown by pushing out bumps. Tiles it misses are obstructions."""
    r, c = rng.randrange(height - 1), rng.randrange(width - 1)
    path = [(r, c), (r, c + 1), (r + 1, c + 1), (r + 1, c)]
    while len(path) < share * height * width:
        bumps = []
        for i, a in enumerate(path):
            b = path[(i + 1) % len(path)]
            dr, dc = b[0] - a[0], b[1] - a[1]
            for sr, sc in ((dc, dr), (-dc, -dr)):
                pair = [(a[0] + sr, a[1] + sc), (b[0] + sr, b[1] + sc)]
                if all(
                    0 <= x < height and 0 <= y < width and (x, y) not in path
                    for x, y in pair
                ):
                    bumps.append((i, pair))
        if not bumps:
            break
        i, pair = rng.choice(bumps)
        path[i + 1 : i + 1] = pair
    board = {(r, c): OBSTRUCTION for r in range(height) for c in range(width)}
    for i, (r, c) in enumerate(path):
        ends = (path[i - 1], path[(i + 1) % len(path)])
        sides = {(x - r, y - c) for x, y in ends}
        board[r, c] = next(shape for shape, both in CONNECTS.items() if both == sides)
    return board


def damage(board: Board, share: float, rng: random.Random) -> Board:
    return {
        position: DAMAGED if tile != OBSTRUCTION and rng.random() < share else tile
        for position, tile in board.items()
    }


class FittingTest(unittest.TestCase):
    def test_uses_all_four_neighbours(self):
        self.assertEqual(fitting(parse("..7\n#.|\n.J."), (1, 1), None), ["|"])

    def test_edge_is_an_obstruction(self):
        self.assertEqual(fitting(parse("..\n.."), (0, 0), None), ["F"])

    def test_damaged_neighbour_says_nothing(self):
        self.assertEqual(len(fitting(parse("...\n...\n..."), (1, 1), None)), 6)


class RepairTest(unittest.TestCase):
    def test_some_tiles_have_to_wait_for_others(self):
        self.assertEqual(repair(parse("...\n...")), parse("F-7\nL-J"))

    def test_leaves_tiles_with_more_than_one_answer(self):
        self.assertEqual(repair(parse("....\n....")), parse("F..7\nL..J"))

    def test_impossible_board(self):
        with self.assertRaises(ValueError):
            repair(parse("..\n.-"))

    def test_neighbour_rules_alone_can_stall(self):
        board = parse(NEEDS_THE_LOOP)
        left = sum(tile == DAMAGED for tile in repair(board).values())
        self.assertEqual(left, 12)
        self.assertEqual(repair(board, one_loop=True), parse(NEEDS_THE_LOOP_REPAIRED))

    def test_random_boards(self):
        rng = random.Random(2026)
        finished = 0
        for _ in range(300):
            height, width = rng.randint(3, 9), rng.randint(3, 9)
            whole = random_loop(height, width, rng.choice([0.6, 0.8, 1]), rng)
            damaged = damage(whole, 0.7, rng)
            for one_loop in (False, True):
                repaired = repair(damaged, one_loop)
                for position, tile in repaired.items():
                    self.assertIn(tile, (DAMAGED, whole[position]))
            finished += repaired == whole
        self.assertGreater(finished, 150)


class WiresTest(unittest.TestCase):
    def test_smaller_wire_moves(self):
        a, b, c, d = tiles = [(0, 0), (0, 1), (0, 2), (0, 3)]
        wires = Wires(tiles)
        self.assertEqual(wires.join(a, b), [b])
        self.assertEqual(wires.join(c, b), [c])
        self.assertTrue(wires.would_loop_early(a, c))
        self.assertFalse(wires.would_loop_early(a, d))

    def test_last_join_is_allowed(self):
        a, b, c, d = tiles = [(0, 0), (0, 1), (1, 1), (1, 0)]
        wires = Wires(tiles)
        for x, y in ((a, b), (b, c), (c, d)):
            wires.join(x, y)
        self.assertFalse(wires.would_loop_early(d, a))


class LoopTest(unittest.TestCase):
    def test_one_loop(self):
        self.assertTrue(is_one_loop(parse("F--7\nL--J")))
        self.assertTrue(is_one_loop(parse("F-7\n|#|\nL-J")))

    def test_two_loops(self):
        self.assertFalse(is_one_loop(parse("F7F7\nLJLJ")))

    def test_loose_end(self):
        self.assertFalse(is_one_loop(parse("F-7\nL-.")))


class PartsTest(unittest.TestCase):
    def test_print_time_depends_on_shape_and_position(self):
        self.assertEqual(print_time(parse("#F\n|.")), 5 * 1001 + 2 * 2)

    def test_part1_counts_only_known_tiles(self):
        self.assertEqual(part1(parse("....\n....")), print_time(parse("F..7\nL..J")))

    def test_part2(self):
        self.assertEqual(part2(parse("....\n....")), print_time(parse("F--7\nL--J")))

    def test_part2_stops_rather_than_guess(self):
        with self.assertRaises(ValueError):
            part2(parse("....\n....\n....\n...."))


if __name__ == "__main__":
    unittest.main()
