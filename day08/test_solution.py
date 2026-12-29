"""Tests for day 8. Every seed here is invented, not taken from the puzzle."""

import random
import unittest

from solution import Password, extend, letter, parse, part1, part2, source


def as_text(seed: str, steps: int) -> str:
    """The string after this many steps, following the rule word for word."""
    for step in range(1, steps + 1):
        seed += seed[step - 1 : 2 * step - 1][::-1]
    return seed


class ParseTest(unittest.TestCase):
    def test_three_lines(self):
        text = "Seed: xyz\nPassword start: 8\nPassword length: 2\n"
        self.assertEqual(parse(text), Password("xyz", 8, 2))


class ExtendTest(unittest.TestCase):
    def test_each_step(self):
        self.assertEqual(extend("xyz", 4), "xyzx")
        self.assertEqual(extend("xyz", 6), "xyzxzy")
        self.assertEqual(extend("xyz", 9), "xyzxzyzxz")
        self.assertEqual(extend("xyz", 13), "xyzxzyzxzzyzx")

    def test_stops_as_soon_as_it_is_long_enough(self):
        self.assertEqual(len(extend("xyz", 9)), 9)
        self.assertEqual(len(extend("xyz", 10)), 13)

    def test_one_letter_seed_runs_out(self):
        with self.assertRaises(ValueError):
            extend("x", 5)


class Part1Test(unittest.TestCase):
    def test_letters_are_counted_from_one(self):
        self.assertEqual(part1(Password("xyz", 8, 2)), "xz")

    def test_password_inside_the_seed(self):
        self.assertEqual(part1(Password("xyz", 1, 3)), "xyz")

    def test_random_passwords(self):
        rng = random.Random(2026)
        for _ in range(300):
            seed = "".join(rng.choices("klmnop", k=rng.randint(2, 9)))
            start, length = rng.randint(1, 800), rng.randint(1, 20)
            expected = as_text(seed, 45)[start - 1 : start - 1 + length]
            self.assertEqual(part1(Password(seed, start, length)), expected)


class LetterTest(unittest.TestCase):
    def test_step_four_is_reversed(self):
        self.assertEqual([source(p, 3) for p in (10, 11, 12, 13)], [7, 6, 5, 4])

    def test_first_and_last_letter_of_a_huge_step(self):
        step = 10**15
        before = 3 + step * (step - 1) // 2
        self.assertEqual(source(before + 1, 3), 2 * step - 1)
        self.assertEqual(source(before + step, 3), step)

    def test_a_source_always_comes_earlier(self):
        for seed_length in range(2, 10):
            for position in range(seed_length + 1, 3000):
                self.assertLess(source(position, seed_length), position)

    def test_every_letter_matches_the_built_string(self):
        rng = random.Random(2026)
        for _ in range(40):
            seed = "".join(rng.choices("klmnop", k=rng.randint(2, 9)))
            built = as_text(seed, 40)
            traced = "".join(letter(p, seed) for p in range(1, len(built) + 1))
            self.assertEqual(traced, built)

    def test_one_letter_seed_is_an_error(self):
        with self.assertRaises(ValueError):
            letter(3, "x")

    def test_part2_agrees_with_one_hop_into_a_built_string(self):
        password = Password("plum", 7, 3)
        sources = [source(10**14 + p, 4) for p in (7, 8, 9)]
        built = extend("plum", max(sources))
        self.assertEqual(part2(password), "".join(built[p - 1] for p in sources))


if __name__ == "__main__":
    unittest.main()
