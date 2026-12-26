"""Tests for day 5. Every microwave here is invented, not taken from the puzzle."""

import random
import unittest
from itertools import product

from solution import parse, part1, part2, press, reachable


def every_sequence(buttons: list[str], presses: int) -> set[int]:
    """Brute force: try every sequence of up to this many presses."""
    found = set()
    for length in range(presses + 1):
        for sequence in product(buttons, repeat=length):
            value = 0
            for button in sequence:
                value = press(button, value)
            found.add(value)
    return found


def depth_first(buttons: list[str], largest: int) -> set[int]:
    """No press limit, following one chain at a time. Too big means no change."""
    seen, stack = {0}, [0]
    while stack:
        value = stack.pop()
        for button in buttons:
            result = press(button, value)
            if result > largest:
                result = value
            if result not in seen:
                seen.add(result)
                stack.append(result)
    return seen


def random_microwave(rng: random.Random) -> list[str]:
    n = lambda low=0: rng.randint(low, 12)
    kinds = [
        lambda: f"{n()}",
        lambda: f"*{n()}",
        lambda: f"/{n(1)}",
        lambda: f"{n()}->{n()}",
        lambda: "oct",
        lambda: "bksp",
    ]
    return [rng.choice(kinds)() for _ in range(rng.randint(1, 5))]


class ParseTest(unittest.TestCase):
    def test_strips_the_brackets(self):
        self.assertEqual(parse("[7] [*3] [2->6]\n"), ["7", "*3", "2->6"])


class PressTest(unittest.TestCase):
    def test_each_kind_of_button(self):
        for button, before, after in (
            ("7", 0, 7),
            ("7", 52, 527),
            ("40", 0, 40),
            ("*6", 14, 84),
            ("/4", 31, 7),
            ("2->65", 1242, 165465),
            ("0->6", 0, 6),
            ("4->0", 47, 7),
            ("oct", 64, 100),
            ("bksp", 835, 83),
            ("bksp", 8, 0),
            ("bksp", 0, 0),
        ):
            with self.subTest(button=button, before=before):
                self.assertEqual(press(button, before), after)


class ReachableTest(unittest.TestCase):
    def test_no_presses(self):
        self.assertEqual(reachable(["3"], presses=0), {0})

    def test_counts_shorter_sequences_too(self):
        self.assertEqual(reachable(["3"], presses=2), {0, 3, 33})

    def test_small_microwave(self):
        self.assertEqual(reachable(["3", "*2", "bksp"], presses=2), {0, 3, 6, 33})

    def test_reached_early_and_late(self):
        # 2 can be reached in one press or two. Its own results must not be lost.
        found = reachable(["1", "2", "*2"], presses=2)
        self.assertEqual(found, {0, 1, 2, 4, 11, 12, 21, 22})

    def test_too_big_does_nothing(self):
        found = reachable(["6", "*2"], largest=99)
        self.assertEqual(found, {0, 6, 12, 24, 48, 66, 96})

    def test_random_microwaves_match_every_sequence(self):
        rng = random.Random(2026)
        for _ in range(400):
            buttons, presses = random_microwave(rng), rng.randint(0, 4)
            with self.subTest(buttons=buttons, presses=presses):
                self.assertEqual(
                    reachable(buttons, presses=presses), every_sequence(buttons, presses)
                )

    def test_random_microwaves_match_depth_first(self):
        rng = random.Random(2026)
        for _ in range(400):
            buttons = random_microwave(rng)
            with self.subTest(buttons=buttons):
                self.assertEqual(
                    reachable(buttons, largest=999), depth_first(buttons, 999)
                )


class PartsTest(unittest.TestCase):
    def test_part1_is_three_presses(self):
        self.assertEqual(part1(["3"]), 3 + 33 + 333)

    def test_part2_is_four_digits(self):
        self.assertEqual(part2(["3"]), 3 + 33 + 333 + 3333)


if __name__ == "__main__":
    unittest.main()
