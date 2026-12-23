"""Tests for day 1. Every example here is invented, not taken from the puzzle."""

import random
import unittest
from collections import Counter
from math import prod

from solution import parse, part1, part2


def by_sorting(ids: list[int], most_common: bool) -> int | None:
    """Brute-force answer, or None if third place is tied."""
    ranked = sorted(Counter(ids).items(), key=lambda item: item[1], reverse=most_common)
    if len(ranked) > 3 and ranked[2][1] == ranked[3][1]:
        return None
    return prod(i for i, _ in ranked[:3])


class ParseTest(unittest.TestCase):
    def test_one_id_per_line(self):
        self.assertEqual(parse("12\n7\n12"), [12, 7, 12])


class Part1Test(unittest.TestCase):
    def test_multiplies_ids_not_counts(self):
        self.assertEqual(part1([4, 9, 4, 7, 9, 4, 2, 7, 9, 4]), 4 * 9 * 7)

    def test_repeated_id_fills_only_one_slot(self):
        self.assertEqual(part1([5, 5, 5, 8, 2]), 5 * 8 * 2)

    def test_late_riser_replaces_the_lowest(self):
        self.assertEqual(part1([2, 2, 3, 3, 5, 7, 7]), 2 * 3 * 7)

    def test_tie_for_third_is_an_error(self):
        with self.assertRaises(ValueError):
            part1([1, 1, 1, 2, 2, 3, 4])


class Part2Test(unittest.TestCase):
    def test_id_passed_over_early_still_counts(self):
        # A running bottom three ends with 2, 3 and 5 here.
        self.assertEqual(part2([2, 3, 5, 7, 2, 2, 2, 3, 3, 5]), 3 * 5 * 7)

    def test_id_that_ties_when_first_seen(self):
        # Swapping on a tie fixes the case above but breaks this one.
        self.assertEqual(part2([2, 3, 5, 7, 3]), 2 * 5 * 7)

    def test_tie_for_third_is_an_error(self):
        with self.assertRaises(ValueError):
            part2([1, 2, 3, 3, 4, 4])


class BruteForceTest(unittest.TestCase):
    def test_random_lists_match_sorting(self):
        rng = random.Random(2026)
        for _ in range(3000):
            ids = [rng.randint(1, 8) for _ in range(rng.randint(8, 40))]
            if len(set(ids)) < 3:
                continue
            for solve, most_common in ((part1, True), (part2, False)):
                expected = by_sorting(ids, most_common)
                with self.subTest(ids=ids, solve=solve.__name__):
                    if expected is None:
                        self.assertRaises(ValueError, solve, ids)
                    else:
                        self.assertEqual(solve(ids), expected)


if __name__ == "__main__":
    unittest.main()
