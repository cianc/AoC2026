"""Tests for day 6. Every grid here is invented, not taken from the puzzle."""

import random
import unittest

from solution import Point, diamond, distances, layers, locate, parse, part1

SMALL = """\
5-2,7
4-2,1,3
9-2,1
8-7,3
6-1,3
7-4
"""
# How SMALL looks once untangled, with 5 at 10,20 and y going down the page.
SMALL_GRID = [[5, 2, 9], [7, 4, 1], [8, 3, 6]]
SMALL_KNOWN = {1: (12, 21), 2: (11, 20), 3: (11, 22)}


def tangle(size: int, rng: random.Random) -> tuple[str, list[list[int]]]:
    """A random manual, and the grid it describes."""
    ids = rng.sample(range(1, 9999), size * size)
    grid = [ids[row * size : (row + 1) * size] for row in range(size)]
    wires = [(a, b) for row in grid for a, b in zip(row, row[1:])]
    wires += [pair for above, below in zip(grid, grid[1:]) for pair in zip(above, below)]
    rng.shuffle(wires)
    lines: dict[int, list[int]] = {}
    for a, b in wires:
        if rng.random() < 0.5:
            a, b = b, a
        lines.setdefault(a, []).append(b)
    manual = "\n".join(f"{a}-{','.join(map(str, others))}" for a, others in lines.items())
    return manual, grid


def points(grid: list[list[int]]) -> dict[int, Point]:
    return {
        light: (x + 10, y + 20)
        for y, row in enumerate(grid)
        for x, light in enumerate(row)
    }


class ParseTest(unittest.TestCase):
    def test_wires_work_in_both_directions(self):
        wires = parse(SMALL)
        self.assertEqual(wires[2], {5, 4, 9})
        self.assertEqual(len(wires), 9)


class LayersTest(unittest.TestCase):
    def test_small_grid(self):
        self.assertEqual(layers(parse(SMALL)), [{1, 2, 3, 5, 6, 7, 8, 9}, {4}])

    def test_layers_shrink_to_one_light(self):
        manual, _ = tangle(7, random.Random(1))
        self.assertEqual([len(layer) for layer in layers(parse(manual))], [24, 16, 8, 1])


class Part1Test(unittest.TestCase):
    def test_random_grids(self):
        rng = random.Random(2026)
        for size in (3, 5, 7, 9, 11, 13) * 10:
            manual, grid = tangle(size, rng)
            with self.subTest(size=size):
                self.assertEqual(part1(parse(manual)), grid[size // 2][size // 2])

    def test_even_grid_has_no_single_middle(self):
        manual, _ = tangle(4, random.Random(1))
        with self.assertRaises(ValueError):
            part1(parse(manual))


class DiamondTest(unittest.TestCase):
    def test_two_steps(self):
        self.assertEqual(
            diamond((5, 5), 2),
            {(3, 5), (4, 4), (4, 6), (5, 3), (5, 7), (6, 4), (6, 6), (7, 5)},
        )

    def test_no_steps_is_the_centre(self):
        self.assertEqual(diamond((5, 5), 0), {(5, 5)})


class LocateTest(unittest.TestCase):
    def test_distance_is_across_plus_up(self):
        wires, where = parse(SMALL), points(SMALL_GRID)
        for start, (x1, y1) in where.items():
            for light, steps in distances(wires, start).items():
                x2, y2 = where[light]
                self.assertEqual(steps, abs(x1 - x2) + abs(y1 - y2))

    def test_every_light_in_the_small_grid(self):
        wires = parse(SMALL)
        for light, point in points(SMALL_GRID).items():
            with self.subTest(light=light):
                self.assertEqual(locate(wires, SMALL_KNOWN, light), point)

    def test_three_diamonds_can_leave_two_positions(self):
        # Light 8 needs a light placed along the way to settle it.
        wires = parse(SMALL)
        meeting = set.intersection(
            *(diamond(at, distances(wires, light)[8]) for light, at in SMALL_KNOWN.items())
        )
        self.assertEqual(meeting, {(10, 22), (11, 23)})
        self.assertEqual(locate(wires, SMALL_KNOWN, 8), (10, 22))

    def test_known_lights_in_a_line_are_not_enough(self):
        with self.assertRaises(ValueError):
            locate(parse(SMALL), {2: (11, 20), 4: (11, 21), 3: (11, 22)}, 7)

    def test_random_grids_are_right_or_undecided(self):
        rng = random.Random(2026)
        right = 0
        for _ in range(150):
            manual, grid = tangle(rng.choice([3, 5, 7, 9]), rng)
            where = points(grid)
            *known, target = rng.sample(sorted(where), 4)
            try:
                found = locate(parse(manual), {k: where[k] for k in known}, target)
            except ValueError:
                continue
            self.assertEqual(found, where[target])
            right += 1
        self.assertGreater(right, 100)


if __name__ == "__main__":
    unittest.main()
