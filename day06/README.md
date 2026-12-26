# Day 6: Obscured Airfield

[Puzzle](https://adventofcode.com/2026/day/6) · [Solution](solution.py) · [Tests](test_solution.py) · [Visualisation](https://cianc.github.io/AoC2026/day06/viz.html)

**Spoilers below.**

## The problem

Lights are arranged in a square grid, each wired to the ones above, below, left and right. You don't get the grid. You only get a list of which lights are wired together, and their numbers say nothing about where they are.

- **Part 1:** which light is in the exact middle?
- **Part 2:** given the final coordinates of three lights, where does one particular light end up?

It looks as if you have to untangle the whole grid first. You don't. Counting wires is enough for both parts.

## The concept

- **Distance in a graph.** The distance between two lights is the fewest wires you have to follow to get from one to the other. Breadth-first search, from day 5, finds it by exploring in rounds.
- **Searching from many places at once.** A search can start from a whole set of lights. Each light it reaches then gets its distance to the *nearest* starting light. This is called a multi-source search.
- **Manhattan distance** is the steps across plus the steps up or down, like walking along city blocks. In a full grid, it is exactly the number of wires.
- **Trilateration** is finding a position from its distances to known points. GPS does this with satellites.
- **An invariant** is something that stays the same when other things change. Turning or flipping the grid moves every light, but not the number of wires between them.

## The solution

### Part 1: peel the grid from the outside in

Lights inside the grid have four wires. Only lights on the edge have two or three. So start with the whole edge and work inwards, one layer at a time:

```
0  0  0  0  0
0  1  1  1  0
0  1  2  1  0
0  1  1  1  0
0  0  0  0  0
```

```python
layer = {light for light, others in wires.items() if len(others) < 4}
seen = set(layer)
found = []
while layer:
    found.append(layer)
    layer = {other for light in layer for other in wires[light]} - seen
    seen |= layer
```

The last layer holds one light, and that is the middle.

**Why it is correct.** Each round reaches exactly the lights one step further in, so a light's layer number is its shortest distance to the edge. In a grid with an odd number of rows, only the middle light has the highest one. The code checks that the last layer really does hold a single light.

### Part 2: draw a diamond for each distance

Here is a small manual, with light 1 at 12,21, light 2 at 11,20 and light 3 at 11,22. Where is light 8?

```
5-2,7
4-2,1,3
9-2,1
8-7,3
6-1,3
7-4
```

A search from light 1 shows that light 8 is 3 wires away. So its steps across and its steps up or down add up to 3, which puts it somewhere on a diamond around 12,21. Lights 2 and 3 give two more diamonds, and light 8 must be on all three.

![On the left, the diamonds around lights 1, 2 and 3 meet at two positions, 10,22 and 11,23. On the right, a fourth diamond around light 7 passes through only 10,22, which settles it.](viz.svg)

Three diamonds aren't always enough. Here they meet at both 10,22 and 11,23. But some *other* lights have only one possible position. Light 7 must be at 10,21, so it becomes a new marker with a diamond of its own, and that rules out 11,23.

```python
where = positions(light)
if len(where) == 1:
    placed[light] = where.pop()
    steps[light] = distances(wires, light)
    possible &= diamond(placed[light], steps[light][target])
```

**Why it is correct.** The number of wires between two lights equals the steps across plus the steps up or down, whichever way round the grid is. So the target must be on every diamond. A light is only used as a marker when a single position fits, which makes that position certain. If one position is left for the target, it has to be the right one.

**When it gets stuck.** Distances don't always settle everything. If the known lights are in a straight line, the grid could be flipped across that line and every distance would still match. It can also stall on a few small grids where the known lights are bunched together. The code raises an error in those cases instead of guessing.

### What changed between the parts

Both parts are the same search with a different start. Part 1 starts from the whole edge, and part 2 starts from one light at a time. Part 2 then turns those distances into coordinates.

## Complexity

*L* is the number of lights. Each has at most four wires, so the number of wires is less than 2 × *L*.

| | Time | Space |
| --- | --- | --- |
| One search | O(*L*) | O(*L*) |
| Part 1 | O(*L*) | O(*L*) |
| Part 2, with *m* markers | O(*m* × *L*) for the searches, plus the diamonds | O(*m* × *L*) |

A diamond *s* steps wide has 4 × *s* points, so drawing one is cheap. In the worst case, part 2 could turn every light into a marker, which would be O(*L*²) for the searches alone. On the real grid, the three known lights left 13 positions, and one extra marker was enough.

Best of several runs on Python 3.13.18, in a small cloud machine, on the real 41 × 41 grid:

| Method | Time |
| --- | --- |
| Reading the manual | 1.3 ms |
| Part 1, one search from the edge | 0.67 ms |
| Part 1, a separate search from every light | 92 ms |
| Part 2, diamonds | 8.6 ms |
| Part 2, rebuild the grid, then turn and flip it | 4.7 ms |

## Alternatives and trade-offs

**Part 1**

| Approach | Time | Choose it when |
| --- | --- | --- |
| **Naive:** search from every light until it reaches an edge | O(*L*²) at worst | You want something simple to check against |
| **One search from the whole edge** (used here) | O(*L*) | Almost always |
| **Follow straight lines** from a light in four directions | O(*L* × √*L*) | You want to see the grid's rows and columns. You have to work out which wire goes straight on, which takes extra care |

**Part 2**

| Approach | Time | Choose it when |
| --- | --- | --- |
| **Diamonds** (used here) | O(*m* × *L*) | You only need one light, and the known lights are well spread out |
| **Rebuild the grid,** then try all eight ways round | O(*L*) | You need every position, or it has to work for any known lights that aren't in a line |
| **Rebuild it neighbour by neighbour** | O(*L*) | You don't know that the grid is square or complete |

Rebuilding is easier than it sounds. Pick a corner light *A*, and a second corner *B* on the same side, *N* − 1 wires away. If a light is *a* wires from *A* and *b* wires from *B*, then:

- its column is (*a* − *b* + *N* − 1) / 2
- its row is *a* minus its column

Two searches give the whole layout. It is the sturdier method, and it was used here to check the answer. The solution keeps the diamonds because they came out of the discussion and show the idea more clearly.

## Pitfalls

- **Looking for the light with four wires.** *(Came up here, before any code.)* That works for 3 × 3, but in a bigger grid every light away from the edge has four. The real grid has 1,521 of them.
- **Only leaving out the previous layer.** *(Came up here, before any code.)* A light's neighbours include the layer it was reached from. On a 5 × 5 grid the layers then go 16, 8, 13, 12, 13, 12 and so on for ever. Leave out everything seen so far.
- **Reading the wires as one-way.** In the small manual, lights 1, 2 and 3 have no line of their own, and light 4's line lists only three of its four wires.
- **Expecting three diamonds to meet at one point.** *(Came up here, before any code.)* For light 8 in the small manual, they meet at two.
- **Turning and flipping when there is no need.** *(Came up here, before any code.)* The three coordinates given are already final, and the distances don't depend on which way round the grid is.
- **Known lights in a line.** With only lights 2, 4 and 3 known in the small manual, light 7 could be on either side of them.

## Experiment log

**Model:** Claude Opus 5.6. No other solutions were looked up.

**How part 1 went**
- The owner saw at once that four connections only marks the middle of a 3 × 3 grid, and suggested comparing the distances to the edge in four directions.
- The model pointed out that the list doesn't say which wire goes straight on. The owner replied that turns don't matter, only the shortest path to an edge, which was the key idea.
- Asked how to get every distance from a single search, the owner proposed working from the outside in.

**How part 2 went**
- The owner found the question hard to picture. An interactive grid to turn and flip onto three marks made clear what was being asked.
- The model suggested comparing the number of wires with the coordinates. The owner then worked out that one distance gives a diamond of possible positions, and that several diamonds can be intersected.
- The owner expected the three diamonds to meet at one point. Light 8 showed that they might not. The owner used its wire to light 7 to settle it, and that became the method.

**What the model got right first time:** the code for both parts matched the puzzle's example on its first run.

**What the model got wrong:** it said rebuilding the whole grid would be fiddly. While checking the answer, it found that two searches from neighbouring corners do it, which is simpler and sturdier than the method it had recommended.

**How the answers were checked:** the site accepted both parts. For part 1, searching separately from every light gives the same middle. For part 2, rebuilding the whole grid gives the same position. On 600 random grids, the diamonds were right 549 times, undecided 51 times and never wrong.
