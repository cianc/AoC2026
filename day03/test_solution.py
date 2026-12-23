"""Tests for day 3. Every map here is invented, not taken from the puzzle."""

import random
import unittest

from solution import Position, parse, part1, part2


def forest(*rows: str) -> set[Position]:
    return parse("\n".join(rows))


def try_every_square(trees: set[Position], tilted: bool) -> int:
    """Brute force: build every possible square from each tree, one direction only."""
    if not trees:
        return 0
    height = max(r for r, _ in trees) + 1
    width = max(c for _, c in trees) + 1
    total = 0
    for r, c in trees:
        for dr in range(height if tilted else 1):
            for dc in range(1, width):
                corners = {(r + dr, c + dc), (r + dr + dc, c + dc - dr), (r + dc, c - dr)}
                total += corners <= trees
    return total


class ParseTest(unittest.TestCase):
    def test_positions_are_row_then_column(self):
        self.assertEqual(parse(".#\n#.\n"), {(0, 1), (1, 0)})


class Part1Test(unittest.TestCase):
    def test_squares_of_different_sizes(self):
        self.assertEqual(part1(forest("#.##", "....", "#.##", "..##")), 2)

    def test_corners_need_not_be_neighbouring_trees(self):
        self.assertEqual(part1(forest("###", "...", "#.#")), 1)

    def test_one_tree_can_start_several_squares(self):
        self.assertEqual(part1(forest("###", "##.", "#.#")), 2)

    def test_ignores_tilted_squares(self):
        self.assertEqual(part1(forest(".#..", "...#", "#...", "..#.")), 0)

    def test_empty_map(self):
        self.assertEqual(part1(set()), 0)


class Part2Test(unittest.TestCase):
    def test_tilted_square_is_counted_once(self):
        self.assertEqual(part2(forest(".#..", "...#", "#...", "..#.")), 1)

    def test_straight_and_tilted_together(self):
        self.assertEqual(part2(forest("##.", "###", ".#.")), 2)

    def test_does_not_wrap_round_the_edges(self):
        # A grid of lists with negative indexes finds a false square here.
        self.assertEqual(part2(forest("..#", "..#", "##.")), 0)

    def test_empty_map(self):
        self.assertEqual(part2(set()), 0)


class BruteForceTest(unittest.TestCase):
    def test_random_maps_match_trying_every_square(self):
        rng = random.Random(2026)
        for _ in range(500):
            height, width, density = rng.randint(1, 8), rng.randint(1, 8), rng.random()
            trees = {
                (r, c)
                for r in range(height)
                for c in range(width)
                if rng.random() < density
            }
            with self.subTest(trees=trees):
                self.assertEqual(part1(trees), try_every_square(trees, tilted=False))
                self.assertEqual(part2(trees), try_every_square(trees, tilted=True))


if __name__ == "__main__":
    unittest.main()
