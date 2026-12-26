"""Tests for day 4. Every barcode here is invented, not taken from the puzzle."""

import random
import unittest
from itertools import product

from solution import instructions, parse, part1, part2, shortest


def prints(items: str, barcode: str) -> bool:
    """Whether the printer, repeating these items, reproduces the barcode."""
    return all(
        colour == "?" or colour == items[position % len(items)]
        for position, colour in enumerate(barcode)
    )


def try_every_list(barcode: str, colours: str) -> int:
    """Brute force: print every possible list, shortest first."""
    for length in range(1, len(barcode) + 1):
        if any(prints(items, barcode) for items in product(colours, repeat=length)):
            return length
    raise AssertionError("the full length always works")


class ParseTest(unittest.TestCase):
    def test_one_barcode_per_line(self):
        self.assertEqual(parse("r?\n?gb\n"), ["r?", "?gb"])


class InstructionsTest(unittest.TestCase):
    def test_rejects_a_length_with_a_clash(self):
        self.assertIsNone(instructions("?r??rbo", 1))
        self.assertIsNone(instructions("?r??rbo", 2))

    def test_fills_gaps_from_matching_positions(self):
        self.assertEqual(instructions("?r??rbo", 3), "orb")

    def test_leaves_items_that_could_be_anything(self):
        self.assertEqual(instructions("r??r", 3), "r??")


class ShortestTest(unittest.TestCase):
    def test_gaps_filled_from_later_positions(self):
        self.assertEqual(shortest("?g?b?g"), "bgg")

    def test_can_be_longer_than_half(self):
        self.assertEqual(shortest("rgbor"), "rgbo")

    def test_need_not_divide_the_barcode_evenly(self):
        self.assertEqual(shortest("rgr"), "rg")

    def test_unreadable_position_does_not_link_two_colours(self):
        self.assertEqual(len(shortest("r?g")), 3)

    def test_filled_item_must_keep_matching(self):
        self.assertEqual(shortest("?rg"), "gr")

    def test_nothing_readable(self):
        self.assertEqual(len(shortest("?????")), 1)

    def test_no_repeat_needs_the_full_length(self):
        self.assertEqual(shortest("rrrg"), "rrrg")

    def test_random_barcodes_match_trying_every_list(self):
        rng = random.Random(2026)
        for _ in range(1500):
            size, readable = rng.randint(1, 7), rng.random()
            barcode = "".join(
                rng.choice("rgb") if rng.random() < readable else "?" for _ in range(size)
            )
            with self.subTest(barcode=barcode):
                items = shortest(barcode)
                self.assertEqual(len(items), try_every_list(barcode, "rgb"))
                self.assertTrue(prints(items.replace("?", "r"), barcode))


class PartsTest(unittest.TestCase):
    def test_part1_adds_up_each_barcode(self):
        self.assertEqual(part1(["?r??rbo", "rgbor", "??"]), 3 + 4 + 1)

    def test_part2_joins_the_lines(self):
        self.assertEqual(part2(["rg", "br", "?b"]), 3)


if __name__ == "__main__":
    unittest.main()
