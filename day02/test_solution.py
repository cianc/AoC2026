"""Tests for day 2. Every example here is invented, not taken from the puzzle."""

import random
import unittest
from itertools import combinations_with_replacement, permutations

from solution import COLOURS, distance, parse, part1, part2


def walk(program: str) -> int:
    """Part 1 by brute force: step forward one waypoint at a time."""
    position = 0
    for colour in program:
        position += 1
        while COLOURS[position % len(COLOURS)] != colour:
            position += 1
    return position


def rearrange(program: str) -> str:
    """Part 2's order, choosing the furthest remaining move every time."""
    left, order, current = list(program), "", "r"
    while left:
        current = max(left, key=lambda colour: distance(current, colour))
        left.remove(current)
        order += current
    return order


class ParseTest(unittest.TestCase):
    def test_strips_the_newline(self):
        self.assertEqual(parse("oy\n"), "oy")


class DistanceTest(unittest.TestCase):
    def test_forwards(self):
        self.assertEqual(distance("r", "b"), 4)

    def test_wraps_round(self):
        self.assertEqual(distance("b", "o"), 3)

    def test_same_colour_is_a_full_lap(self):
        for colour in COLOURS:
            self.assertEqual(distance(colour, colour), 6)


class Part1Test(unittest.TestCase):
    def test_first_move_starts_from_red(self):
        self.assertEqual(part1("yo"), 2 + 5)

    def test_repeated_colour(self):
        self.assertEqual(part1("oo"), 1 + 6)

    def test_empty_program(self):
        self.assertEqual(part1(""), 0)

    def test_random_programs_match_walking(self):
        rng = random.Random(2026)
        for _ in range(2000):
            program = "".join(rng.choices(COLOURS, k=rng.randint(0, 40)))
            self.assertEqual(part1(program), walk(program), program)


class Part2Test(unittest.TestCase):
    def test_mixed_colours(self):
        self.assertEqual(part2("oyoryo"), 6 + 2 + 6 + 5 + 6 + 6)

    def test_only_the_arrival_is_short(self):
        self.assertEqual(part2("yyy"), 2 + 6 + 6)

    def test_red_is_used_first(self):
        self.assertEqual(part2("rv"), 6 + 5)

    def test_random_programs_match_choosing_every_move(self):
        rng = random.Random(2026)
        for _ in range(2000):
            program = "".join(rng.choices(COLOURS, k=rng.randint(0, 40)))
            self.assertEqual(part2(program), part1(rearrange(program)), program)

    def test_no_other_order_goes_further(self):
        for size in range(1, 6):
            for program in combinations_with_replacement(COLOURS, size):
                longest = max(part1("".join(order)) for order in permutations(program))
                self.assertEqual(part2("".join(program)), longest, program)


if __name__ == "__main__":
    unittest.main()
