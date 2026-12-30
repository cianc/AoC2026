"""Tests for day 11. Every program here is invented, not taken from the puzzle."""

import random
import unittest

from solution import (
    Instruction,
    before,
    parse,
    part1,
    part2,
    run,
    starting_values,
    tidy,
)

SHORT = """\
acc = acc + 5 if acc < 10
acc = 20 - acc
acc = acc + -3 if acc > 4
"""
# The program in the explainer and the visualisation.
DEMO = """\
acc = 22 - acc if acc < 16
acc = acc + -5 if acc > 12
acc = acc + -1 if acc > 11
acc = acc + -3
acc = acc + 1 if acc < 8
"""


class ParseTest(unittest.TestCase):
    def test_every_shape_of_line(self):
        self.assertEqual(
            parse("acc = acc + -3\nacc = -7 - acc if acc < -2\nacc = acc + 4 if acc > 9"),
            [
                Instruction(1, -3),
                Instruction(-1, -7, "<", -2),
                Instruction(1, 4, ">", 9),
            ],
        )

    def test_unknown_line_is_an_error(self):
        with self.assertRaises(ValueError):
            parse("acc = acc * 2")


class RunTest(unittest.TestCase):
    def test_short_program(self):
        self.assertEqual(run(parse(SHORT), 8), 4)

    def test_limit_itself_does_not_count(self):
        self.assertEqual(run(parse(SHORT), 10), 7)
        self.assertEqual(run(parse("acc = acc + 1 if acc > 10"), 10), 10)

    def test_part1_starts_from_the_item(self):
        self.assertEqual(part1(parse("acc = 3000 - acc\nacc = acc + 1 if acc > 974")), 974)


class BeforeTest(unittest.TestCase):
    line = parse("acc = acc + 5 if acc < 10")[0]

    def test_a_value_can_have_one_start_two_or_none(self):
        self.assertEqual(before(self.line, (8, 8)), [(3, 3)])
        self.assertEqual(before(self.line, (12, 12)), [(7, 7), (12, 12)])
        self.assertEqual(before(self.line, (20, 20)), [(20, 20)])
        self.assertEqual(before(parse("acc = acc + -5 if acc < 10")[0], (7, 7)), [])

    def test_range_is_cut_at_the_limit(self):
        self.assertEqual(before(self.line, (6, 14)), [(1, 9), (10, 14)])

    def test_subtraction_turns_the_range_round(self):
        self.assertEqual(before(parse("acc = 22 - acc")[0], (15, 17)), [(5, 7)])


class TidyTest(unittest.TestCase):
    def test_joins_ranges_that_touch_or_overlap(self):
        self.assertEqual(tidy([(10, 14), (1, 9)]), [(1, 14)])
        self.assertEqual(tidy([(1, 9), (3, 5)]), [(1, 9)])

    def test_leaves_a_gap_alone(self):
        self.assertEqual(tidy([(1, 8), (10, 14)]), [(1, 8), (10, 14)])


class StartingValuesTest(unittest.TestCase):
    def test_demo(self):
        self.assertEqual(starting_values(parse(DEMO), 8), [(5, 7), (10, 12), (16, 17)])

    def test_result_that_nothing_reaches(self):
        # 7 itself would have run, and 12 would have been skipped.
        self.assertEqual(starting_values(parse("acc = acc + -5 if acc < 10"), 7), [])

    def test_part2_counts_both_ends(self):
        # 2025 runs and 2026 is skipped, so both finish on 2026.
        self.assertEqual(part2(parse("acc = acc + 1 if acc < 2026")), 2)

    def test_matches_trying_every_start(self):
        rng = random.Random(11)
        for _ in range(500):
            program = [
                Instruction(
                    rng.choice((1, -1)),
                    rng.randint(-20, 20),
                    rng.choice((None, "<", ">")),
                    rng.randint(-20, 20),
                )
                for _ in range(rng.randint(1, 8))
            ]
            result = rng.randint(-20, 20)
            # Eight lines can move a value by at most 160.
            expected = [v for v in range(-200, 201) if run(program, v) == result]
            found = starting_values(program, result)
            self.assertEqual([v for low, high in found for v in range(low, high + 1)], expected)
            self.assertEqual(found, tidy(found))


if __name__ == "__main__":
    unittest.main()
