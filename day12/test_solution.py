"""Tests for day 12. Every room here is invented, not taken from the puzzle."""

import itertools
import random
import unittest

from solution import (
    EXPANSIONS,
    Room,
    cross_names,
    cross_plan,
    crossing_table,
    fewest_steps,
    parse,
    part1,
)

# The rooms in the explainer and the visualisation.
DEMO = """\
Room "T":

ATB
TDT
CTD

##.##
#...#
..#..
#..##
##.##


Room "A":

CAD
DAA
AAD

##.##
#####
.##..
#...#
##.##


Room "B":

ABD
DTB
CAD

##.##
#####
...#.
#...#
##.##


Room "C":

ATB
CCT
CDD

##.##
#...#
.##..
#.###
##.##


Room "D":

ATB
DAD
CBC

##.##
##..#
...#.
#####
##.##"""


def search_whole_map(rooms: dict[str, Room], expansions: int) -> int:
    """Build every square of the map and search it one step at a time."""

    def fill(names: list[str], diagram: str) -> list[str]:
        size = len(rooms["T"].names if diagram == "names" else rooms["T"].plan)
        return [
            "".join(getattr(rooms[name], diagram)[i] for name in row)
            for row in names
            for i in range(size)
        ]

    names = rooms["T"].names
    for _ in range(expansions):
        names = fill(names, "names")
    squares = fill(names, "plan")
    width = len(squares)
    current = [(r, 0) for r in range(width) if squares[r][0] == "."]
    seen = set(current)
    steps = 0
    while current:
        if any(c == width - 1 for _, c in current):
            return steps
        steps += 1
        following = []
        for r, c in current:
            for space in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                inside = 0 <= space[0] < width and 0 <= space[1] < width
                if inside and space not in seen and squares[space[0]][space[1]] == ".":
                    seen.add(space)
                    following.append(space)
        current = following
    raise AssertionError("No way through")


class ParseTest(unittest.TestCase):
    def test_rooms_have_both_diagrams(self):
        rooms = parse(DEMO)
        self.assertEqual(list(rooms), list("TABCD"))
        self.assertEqual(rooms["A"].names, ["CAD", "DAA", "AAD"])
        self.assertEqual(rooms["A"].plan[1], "#####")


class CrossPlanTest(unittest.TestCase):
    def test_open_room(self):
        crossings = cross_plan(parse(DEMO)["T"].plan)
        self.assertEqual(crossings["left"], {"right": 6, "ceiling": 4, "floor": 4})

    def test_blocked_doors_are_left_out(self):
        crossings = cross_plan(parse(DEMO)["A"].plan)
        self.assertEqual(
            crossings, {"left": {}, "right": {"floor": 4}, "ceiling": {}, "floor": {"right": 4}}
        )

    def test_door_must_be_in_the_middle(self):
        with self.assertRaises(ValueError):
            cross_plan(["#.###", "#...#", ".....", "#...#", "##.##"])


class FewestStepsTest(unittest.TestCase):
    def test_fewest_hops_is_not_always_fewest_steps(self):
        # Straight through S is one hop but 20 steps. Going over the top row
        # and coming back to the same door is seven hops, but only 8 steps.
        link = {"left": {}, "right": {}, "ceiling": {}, "floor": {}}
        table = {
            "S": {**link, "left": {"right": 20, "ceiling": 1}, "ceiling": {"left": 1}},
            "E": {**link, "left": {"right": 1, "ceiling": 1}, "ceiling": {"left": 1, "right": 1}},
            "L": {**link, "floor": {"right": 1}},
            "R": {**link, "left": {"floor": 1}},
            "X": link,
        }
        steps = fewest_steps((1, 0, "left"), ["LRX", "SEX", "XXX"], table)
        self.assertEqual(steps[1, 0, "right"], 8)
        self.assertEqual(steps[1, 1, "right"], 7)


class CrossNamesTest(unittest.TestCase):
    def test_best_route_can_change_between_levels(self):
        table = crossing_table(parse(DEMO), 1)
        self.assertEqual(table["T"]["left"]["right"], 26)
        self.assertEqual(crossing_table(parse(DEMO), 2)["T"]["left"]["right"], 94)

    def test_route_through_other_doors_is_an_error(self):
        # Every room is open, so there is a way through on every row.
        table = {"O": cross_plan(["##.##", "#...#", ".....", "#...#", "##.##"])}
        with self.assertRaises(ValueError):
            cross_names(["OOO", "OOO", "OOO"], table)


class Part1Test(unittest.TestCase):
    def test_matches_searching_the_whole_map(self):
        rooms = parse(DEMO)
        for expansions in range(4):
            self.assertEqual(part1(rooms, expansions), search_whole_map(rooms, expansions))

    def test_eight_expansions(self):
        self.assertEqual(EXPANSIONS, 8)
        self.assertEqual(part1(parse(DEMO)), 350210)

    def test_random_floor_plans(self):
        rng = random.Random(12)
        demo = parse(DEMO)
        same_doors = {name: [] for name in demo}
        wanted = {name: doors_that_join(room.plan) for name, room in demo.items()}
        for walls in itertools.product("#.", repeat=9):
            inside = ["".join(walls[i : i + 3]) for i in (0, 3, 6)]
            plan = ["##.##", f"#{inside[0]}#", f".{inside[1]}.", f"#{inside[2]}#", "##.##"]
            for name in demo:
                if doors_that_join(plan) == wanted[name]:
                    same_doors[name].append(plan)
        for _ in range(30):
            rooms = {
                name: Room(room.names, rng.choice(same_doors[name])) for name, room in demo.items()
            }
            for expansions in range(3):
                self.assertEqual(part1(rooms, expansions), search_whole_map(rooms, expansions))


def doors_that_join(plan: list[str]) -> dict[str, set[str]]:
    return {side: set(others) for side, others in cross_plan(plan).items()}


if __name__ == "__main__":
    unittest.main()
