# Day 5: Rhythmic Factory

[Puzzle](https://adventofcode.com/2026/day/5) · [Solution](solution.py) · [Tests](test_solution.py) · [Visualisation](https://cianc.github.io/AoC2026/day05/viz.html)

**Spoilers below.**

## The problem

A microwave's screen starts at 0. Each of its buttons changes the number on the screen in its own way: adding digits to the end, multiplying, dividing and rounding down, swapping some digits for others, converting to octal (base 8), or deleting the last digit.

- **Part 1:** which numbers can you reach in at most three presses?
- **Part 2:** which numbers can you *ever* reach, if the screen holds at most four digits and a press that would go over does nothing?

In both parts, the answer is the sum of the different numbers. The hard part is covering every possible sequence of presses without drowning in repeats, and in part 2, knowing when to stop.

## The concept

- **A graph** is a set of things with links between them. Here the things are numbers, and a button press is a link from one number to another. You never build the graph. You just follow links as you need them.
- **Breadth-first search** explores a graph in rounds: everything one step away, then everything two steps away, and so on. It keeps a record of what it has seen, so it never explores the same thing twice.
- **A fixed point** is where repeating a step changes nothing. Part 2 stops when a round adds no new numbers.

Breadth-first search is used for shortest routes in mazes and networks, for solving puzzles like sliding tiles, and for crawling web pages. Going until nothing changes also appears in compilers and in garbage collection, where a program works out which memory can still be reached.

## The solution

### Pressing one button

`press(button, value)` returns the number on the screen after one press. Appending to 0 replaces it, and that needs no special case: `int("0" + "7")` is already 7.

### Exploring in rounds

```python
seen = {0}
new = {0}
rounds = 0
while new and rounds < presses:
    results = {press(button, value) for value in new for button in buttons}
    new = {value for value in results - seen if value <= largest}
    seen |= new
    rounds += 1
```

Each round presses every button, but only from the numbers that were new in the round before. Here is a microwave with the buttons `[3] [*2] [bksp]`, for two rounds:

| Round | Press from | Results | New | Seen so far |
| --- | --- | --- | --- | --- |
| Start | | | 0 | 0 |
| 1 | 0 | 3, 0, 0 | 3 | 0, 3 |
| 2 | 3 | 33, 6, 0 | 33, 6 | 0, 3, 6, 33 |

The total is 42.

**Why skipping repeats is safe.** If a number has been seen already, it was reached in an earlier round, or earlier in this one. So it had at least as many presses left then as it has now, and anything it leads to will be found anyway.

### With no limit on presses

Part 2 drops the limit on rounds and adds a largest number. A press that goes over does nothing, so the screen stays on a number that has been seen. Throwing the result away has the same effect.

![A grid of the numbers 0 to 99, shaded by the round in which each was first reached using the buttons 5, *3 and /2. Beside it, a bar chart shows 1, 1, 3, 6, 9, 12, 10, 9, 6, 5 and 1 new numbers per round, then none.](viz.svg)

**Why it always stops.** Only 10,000 numbers fit on the screen, and every round has to find at least one new one to carry on.

**Why it has found everything by then.** Every button has been pressed from every number seen, and none of those presses leads anywhere new.

### What changed between the parts

Only the stopping rule. Part 1 stops after three rounds, and part 2 stops when there is nothing left to explore. Recording what was new in each round was optional in part 1, but part 2 depends on it.

## Complexity

*b* is the number of buttons, *k* is the number of presses allowed, and *V* is the number of different numbers reached.

| | Time | Space |
| --- | --- | --- |
| Exploring in rounds | O(*V* × *b*) presses | O(*V*) |
| Trying every sequence of *k* presses | O(*bᵏ*) presses | O(*V*) |

Each number is explored once, with *b* presses. *V* can never be more than the number of sequences, and in part 2 it can't be more than 10,000. Each press also takes time proportional to the number of digits, which is small here.

Best of three runs on Python 3.13.18, in a small cloud machine, using the real nine-button microwave:

| Presses allowed | Different numbers | In rounds | Every sequence |
| --- | --- | --- | --- |
| 3 | 90 | 0.05 ms | 0.2 ms (819 presses) |
| 5 | 2,272 | 1.5 ms | 10 ms (66,429 presses) |
| 6 | 11,813 | 5.1 ms | 93 ms (597,870 presses) |
| No limit, four digits | 9,114 | 18 ms | impossible |

The rows with a limit on presses have no limit on digits, which is why six presses can reach more numbers than the last row.

## Alternatives and trade-offs

| Approach | Time | Choose it when |
| --- | --- | --- |
| **Naive:** one nested loop per press, trying every sequence | O(*bᵏ*) | The number of presses is small and fixed. It is easy to get right, but can't do part 2 |
| **Breadth-first search** (used here) | O(*V* × *b*) | There is a limit on presses, or you want the fewest presses for each number |
| **Depth-first search:** follow one chain as far as it goes, then back up | O(*V* × *b*) | There is no limit on presses. It took 14 ms on part 2, a little less than going in rounds. With a limit, it needs extra care (see pitfalls) |
| **Check all 10,000 numbers repeatedly,** adding links until nothing changes | O(*V* × 10,000 × *b*) at worst | Hardly ever. It is simple, but presses buttons from the same numbers over and over |

## Pitfalls

- **Recording only the final number.** With one button, `[3]`, and two presses, the end of the innermost loop only ever sees 33. The answer should include 0 and 3 as well, because "at most two" covers fewer presses.
- **Assuming that nothing happens to a 0.** Multiplying or deleting leaves 0 alone, but a button like `[0->5]` doesn't. With `[3] [0->5]` and one press, ignoring it misses 5.
- **Going depth-first with a limit on presses.** With `[1] [2] [*2]` and two presses, following `[1]` then `[*2]` reaches 2 with no presses left. If 2 is then marked as seen, pressing `[2]` first gets skipped, and 4, 21 and 22 are never found.
- **Cutting off extra digits instead of ignoring the press.** With `[6] [*2]` on a two-digit screen, 66 × 2 = 132 must leave 66 on the screen. Keeping the last two digits gives 32, which can't really be reached.
- **Having no limit at all.** Without a limit on presses or digits, `[3]` alone gives 3, 33, 333 and so on for ever.

## Experiment log

**Model:** Claude Opus 5.6. No other solutions were looked up.

**How part 1 went**
- The owner started with nested loops, one per press, and worked out the small microwave correctly by hand.
- Asked about a microwave with only `[3]`, the owner saw that numbers must be recorded at every level, and chose a set to deal with repeats.
- The model asked how to avoid exploring the same number again. The owner asked for the question to be rephrased. Put as "which numbers would you bother pressing buttons from in round 2?", it got the answer straight away: only numbers you haven't seen before.
- The owner then described the whole search in rounds. The model supplied the name, breadth-first search.

**How part 2 went**
- The owner gave both changes in one go: drop numbers that are too big, and stop when there is nothing new.

**What the model got right first time:** the code for both parts matched the puzzle's example on its first run.

**What the model got wrong:** its first question about avoiding repeats was too abstract, and packed in several ideas at once. A concrete picture, with one sheet of paper per round, worked better.

**How the answers were checked:** the site accepted both parts. Trying every sequence gives the same result for part 1, and a depth-first search gives the same result for part 2, on the real input and on thousands of random microwaves.
