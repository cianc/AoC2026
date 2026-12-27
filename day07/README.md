# Day 7: Lava Flows

[Puzzle](https://adventofcode.com/2026/day/7) · [Solution](solution.py) · [Tests](test_solution.py) · [Visualisation](https://cianc.github.io/AoC2026/day07/viz.html)

**Spoilers below.**

## The problem

A document says where places are. Each line gives exact coordinates, a step from another place, or "halfway between" two others. Lines come in any order, some places are described more than once, and many lead nowhere.

- **Part 1:** where is the place called `SHOVEL`?
- **Part 2:** where is the place called `X`?

The two parts sound identical, but the method that finds the shovel finds nothing for `X`. Every route down from it ends at a place that is never described. The document still settles it, and working out how is the interesting part.

## The concept

- **Recursion** solves a problem by solving smaller versions of the same problem. To find a place, first find the places it depends on.
- **Simultaneous equations** are several facts about the same unknowns, all true at once. You can add and subtract them to get new facts.
- **Gaussian elimination** is a systematic way to do that. Use one equation to remove an unknown from all the others, and repeat until each one says something simple.

Recursion over dependencies is how spreadsheets and build tools decide what to work out first. Elimination is used in engineering, computer graphics, statistics and balancing chemical equations.

## The solution

### Part 1: follow the lines down, then back up

```
SHOVEL is between P and Q
P is +4,-2 from R
Q is +2,+2 from M
Q is between R and S
R is at 10,20
S is at 14,24
```

Start at `SHOVEL` and follow what each line needs until you reach coordinates, then work back up:

| Place | Line used | Result |
| --- | --- | --- |
| P | +4,-2 from R | 14,18 |
| Q | +2,+2 from M | nothing, because M is never described |
| Q | between R and S | 12,22 |
| SHOVEL | between P and Q | 13,20 |

`find` tries each line about a place in turn, and moves on if a line leads nowhere. It also keeps a trail of the places it is in the middle of finding. If a line leads back to one of those, it is going round in a loop and that line is skipped.

**Why it is correct.** Every line is true, so any one that can be followed all the way down gives the right position.

### Part 2: turn every line into an equation

A line isn't really an instruction. It is a fact linking places, and it can be used in any direction. Here is a document where even reading lines backwards isn't enough:

```
X is +3,+2 from A
M is between A and K
M is between B and K
B is at 10,10
```

`K` is never described, so `M` can't be found either. But both lines about `M` have the same middle and one end in common, so their other ends must match: `A` and `B` are the same place.

![Three maps with K in different positions. M moves with K, but A and B always stay together at 10,10, so X is always at 13,12.](viz.svg)

As equations, for the *x* coordinate:

```
(1)   X - A = 3
(2)   2M - A - K = 0
(3)   2M - B - K = 0
(4)   B = 10
```

1. Take (2) away from (3). `M` and `K` both disappear, leaving `A - B = 0`.
2. Use that to remove `A` from (1), leaving `X - B = 3`.
3. Use (4) to remove `B`, leaving `X = 13`.

The code does the same for every line in the document:

```python
new = equation(name, description)
for place in [place for place in new.terms if place in used]:
    new.add(used[place], -new.terms[place])
```

After that, it picks one place still in the new equation and removes it from all the others. At the end, an equation with a single place left gives that place's coordinates. The *x* and *y* equations have the same left-hand side, so they are handled together.

**Why it is correct.** Adding or subtracting true equations gives another true equation. If one says only `X = 13`, it must be right.

**Why it finds everything that can be found.** At the end, each equation has a place of its own that no other equation mentions. If it still mentions another place as well, that other one could be moved and the first would move with it, so neither is settled. That is what happens to `M` and `K`.

### What changed between the parts

Part 1 uses each line in one direction, to find the place on its left. Part 2 treats lines as facts that can be combined, which includes reading them backwards and comparing two of them. Part 2's method can do part 1 as well, but part 1's is much faster when it works.

## Complexity

*L* is the number of lines and *P* is the number of places.

| | Time | Space |
| --- | --- | --- |
| Part 1 | O(places looked at), if nothing is needed twice | O(*L*), plus the depth of the search |
| Part 2 | O(*L* × *P*²) at worst | O(*P*²) at worst |

- **Part 1** visited 158 places on the real document, each once, going 19 deep. If places were shared by many routes, the same work could be repeated many times over, and it would be worth remembering results.
- **Part 2** handles *L* equations. Each one may have to be combined with up to *P* others, each mentioning up to *P* places. In practice most equations mention only a few, and storing just those keeps it far below the worst case.

Best of several runs on Python 3.13.18, in a small cloud machine, on the real document of 811 lines and 920 places:

| Method | Time |
| --- | --- |
| Part 1, recursion | 0.08 ms |
| Part 1, working forwards from the known places | 1.5 ms |
| Part 2, elimination with exact fractions | 25 ms |
| Part 2, NumPy least squares | 169 ms |

NumPy is slower here because it stores every zero in an 811 × 920 table, while the solution stores only the places each equation mentions.

## Alternatives and trade-offs

**Part 1**

| Approach | Choose it when |
| --- | --- |
| **Recursion from the target** (used here) | You need one place, and it depends on a small part of the document |
| **Naive: work forwards** from known places, repeating until nothing changes | You need every place, or the document may have loops |

**Part 2**

| Approach | Places settled | Choose it when |
| --- | --- | --- |
| **Naive: recursion,** as in part 1 | 238, not including X | Lines only need reading in one direction |
| **Use lines in every direction,** repeating until nothing changes | 304, not including X | No two lines need comparing |
| **Link places into groups** whenever two lines share two of their three places | 611, including X | You want to avoid algebra, and don't mind handling several separate cases |
| **Gaussian elimination** (used here) | 611, including X | You want one rule that covers everything |
| **A maths library** | 611, including X | You already use one. It takes less code, but gives rounded decimals, and you have to check separately which answers are really settled |

The other 309 places can't be worked out by any method.

## Pitfalls

- **Giving up when one line leads nowhere.** In the first document, the first line about `Q` needs `M`, which is never described. The second line works.
- **Going round in a loop.** `A is +1,+1 from B` and `B is -1,-1 from A` send simple recursion round for ever, even if a third line gives `A` coordinates.
- **Assuming lines only work forwards.** *(Came up here, before any code.)* From `V is +2,-3 from W`, knowing `V` gives you `W`.
- **Trying to find every place on the way.** *(Came up here, before any code.)* `M` and `K` can't be found. They have to cancel out.
- **Rounding halves too early.** Take `A` at 1,1, `B` at 2,2 and `C` at 4,4, with `P` between `A` and `B`, `Q` between `A` and `C`, and `X` between `P` and `Q`. The halves cancel and `X` is exactly 2,2. Rounding `P` and `Q` down on the way gives 1,1.

## Experiment log

**Model:** Claude Opus 5.6. No other solutions were looked up.

**How part 1 went**
- The owner described the whole method at the first attempt: trace the dependencies down to coordinates, work back up, and drop any line that needs a place that isn't defined.
- The model added the check for loops. The real document turned out to have none.

**How part 2 went**
- With a three-line document, the owner spotted that a line can be read in either direction.
- With the `M` and `K` document, the owner saw at once that the two lines mean `A` and `B` are the same place.
- The model then wrote both ideas as equations and asked the owner to solve them by subtracting. The owner did it by substituting first, then by cancelling in the next example, and summed up the plan as "solving simultaneous equations until we find X".
- The model supplied the name, Gaussian elimination.

**What the model got right first time:** the code for part 1 matched the puzzle's example on its first run. Part 2 has no example, but its first answer was accepted.

**What the model got wrong:** it had several goes at a script to check whether linking places into groups would work, because the script kept using groups that had just been merged. None of that ended up in the solution.

**How the answers were checked:** the site accepted both parts. Working forwards gives the same result as recursion for every place. A maths library settles exactly the same 611 places as elimination, and puts `X` in the same position.
