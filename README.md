# AoC2026

I'm using [Advent of Code 2026](https://adventofcode.com/2026) primarily as a handy set of exercises to experiment with some LLM workflows and visualisations/explainers, and secondarily as a fun set of puzzles.

> **Status:** draft. All 12 days are done.

## Goals

- **Try out some LLM workflows.** Phone as an IDE, collaborative design, TDD, comparing models etc.
- **Try out visualisation.** Find out which kinds of pictures and animations make an algorithm easier to understand.
- **Understand the concepts.** Be able to explain the idea behind each puzzle, why the solution works and when another approach would be better, without having written the code.

This is purely for self-education. I only submit answers to unlock part 2 of each puzzle.

## What each day contains

| File | What it is |
| --- | --- |
| `solution.py` | The solution to both parts |
| `test_solution.py` | Tests, using invented examples |
| `README.md` | An explainer covering the problem, the concept, the solution, complexity, alternatives, trade-offs and pitfalls |
| `viz.html` | An interactive, step-by-step visualisation. Open it from the links under Progress, because GitHub shows the file itself as code. Day 12's is a longer lesson, with quizzes |
| `viz.svg` | A still image from the visualisation |

Each explainer ends with an experiment log of what the model got right, what it got wrong and what fixed it.

## Progress

| Day | Concept | Part 1 | Part 2 | Explainer | Visualisation |
| --- | --- | --- | --- | --- | --- |
| 1 | Frequency counting and top-k selection | Done | Done | [Read](day01/README.md) | [Open](https://cianc.github.io/AoC2026/day01/viz.html) |
| 2 | Modular arithmetic and greedy choices | Done | Done | [Read](day02/README.md) | [Open](https://cianc.github.io/AoC2026/day02/viz.html) |
| 3 | Rotating vectors and set lookups | Done | Done | [Read](day03/README.md) | [Open](https://cianc.github.io/AoC2026/day03/viz.html) |
| 4 | Periods of a string with wildcards | Done | Done | [Read](day04/README.md) | [Open](https://cianc.github.io/AoC2026/day04/viz.html) |
| 5 | Breadth-first search | Done | Done | [Read](day05/README.md) | [Open](https://cianc.github.io/AoC2026/day05/viz.html) |
| 6 | Distances in a graph and trilateration | Done | Done | [Read](day06/README.md) | [Open](https://cianc.github.io/AoC2026/day06/viz.html) |
| 7 | Recursion and Gaussian elimination | Done | Done | [Read](day07/README.md) | [Open](https://cianc.github.io/AoC2026/day07/viz.html) |
| 8 | Working backwards with a formula | Done | Done | [Read](day08/README.md) | [Open](https://cianc.github.io/AoC2026/day08/viz.html) |
| 9 | Constraint propagation and union-find | Done | Done | [Read](day09/README.md) | [Open](https://cianc.github.io/AoC2026/day09/viz.html) |
| 10 | State-space search with A\* | Done | Done | [Read](day10/README.md) | [Open](https://cianc.github.io/AoC2026/day10/viz.html) |
| 11 | Working backwards with ranges | Done | Done | [Read](day11/README.md) | [Open](https://cianc.github.io/AoC2026/day11/viz.html) |
| 12 | Dynamic programming with Dijkstra's algorithm | Done | No puzzle | [Read](day12/README.md) | [Open](https://cianc.github.io/AoC2026/day12/viz.html) |

**One day, two visualisations.** Day 12's was built twice with Claude Opus 5.6. The [first version](https://github.com/cianc/AoC2026/blob/12851fc/day12/viz.html) was made at medium effort. The [current one](https://cianc.github.io/AoC2026/day12/viz.html) was made at max effort, after a request for more animation, smaller steps and a quiz in each section. The [experiment log](day12/README.md#rebuilding-the-visualisation) compares them.

## Running a day

You need Python 3.10 or later and nothing else.

1. Save your puzzle input as `day01/input.txt`.
2. Run the solution, or pass another file, such as the puzzle's example:

   ```
   python day01/solution.py
   python day01/solution.py day01/example.txt
   ```

3. Run that day's tests, if it has them:

   ```
   python -m unittest discover -s day01
   ```

Puzzle text and inputs aren't included, because Advent of Code asks people not to publish them. Git ignores all `.txt` files here for that reason.
