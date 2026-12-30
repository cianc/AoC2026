# Day 11: Sprawling Warehouse

[Puzzle](https://adventofcode.com/2026/day/11) · [Solution](solution.py) · [Tests](test_solution.py) · [Visualisation](https://cianc.github.io/AoC2026/day11/viz.html)

**Spoilers below.**

## The problem

A short program works on a single number, `acc`. Each line either adds to it or subtracts it from something, and some lines only run if `acc` is above or below a limit.

- **Part 1:** start from your item's number, 2026, and find where the program ends up.
- **Part 2:** find how many starting numbers end up on 2026.

Part 1 is just running the program. Part 2 has no limit on the starting numbers, and there turn out to be far too many answers to find, or even list, one at a time.

## The concept

- **The preimage** of a result is the set of every input that produces it. Part 2 asks for the size of one.
- **Working backwards** finds it by undoing the last step, then the one before, and so on up to the start.
- **An interval** is a run of neighbouring whole numbers, stored as just its lowest and highest. Whether it holds ten numbers or a trillion, it takes the same space and the same work.

The same idea is used to check programs without running them: "what must be true before this line, for that to be true after it?" Tracking values as intervals also turns up in compilers, calendars and collision detection.

## The solution

### Part 1: run it

Both kinds of line fit one shape, `acc = sign * acc + number`, with a sign of 1 or −1. Each line is stored that way, with an optional condition.

### Part 2: run it backwards

This small program should finish on 8:

```
acc = 22 - acc if acc < 16
acc = acc + -5 if acc > 12
acc = acc + -1 if acc > 11
acc = acc + -3
acc = acc + 1 if acc < 8
```

**Undoing one line.** Take the last line and its result, 8. There are two ways to have got there, and each needs checking against the condition:

- **It ran.** Undo the sum: the value was 7. That is below 8, so the line would have run. Possible.
- **It was skipped.** The value was already 8. That isn't below 8, so the line would have been skipped. Possible.

So the value was 7 or 8. Checks can also fail, which leaves one possible value or none.

**Undoing a whole range.** Going up through the next lines, 7–8 becomes 10–11, then 10–12, then 10–12 and 15–17. Now undo the first line, for the range 15–17:

- **It ran.** Take the ends from 22, giving 7 and 5. Subtracting turns a range round, so it is really 5–7. All of those are below 16, so all are possible.
- **It was skipped.** It was already 15–17. But 15 is below 16, so it would have run. Only 16–17 are possible.

In code, `runs` and `skips` are the ranges that pass and fail the condition:

```python
low, high = sorted(sign * (end - number) for end in after)
possible = overlap((low, high), runs)
if skips:
    possible += overlap(after, skips)
```

![Number lines before and after each line of the program. Read upwards, the result 8 becomes 7–8, 10–11, 10–12, then splits into 10–12 and 15–17, and ends as the starting values 5–7, 10–12 and 16–17.](viz.svg)

The answer is 5–7, 10–12 and 16–17, which is 3 + 3 + 2 = 8 starting values.

**Joining up.** After each line, ranges that touch are joined, so 7 and 8 become 7–8. This is what makes the method fast. Without it, every range here would still be a single number.

**Why it is correct.** At each line, a value either passes the condition or fails it, so "ran" and "skipped" cover every case. Checking the condition removes exactly the values that wouldn't have behaved that way. So each step finds all the values that work and no others. No value is counted twice either, because each starting value leads to only one result.

### What changed between the parts

Part 1 follows one value down the program. Part 2 follows sets of values up it. The parsed program is the same.

## Complexity

*m* is the number of lines and *r* is the largest number of ranges held at once.

| | Time | Space |
| --- | --- | --- |
| Part 1 | O(*m*) | O(*m*) |
| Part 2 | O(*m* × *r* log *r*) | O(*m* + *r*) |

- **Part 2:** each line makes at most two ranges out of each one, then sorts them to join them up. The sort gives the log factor.
- **How big *r* can get:** at worst it doubles on every line with a condition. Joining kept it far below that here.

Measured on Python 3.13.18, in a small cloud machine, on the real 181-line program:

| | Time |
| --- | --- |
| Part 1 | 0.02 ms |
| Part 2 | 0.9 s, with at most 136,106 ranges |

## Alternatives and trade-offs

| Approach | On the real program | Choose it when |
| --- | --- | --- |
| **Naive: try every starting number** | 17 µs each, so a trillion would take over six months | The starting numbers are known to be in a small range. The tests use it as a check |
| **Backwards, one value at a time** | Stopped at line 82 of 181, with 4.8 million values | There are few answers, or they are spread out so that ranges wouldn't join |
| **Backwards, with ranges** (used here) | 0.9 s | Answers come in long runs, and each line moves whole ranges without stretching them |
| **Forwards, with ranges:** start with every number, and split wherever a condition does | Stopped at line 78, with 3.6 million pieces | You need the answer for many different results, not just one |

The one-at-a-time version shows why ranges work. When it was stopped, its 4.8 million values were consecutive. They were all one range.

Going forwards, there is no result to rule anything out, so it has to follow starting numbers that never lead to 2026.

## Pitfalls

Three of these use this line:

```
acc = acc + 5 if acc < 10
```

- **Forgetting to check the condition when a line is skipped.** *(Came up here, before any code.)* A result of 8 can't have come from 8, because 8 would have run and become 13. It only comes from 3.
- **Running the line forwards when you meant to undo it.** *(Came up here, before any code.)* The values that could lead to 6–14 are 1–14. Running the line on 6–14 answers a different question.
- **Letting the limit itself count.** 10 isn't below 10. Treat it as if it were, and a result of 15 seems to come from 10 as well as 15.
- **Not turning the range round.** Undoing `22 - acc` on 15–17 gives 7 and 5. Leave them in that order and the range looks empty. The small program then loses all its ranges but one, and finds only 16–17.
- **Counting `high - low`.** Both ends are included, so 5–7 is three values. Without the `+ 1`, the small program gives 5 instead of 8.
- **Not joining ranges.** The answer would still be right, but the real program had reached 4.8 million ranges of one number each when it was stopped.

## Experiment log

**Model:** Claude Opus 5.6. No other solutions were looked up.

**How part 1 went**
- The owner traced a small program by hand, including a value exactly on the limit, and chose to store it as a list with optional conditions.
- The model suggested giving both kinds of line the same `sign` and `number` shape.

**How part 2 went**
- The owner proposed working backwards from the result, growing a tree of possible values.
- Undoing one line for three results, the owner got two right, but let 8 come from 8. The model pointed out that the line would have run.
- The model tried that idea on the real program. The list grew too long to finish, but its values were consecutive, and from that the owner saw that ranges could be stored instead.
- To undo a line for the range 6–14, the owner first ran it forwards. After the model worked through the "ran" half, the owner gave both ranges correctly. The model added the joining.

**What the model got right first time:** the code for both parts matched the puzzle's examples on its first run.

**How the answers were checked:** the site accepted both parts. For part 2, the ends of every range found, and a number inside it, were run forwards and finished on 2026. The same check on the gaps between ranges never did. Thousands of small random programs also match trying every start.
