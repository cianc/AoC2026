# Day 2: Fulminating Farmland

[Puzzle](https://adventofcode.com/2026/day/2) · [Solution](solution.py) · [Tests](test_solution.py) · [Visualisation](https://cianc.github.io/AoC2026/day02/viz.html)

**Spoilers below.**

## The problem

A robot moves forward along an endless line of waypoints that repeats six colours: red, orange, yellow, green, blue, violet. It starts on red. Each letter of a program sends it to the *next* waypoint of that colour.

- **Part 1:** how far does the program take it?
- **Part 2:** before each move, the robot now takes whichever remaining instruction goes furthest. How far does it go?

The catch in part 1 is that the robot always moves, so going from a colour to itself is a distance of 6, not 0. Part 2 sounds like a lot of choices, but nearly all of them turn out to be made for you.

## The concept

- **Modular arithmetic** is counting that wraps round, like hours on a clock. The line of waypoints never ends, but only the position within the repeating six matters. You get that from the remainder after dividing by 6, written `% 6`.
- **A greedy algorithm** makes the best-looking choice at each step and never goes back. That is simple and fast, but it doesn't always give the best result overall. Part 2 tells you to be greedy, and here it also happens to be the best you can do.

Modular arithmetic also turns up in clocks and calendars, circular buffers, hashing and cryptography. Greedy methods are used for things like Huffman coding and scheduling.

## The solution

Number the colours by their place in `roygbv`: red is 0, orange is 1, and so on up to violet, which is 5. There are *n* = 6 of them.

### Part 1: work out each move directly

For a move from position *s* to position *d*, the distance is `((d - s) + n) % n`. There is one special case: if the colours match, the distance is *n*.

```python
def distance(source: str, destination: str) -> int:
    if source == destination:
        return len(COLOURS)
    return (COLOURS.index(destination) - COLOURS.index(source)) % len(COLOURS)
```

The code leaves out the `+ n` because Python's `%` is never negative when *n* is positive. Many other languages need it.

Here is `oyoryo`:

| Move | Calculation | Distance |
| --- | --- | --- |
| r → o | (1 − 0) % 6 | 1 |
| o → y | (2 − 1) % 6 | 1 |
| y → o | (1 − 2) % 6 | 5 |
| o → r | (0 − 1) % 6 | 5 |
| r → y | (2 − 0) % 6 | 2 |
| y → o | (1 − 2) % 6 | 5 |

The total is 19.

**Why it is correct.** Moving forward by `(d - s) % n` lands on the right colour, and any smaller number of steps doesn't. When that gives 0, the robot is already on the colour, so the next one is a full lap ahead.

### Part 2: use up one colour at a time

The furthest move is always to the current colour, at 6. The next furthest is the colour just *before* it in the pattern, at 5, then the one before that, at 4.

So the robot stays on a colour until it runs out, then moves to the nearest remaining colour *backwards* in the pattern. Starting from red, the colours come out in the order r, v, b, g, y, o, skipping any that aren't in the program.

That means there is no need to choose move by move. For a colour with *c* instructions, there is one move to reach it, at distance *d*, and then *c* − 1 full laps:

```python
for colour in COLOURS[0] + COLOURS[:0:-1]:   # r v b g y o
    if counts[colour]:
        total += distance(current, colour) + (counts[colour] - 1) * len(COLOURS)
        current = colour
```

For `oyoryo`, there is one r, two y and three o:

| Colour | Arrive | Repeats | Added |
| --- | --- | --- | --- |
| r | 6 | none | 6 |
| y | 2 | 1 × 6 | 8 |
| o | 5 | 2 × 6 | 17 |

The total is 31, up from 19.

![Two sets of bars show the distance of each move in oyoryo. In the original order, all six moves fall short of 6, for a total of 19. Rearranged as ryyooo, only two moves are short of 6, for a total of 31.](viz.svg)

### Is greedy really the best?

The puzzle doesn't say so, but yes. Count how far each move falls *short* of a full lap instead of how far it goes. A move falls short by exactly the number of places it goes backwards in the pattern: 0 for the same colour, 1 for the colour before, and so on.

Any order has to visit every colour in the program. Starting at red and only ever counting backwards, you can't do that without going back at least as far as the last colour in the list r, v, b, g, y, o. The greedy order goes back exactly that far and no further, so nothing can beat it.

This gives an even shorter formula: with *m* instructions, the answer is 6 × *m* minus how far back that last colour is. For `oyoryo`, orange is 5 places back, so it is 36 − 5 = 31.

### What changed between the parts

The distance rule stays the same. Part 1 has to follow the order it is given. In part 2 the order stops mattering, so six counts are enough to describe the whole program.

## Complexity

*m* is the number of instructions and *n* is the number of colours, which is 6 here.

| | Time | Extra space |
| --- | --- | --- |
| Part 1 | O(*m* × *n*), which is O(*m*) for a fixed 6 colours | O(1) |
| Part 2 | O(*m* + *n*²), which is O(*m*) for a fixed 6 colours | O(*n*) |

- **Part 1** does one calculation per instruction. Looking up a colour's position with `index` scans up to *n* letters.
- **Part 2** counts the instructions in *m* steps, then loops over *n* colours, with up to *n* steps each to look up positions.

A mapping from colour to position would remove the extra factor of *n*, but with 6 colours it isn't worth it.

Best of several runs on Python 3.13.18, in a small cloud machine:

| Method | *m* = 975 | *m* = 1,000,000 |
| --- | --- | --- |
| Part 1, formula | 0.083 ms | 90 ms |
| Part 1, walk one waypoint at a time | 0.13 ms | 133 ms |
| Part 2, one colour at a time | 0.019 ms | 22 ms |
| Part 2, choose every move using counts | 0.21 ms | 229 ms |
| Part 2, choose every move from a list | 2.4 ms | not run |
| Part 2, shortfall formula | 0.0035 ms | 3 ms |

The first column uses the real input and the second uses random programs.

## Alternatives and trade-offs

**Part 1**

| Approach | Time | Choose it when |
| --- | --- | --- |
| **Naive:** walk one waypoint at a time | O(*m* × *n*) | You want something obviously right, or an independent check |
| **Formula with a special case** (used here) | O(*m*) | You want the code to say what it means |
| **`(d - s - 1) % n + 1`** | O(*m*) | You want no special case. It shifts the range from 0–5 to 1–6 |

**Part 2**

| Approach | Time | Choose it when |
| --- | --- | --- |
| **Naive:** keep a list of what is left, then search it and remove one entry per move | O(*m*²) | The program is short and you want to follow the puzzle word for word |
| **Counts, one move at a time** | O(*m* × *n*) | You need each individual move, for example to print the new program |
| **One colour at a time** (used here) | O(*m*) | You only need the total |
| **Shortfall formula:** 6 × *m* minus the furthest step back | O(*m*) | You want the fastest version and don't mind explaining why it works |

## Pitfalls

- **Treating a repeated colour as 0.** *(Came up here, before any code.)* `oo` gives 1 instead of 7.
- **Multiplying the arrival distance by the count.** *(Came up here, before any code.)* From red, `yyy` is 2 + 6 + 6 = 14, not 3 × 2 = 6. Only the first move is short.
- **Relying on `%` with a negative number** in languages like C, Java or JavaScript. For `bo`, the second move becomes −3 instead of 3, giving a total of 1 instead of 7.
- **Forgetting that the robot starts on red.** `yo` is 2 + 5 = 7. Leaving out the first move gives 5.
- **Using red last in part 2.** The robot starts on red, so red is the furthest first move. `rv` is 6 + 5 = 11. Doing violet first gives 5 + 1 = 6.

## Experiment log

**Model:** Claude Opus 5.6. No other solutions were looked up.

**How part 1 went**
- Asked for the distance of a single move, the owner gave the wrap-around formula straight away.
- The model asked them to try it on `oo`. The owner then added the special case for matching colours.

**How part 2 went**
- The owner's first idea was a mapping from each colour to the others, from furthest to nearest, used to pull the next instruction from a list of what was left.
- Asked what they really needed to know about the remaining instructions, the owner replaced the list with counts.
- The model asked what would happen with 1,000 yellows in a row. The owner saw that they could be added in one go. A try at `yyy` settled how to handle the first move.
- The model worked out that colours always run backwards through the pattern, and wrote the argument for why greedy is best.

**What the model got right first time:** the code for both parts matched the puzzle's examples on its first run.

**What needed fixing:** in the first version of the visualisation, the labels wrapped and overlapped on a phone screen. A screenshot at phone size showed it.

**How the answers were checked:** the site accepted both parts. Part 1 agrees with walking the line one waypoint at a time, and part 2 agrees with choosing every move separately, on the real input and on thousands of random programs. Greedy was also compared with every possible order for all programs of up to 6 instructions.
