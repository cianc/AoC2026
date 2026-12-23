# Day 3: Foggy Forest

[Puzzle](https://adventofcode.com/2026/day/3) · [Solution](solution.py) · [Tests](test_solution.py) · [Visualisation](https://cianc.github.io/AoC2026/day03/viz.html)

**Spoilers below.**

## The problem

You have a map of trees on a grid. Count the squares that have a tree at all four corners. What lies along the edges or inside doesn't matter, and squares can overlap.

- **Part 1:** the sides must run along the grid.
- **Part 2:** squares can also be tilted, at any angle.

The hard part is counting every square without counting any of them twice, and without trying far more combinations than you need to.

## The concept

- **Two points fix the rest.** Once you know one side of a square, you know where the other corners must be. So instead of searching for four trees, search for two and *look up* the others.
- **Set membership.** Storing the trees in a set makes "is there a tree here?" take about the same time however many trees there are.
- **Rotating a vector.** A vector here is just a step: so many rows and so many columns. Turning it by 90° means swapping the two numbers and changing one sign.
- **Overcounting on purpose.** If every square is found the same number of times, count them all and divide.

These ideas appear in collision detection, image processing, computer graphics and combinatorics.

## The solution

Positions are `(row, column)`, with rows counted downwards.

### Part 1: pairs in the same row

Take two trees in the same row as the top edge of a square. The gap between them is the side length, so the bottom corners must be that many rows down.

```python
for c1, c2 in combinations(columns, 2):
    bottom = r + c2 - c1
    if (bottom, c1) in trees and (bottom, c2) in trees:
        squares += 1
```

Here is the top row of this map:

```
###
##.
#.#
```

| Top edge | Side | Bottom corners | Square? |
| --- | --- | --- | --- |
| (0,0) and (0,1) | 1 | (1,0) and (1,1) | yes |
| (0,0) and (0,2) | 2 | (2,0) and (2,2) | yes |
| (0,1) and (0,2) | 1 | (1,1) and (1,2) | no, (1,2) is empty |

The other rows add none, so the answer is 2.

**Why it is correct.** Every straight square has exactly one top edge, and that edge is one pair of trees in one row. Checking every pair finds every square, exactly once.

### Part 2: any pair can be a side

A tilted square has no flat top edge, so any two trees could form a side. Take this square:

```
.#..
...#
#...
..#.
```

Go round its corners clockwise and look at the step from each one to the next:

| From | To | Step (rows, columns) |
| --- | --- | --- |
| (0,1) | (1,3) | (1, 2) |
| (1,3) | (3,2) | (2, −1) |
| (3,2) | (2,0) | (−1, −2) |
| (2,0) | (0,1) | (−2, 1) |

Each step is the one before it, turned by 90°. **To turn `(dr, dc)` clockwise, swap the numbers and make the second one negative: `(dc, -dr)`.** Add that turned step to both ends of a side and you have the other two corners.

```python
for (r1, c1), (r2, c2) in permutations(trees, 2):
    dr, dc = r2 - r1, c2 - c1
    if (r2 + dc, c2 - dr) in trees and (r1 + dc, c1 - dr) in trees:
        found += 1
```

This finds the same square once from each side:

![Four copies of the same tilted square with corners A, B, C and D. Starting from A to B, B to C, C to D or D to A builds the same square each time, so four finds divided by four is one square.](viz.svg)

So the last step is to divide by four.

**Why it is correct.** Go clockwise round any square and you get four sides, each one an ordered pair of trees. Each of those pairs builds that square. No other pair does: a side walked backwards builds a different square on the outside, and a diagonal builds a bigger one. So every square is found exactly four times.

The code checks that the total is a multiple of four before dividing. If it ever isn't, something is wrong.

### What changed between the parts

The idea of using two corners to look up the other two survives. What goes is the shortcut that made each square turn up only once. Part 1 had a natural "first" side, the top edge. Part 2 treats all four sides alike, so it counts each square four times and corrects for it at the end.

## Complexity

*t* is the number of trees, and the map is *N* × *N*.

| | Time | Space |
| --- | --- | --- |
| Part 1 | O(*N*³) at worst | O(*t*) |
| Part 2 | O(*t*²) | O(*t*) |

- **Part 1:** a row with *k* trees has *k* × (*k* − 1) / 2 pairs. If every position is a tree, that is about *N*² / 2 for each of *N* rows. On a sparse map it is far less.
- **Part 2:** there are *t* × (*t* − 1) ordered pairs, with up to two lookups each. If every position is a tree, *t* = *N*², so that is O(*N*⁴).
- **Space** is one entry per tree.

Best of three runs on Python 3.13.18, in a small cloud machine:

| Method | Real map: 141 × 141, 1,455 trees | Full map: 40 × 40, all trees |
| --- | --- | --- |
| Part 1, pairs in a row | 0.66 ms | 2.4 ms |
| Part 1, every position and size | 36 ms | 3.1 ms |
| Part 2, every pair, divide by four | 164 ms | 245 ms |
| Part 2, every pair, one direction only | 122 ms | 163 ms |
| Part 2, build squares from each tree | 170 ms | 32 ms |

The best choice for part 2 depends on how crowded the map is. On a full map, many pairs build squares that run off the edge, so building only the squares that fit wins easily.

## Alternatives and trade-offs

**Part 1**

| Approach | Time | Choose it when |
| --- | --- | --- |
| **Naive:** every group of four trees | O(*t*⁴) | Never, beyond a handful of trees. The real map has about 186 billion groups |
| **Every position and every size** | O(*N*³), however few trees there are | The map is small or crowded, and you want the simplest code |
| **Pairs in a row** (used here) | O(*N*³) at worst | The map is sparse, because it only does work where there are trees |

**Part 2**

| Approach | Time | Choose it when |
| --- | --- | --- |
| **Every pair, divide by four** (used here) | O(*t*²) | The map is sparse, and you want code that is easy to explain and check |
| **Every pair, one direction only:** skip pairs unless `dr >= 0 and dc > 0` | O(*t*²) | You want each square found once. Exactly one of the four sides points that way. It is a little faster, but the reason is less obvious |
| **Build every square from each tree** | O(*t* × *N*²) | The map is crowded, or few squares would fit |

## Pitfalls

- **Only pairing neighbouring trees.** *(Came up here, before any code.)* `###`, `...`, `#.#` has one square, but its top corners have a tree between them. Checking only neighbours finds none.
- **Stopping after the first square from a tree.** *(Came up here, before any code.)* `###`, `##.`, `#.#` has two squares that start at the same corner. Stopping early finds one.
- **Using each pair only once in part 2.** The order matters, because A → B and B → A build squares on opposite sides. With `combinations` instead of `permutations`, the tilted square above is found twice instead of four times.
- **Forgetting to divide by four.** The tilted square above gives 4 instead of 1.
- **Turning the step without the minus sign.** Swapping the numbers alone doesn't make a right angle. The tilted square above is then never found.
- **Letting positions wrap round.** In Python, a negative index counts from the end of a list. Without a bounds check, a list-based grid finds a false square in `..#`, `..#`, `##.`. With a set, positions off the map are simply never in it.

## Experiment log

**Model:** Claude Opus 5.6. No other solutions were looked up.

**How part 1 went**
- The owner solved a small map by eye, then described the method: find two trees in a row, and use the gap between them to look up the bottom corners.
- As first described, it stopped too early. Two small maps from the model showed this, and the owner fixed it each time, ending with "scan the rest of the row whether or not previous ones succeeded".

**How part 2 went**
- Given two corners of a tilted square, the owner worked out how far away the other two had to be. The model turned that into the rule for rotating a step.
- The owner said each square would be counted four times. The model's explanation of why didn't make sense to them, so they asked for a visual one. Stepping through the pairs on an interactive picture cleared it up.
- The owner chose to divide by four, and also came up with building every possible square from each tree. That became the independent check.

**What the model got right first time:** the code for both parts matched the puzzle's examples on its first run.

**What the model got wrong:** it explained the overcounting with a dense table when a picture was needed. It also guessed that part 2 would take a second or two, when it takes about a sixth of a second.

**How the answers were checked:** the site accepted both parts. Part 1 agrees with trying every position and size, and part 2 agrees with building every square from each tree, on the real map and on thousands of random ones.
