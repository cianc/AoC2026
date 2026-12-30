# Day 12: Unfathomable Workshop

[Puzzle](https://adventofcode.com/2026/day/12) · [Solution](solution.py) · [Tests](test_solution.py) · [Interactive lesson](https://cianc.github.io/AoC2026/day12/viz.html)

**Spoilers below.**

**New to these ideas?** Start with the [interactive lesson](https://cianc.github.io/AoC2026/day12/viz.html). It covers the same ground in five short sections of small, animated steps, with a quiz at the end of each. The sections below link to the matching parts.

## The problem

There are 36 types of room, and each has two square diagrams. One is a floor plan of walls and spaces, with a door in the middle of each side. The other is a grid of room names.

Start with room T's grid of names. Eight times over, replace every name with that room's own grid. Then swap every name for its floor plan, and find the fewest steps from the left edge of the map to the right edge.

Finding a shortest path in a maze is routine. The trouble is the size: the finished map is 19¹⁰ squares wide, about 6 trillion, so it can't even be stored.

This is the last day, and its part 2 has no puzzle in it.

## The concept

- **A graph** is a set of places (nodes) joined by links (edges). Here, the nodes are doors and an edge's cost is the steps between two of them.
- **Dijkstra's algorithm** finds the cheapest routes when edges have different costs. It keeps a waiting list and always takes the cheapest place on it next.
- **Dynamic programming** solves a large problem by building up from smaller ones, storing each answer so that it is only worked out once.
- **Summarising a region by its boundary** is the idea that ties them together. If you only pass through a region, all you need to know is what it costs to get from each way in to each way out.

Route planners use that last idea too: they work out in advance what it costs to cross each region, then skip over the regions between you and your destination.

## The solution

### Describe a room by its doors

*[Section 2 of the lesson](https://cianc.github.io/AoC2026/day12/viz.html#2)*

A room has four doors: left, right, ceiling and floor. For anyone passing through, it comes down to six numbers, one for each pair of doors. A pair with no way between them is left out.

Inside a floor plan every step costs 1, so breadth-first search finds these. That makes **level 0**, with a table of numbers for every type of room.

### Build each level from the one below

*[Section 3](https://cianc.github.io/AoC2026/day12/viz.html#3) for the search, and [section 5](https://cianc.github.io/AoC2026/day12/viz.html#5) for the levels*

A block of rooms can be measured the same way. Lay out a room's grid of names, and treat each name as a tile with doors. There are two kinds of hop:

- **Across a tile,** at the cost in the level below's table.
- **Through a doorway** to the next tile, which costs 1.

```python
for other, steps in table[names[row][column]][side].items():
    yield (row, column, other), steps
```

Dijkstra's algorithm then gives the numbers for the whole block. Doing that for every type of room makes the next level's table:

```python
table = {name: cross_plan(room.plan) for name, room in rooms.items()}
for _ in range(layers):
    table = {name: cross_names(room.names, table) for name, room in rooms.items()}
```

With no expansions, the map is already one layer of rooms, so eight expansions need nine layers.

### A small example

Five invented rooms have 3×3 grids. T's grid is:

```
ATB
TDT
CTD
```

T joins all four of its doors, and each of the others joins only two. The D in the centre blocks the direct way, so the route has to go round.

![Level 0 is T's floor plan, 6 steps from left to right. Level 1 is T's grid of rooms, crossed over the top in 26 steps. Level 2 is the same grid with each tile standing for a level 1 block, crossed round the bottom in 94 steps.](viz.svg)

- **Level 1:** going over the top takes 26 steps, and round the bottom takes 30.
- **Level 2:** the same grid, but each tile is now a 3×3 block. The top takes 106 steps and the bottom takes 94.

The best route has changed, so each level needs a search of its own.

### Why Dijkstra's algorithm is right

When a door is the cheapest on the waiting list, any other way to it would have to go through a door that costs at least as much already. Hops never have negative costs, so nothing can beat it.

### The property it relies on

*[Section 4 of the lesson](https://cianc.github.io/AoC2026/day12/viz.html#4)*

A block of 19×19 rooms has 19 doors in each side, not one. Six numbers are only enough if every way through uses the middle ones. Otherwise a route could come out of one block by a door that doesn't match the next block's way in.

That is true of the real input, at every level: the other doors lead only to dead ends. The puzzle doesn't promise it, so the code starts a search from every door around the edge and stops with an error if one of the others leads through.

**Why the whole method is correct.** With that property, any route across the map passes through each block from one middle door to another. Swapping that stretch for the block's shortest crossing never makes the route longer, so searching the blocks finds the same best route as searching the squares.

## Complexity

*n* is the width of a diagram, *k* is the number of room types and *d* is the number of expansions.

| | Time | Space |
| --- | --- | --- |
| Floor plans | O(*k* × *n*²) | O(*n*²) |
| Each level | O(*k* × *n*³ log *n*) at worst | O(*n*² + *k*) |
| Altogether | O(*d* × *k* × *n*³ log *n*) at worst | O(*k* × *n*²), mostly the input |

- **One search** covers 4*n*² doors, with a few hops from each, so it takes O(*n*² log *n*).
- **Each block** is searched from all 4*n* doors on its edge, to check the property above. Without that check, four searches would do. In practice the extra ones are cheap, because they start in dead ends.
- **The number of squares** in the map, *n*²⁽ᵈ⁺²⁾, never comes into it.

Measured on Python 3.13.18, in a small cloud machine, on the real input (36 rooms, 19 wide):

| | Time |
| --- | --- |
| Everything | 0.43 s |
| Each level | about 0.05 s |

Every level looks at 61,520 doors, however big the blocks are.

## Alternatives and trade-offs

| Approach | On the real input | Choose it when |
| --- | --- | --- |
| **Naive: build the whole map and search it** | 5.3 s with one expansion. With eight, about 4 × 10²⁵ squares | There are few expansions. The tests use it as a check |
| **Store every pair of doors on a block's edge** | 2,850 pairs per block at level 1, and about a million at level 2 | The doors that matter aren't always in the middle, and there are few levels |
| **Table for each level** (used here) | 0.43 s | Blocks can be summed up by a few numbers |
| **Start from T and work down,** remembering each answer | not measured | Only a few room types are ever used, since it skips the rest |

## Pitfalls

The numbers here are for the five small rooms, which are in the tests.

- **Forgetting a pair of doors.** *(Came up here, before any code.)* Without ceiling to floor, the first three answers are still right: 26, 94 and 310. The fourth is 1,016 instead of 1,014.
- **Counting hops instead of steps.** Both ways round T's grid take the same number of hops, so breadth-first search can't tell them apart. Written in the same order as this code, it says 30 instead of 26.
- **Missing the step through a doorway.** Leaving out the 1 between tiles gives 22 instead of 26.
- **Being one level out.** With eight layers instead of nine, the answer after eight expansions is 109,614. It should be 350,210.
- **Keeping the route from the level below.** Going over the top is best at level 1, but at level 2 it takes 106 steps instead of 94.
- **Assuming one door per side.** A 3×3 grid of rooms that are all open has a way through on every row. The code raises an error rather than give a wrong answer.

## Experiment log

**Model:** Claude Opus 5.6, at medium effort. The visualisation was later rebuilt at max effort (see below). No other solutions were looked up.

**How it went**
- Asked about a corridor of just two types of room, the owner saw that each only needs measuring once.
- Moving to a grid, the owner added the ceiling and floor doors but missed the pair between them. The model filled it in.
- The owner saw that an expanded block could be measured once and reused in the same way.
- The model pointed out that a block has many doors on each side, using an example where two shortest routes don't meet. The owner worked out that only four of a block's doors could be usable. The model then checked the real input and found that this holds at every level.
- The owner gave the step that repeats it: each level uses the results of the one before.
- On hops with different costs, a table of two waiting places helped. The owner picked the cheaper one and explained why it was safe, which is the reasoning behind Dijkstra's algorithm. The model supplied the name.
- In the summary, the owner also spotted that the first level doesn't need Dijkstra's algorithm, because every step there costs 1.

**What the model got right first time:** the code matched the puzzle's example on its first run.

**What the model got wrong:** one of its own tests expected the wrong number, because it had missed a shorter way round. The first draft of the visualisation also said the wrong route was shorter at level 1.

**How the answer was checked:** the site accepted it. Building and searching the whole map also gives the same step counts, for the puzzle's example with up to four expansions and for the real input with up to one. Random floor plans are compared the same way in the tests.

### Rebuilding the visualisation

The [first version](https://github.com/cianc/AoC2026/blob/12851fc/day12/viz.html) was made at medium effort. It was a single run of 28 steps. The owner then switched the same model to max effort, and asked for more animation and more detail, in simple steps, with a quiz at the end of each section and anything else that would help.

It isn't a fair test of effort alone, because the request was more detailed too.

| | First version | Rebuilt version |
| --- | --- | --- |
| Shape | One run of steps | Five sections |
| Steps | 28 | 50 |
| Quiz questions | None | 16, each with a picture and a reason for every answer |
| Things to do | Tap a tile to look inside it | The same, plus picking the next door in the search and drawing your own room |

**What the model added beyond the request**
- Aims taken from the conversation above. The pair of doors that was missed, the doors that don't meet and the level that is easy to miscount each have their own step and question.
- "Walkers" who all move at the same speed, to show why the cheapest door on the list is final.
- The matching lines of code, marked at each step.

**What it got wrong along the way**
- The first draft never said why it is safe to forget what is inside a block. The model noticed when it read the lesson through, and added a step.
- On a phone, quiz answers were explained below the bottom of the screen.
- Zooming out to the full map ended on a blank grey square. Now the names of the blocks fade in, and it ends on T's grid.

**How it was checked:** its results match `solution.py` on the five rooms at every level, and on 400 random floor plans and 400 random grids. Every step was opened in Chrome at desktop and phone sizes. It hasn't been tried in Safari or Firefox, or on a real phone.
