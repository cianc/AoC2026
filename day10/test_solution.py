"""Tests for day 10. Every region here is invented, not taken from the puzzle."""

import random
import unittest

from solution import (
    Position,
    Region,
    broadcast_instructions,
    distances,
    parse,
    part1,
    part2,
    separate_instructions,
)

TWO_ROBOTS = """\
#########
#@..#@..#
#.#.###.#
#..S#S..#
#########
"""
THREE_ROBOTS = """\
###################
#..@..#.#.@.#.#..@#
#####.#.###.#.###.#
#.....#.....#.....#
#.#########.#####.#
#..S..#....S#....S#
###################
"""
MOVES = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


def broadcast(region: Region, robots: tuple[Position, ...], move: str):
    dr, dc = MOVES[move]
    return tuple(
        (r + dr, c + dc) if (r + dr, c + dc) in region else (r, c) for r, c in robots
    )


def breadth_first(region: Region) -> int | None:
    """Brute force: every arrangement of robots, one round at a time."""
    start = tuple(place for place, tile in region.items() if tile == "@")
    seen, layer, sent = {start}, [start], 0
    while layer:
        if any(all(region[place] == "S" for place in robots) for robots in layer):
            return sent
        layer = [broadcast(region, robots, move) for robots in layer for move in MOVES]
        layer = [robots for robots in dict.fromkeys(layer) if robots not in seen]
        seen.update(layer)
        sent += 1
    return None


def random_region(rng: random.Random) -> Region:
    """Up to three sealed areas side by side, each with one robot and one shelter."""
    region: Region = {}
    for i in range(rng.randint(1, 3)):
        area: dict[Position, int] = {}
        while len(area) < 4:
            tiles = {
                (r, c): "." for r in range(4) for c in range(4) if rng.random() < 0.7
            }
            if tiles:
                area = distances(tiles, rng.choice(sorted(tiles)))
        robot, shelter = rng.sample(sorted(area), 2)
        for r, c in area:
            tile = "@" if (r, c) == robot else "S" if (r, c) == shelter else "."
            region[r, c + 5 * i] = tile
    return region


class ParseTest(unittest.TestCase):
    def test_regions_are_separated_by_blank_lines(self):
        regions = parse(TWO_ROBOTS + "\n" + THREE_ROBOTS)
        self.assertEqual([len(region) for region in regions], [15, 51])


class SeparateTest(unittest.TestCase):
    def test_takes_the_shorter_way_round(self):
        region = parse("#####\n#@.S#\n#.#.#\n#...#\n#####")[0]
        self.assertEqual(separate_instructions(region), 2)

    def test_adds_up_each_robot(self):
        self.assertEqual(separate_instructions(parse(TWO_ROBOTS)[0]), 4 + 6)

    def test_robots_must_be_sealed_apart(self):
        with self.assertRaises(ValueError):
            separate_instructions(parse("#######\n#@S.S@#\n#######")[0])


class BroadcastTest(unittest.TestCase):
    def test_a_robot_may_have_to_go_backwards(self):
        region = parse(TWO_ROBOTS)[0]
        self.assertEqual(broadcast_instructions(region), 10)
        robots = ((1, 1), (1, 5))
        for move in "DRURDRDLLD":
            robots = broadcast(region, robots, move)
        self.assertEqual(robots, ((3, 3), (3, 5)))

    def test_three_robots(self):
        self.assertEqual(broadcast_instructions(parse(THREE_ROBOTS)[0]), 13)

    def test_one_broadcast_can_help_several_robots(self):
        region = parse("###\n#@#\n#S#\n###\n#@#\n#S#\n###")[0]
        self.assertEqual(separate_instructions(region), 2)
        self.assertEqual(broadcast_instructions(region), 1)

    def test_adding_up_the_distances_would_overestimate(self):
        # Steering by the total instead of the furthest robot gives 10 here.
        region = parse(
            "#############\n#.#@..#.#..@#\n#.###.#.###.#\n#.....#.....#\n"
            "#####.#####.#\n#....S#....S#\n#############"
        )[0]
        self.assertEqual(broadcast_instructions(region), 6)

    def test_impossible_region(self):
        # Both corridors run the same way, but the shelters are at opposite ends.
        with self.assertRaises(ValueError):
            broadcast_instructions(parse("####\n#@S#\n####\n#S@#\n####")[0])

    def test_random_regions_match_breadth_first(self):
        rng = random.Random(2026)
        possible = 0
        for _ in range(200):
            region = random_region(rng)
            expected = breadth_first(region)
            if expected is None:
                self.assertRaises(ValueError, broadcast_instructions, region)
            else:
                self.assertEqual(broadcast_instructions(region), expected)
                possible += 1
        self.assertGreater(possible, 100)


class PartsTest(unittest.TestCase):
    def test_regions_are_multiplied(self):
        regions = parse(TWO_ROBOTS + "\n" + TWO_ROBOTS)
        self.assertEqual(part1(regions), 10 * 10)
        self.assertEqual(part2(regions), 10 * 10)


if __name__ == "__main__":
    unittest.main()
