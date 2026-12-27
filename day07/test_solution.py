"""Tests for day 7. Every document here is invented, not taken from the puzzle."""

import random
import unittest

from solution import Document, find, halfway, parse, part1, part2, solve

NEEDS_ANOTHER_LINE = """\
SHOVEL is between P and Q
P is +4,-2 from R
Q is +2,+2 from M
Q is between R and S
R is at 10,20
S is at 14,24
"""
BACKWARDS = """\
X is +5,+1 from W
V is +2,-3 from W
V is at 20,10
"""
CANCELLING = """\
X is +3,+2 from A
M is between A and K
M is between B and K
B is at 10,10
"""


def random_document(rng: random.Random) -> tuple[Document, dict[str, tuple[int, int]]]:
    """A document of true lines, and where its places really are."""
    truth = {name: (rng.randint(0, 9), rng.randint(0, 9)) for name in "ABCDEFGH"}
    lines = set()
    for _ in range(rng.randint(3, 14)):
        place, a, b = rng.sample(sorted(truth), 3)
        (px, py), (ax, ay), (bx, by) = truth[place], truth[a], truth[b]
        kind = rng.random()
        if kind < 0.2:
            lines.add(f"{place} is at {px},{py}")
        elif kind < 0.6:
            lines.add(f"{place} is {px - ax:+d},{py - ay:+d} from {a}")
        elif (ax + bx) % 2 == 0 and (ay + by) % 2 == 0:
            middle = f"M{a}{b}"
            truth[middle] = ((ax + bx) // 2, (ay + by) // 2)
            lines.add(f"{middle} is between {a} and {b}")
    ordered = sorted(lines)
    rng.shuffle(ordered)
    return parse("\n".join(ordered)), truth


class ParseTest(unittest.TestCase):
    def test_keeps_every_description(self):
        self.assertEqual(
            parse(NEEDS_ANOTHER_LINE)["Q"], ["+2,+2 from M", "between R and S"]
        )


class FindTest(unittest.TestCase):
    def test_tries_the_next_line_when_one_leads_nowhere(self):
        self.assertEqual(part1(parse(NEEDS_ANOTHER_LINE)), "13,20")

    def test_place_that_is_never_described(self):
        self.assertIsNone(find("M", parse(NEEDS_ANOTHER_LINE)))

    def test_loop_is_skipped(self):
        document = parse("A is +1,+1 from B\nB is -1,-1 from A\nA is at 5,5")
        self.assertEqual(find("B", document), (4, 4))
        self.assertEqual(find("A", document), (5, 5))

    def test_loop_with_no_way_out(self):
        self.assertIsNone(find("A", parse("A is +1,+1 from B\nB is -1,-1 from A")))

    def test_halfway_must_be_whole(self):
        self.assertEqual(halfway((2, 8), (4, 2)), (3, 5))
        with self.assertRaises(ValueError):
            halfway((1, 1), (2, 1))


class SolveTest(unittest.TestCase):
    def test_line_read_backwards(self):
        self.assertIsNone(find("X", parse(BACKWARDS)))
        self.assertEqual(part2(parse(BACKWARDS)), "23,14")

    def test_unknown_places_cancel(self):
        document = parse(CANCELLING)
        self.assertEqual(part2(document), "13,12")
        self.assertEqual(set(solve(document)), {"X", "A", "B"})

    def test_order_of_lines_does_not_matter(self):
        lines = CANCELLING.splitlines()
        rng = random.Random(1)
        for _ in range(24):
            rng.shuffle(lines)
            self.assertEqual(part2(parse("\n".join(lines))), "13,12")

    def test_halves_along_the_way_are_kept(self):
        document = parse(
            "X is between P and Q\nP is between A and B\nQ is between A and C\n"
            "A is at 1,1\nB is at 2,2\nC is at 4,4"
        )
        self.assertEqual(part2(document), "2,2")

    def test_not_enough_information(self):
        with self.assertRaises(ValueError):
            part2(parse("X is +1,+1 from A\nB is at 2,2"))

    def test_contradiction_is_an_error(self):
        with self.assertRaises(ValueError):
            solve(parse("A is at 1,1\nB is +2,+2 from A\nB is at 4,4"))

    def test_random_documents(self):
        rng = random.Random(2026)
        settled_more = 0
        for _ in range(500):
            document, truth = random_document(rng)
            settled = solve(document)
            for place, where in settled.items():
                self.assertEqual(where, truth[place])
            found = {place for place in document if find(place, document)}
            self.assertLessEqual(found, set(settled))
            settled_more += len(settled) > len(found)
        self.assertGreater(settled_more, 100)


if __name__ == "__main__":
    unittest.main()
