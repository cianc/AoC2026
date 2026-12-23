# Day 1: Dusty Shed

[Puzzle](https://adventofcode.com/2026/day/1) · [Solution](solution.py) · [Tests](test_solution.py) · [Visualisation](viz.html) (download it and open it in a browser)

**Spoilers below.**

## The problem

You have an unordered list of ID numbers with many repeats.

- **Part 1:** find the three IDs that appear most often and multiply them together.
- **Part 2:** do the same for the three that appear least often.

Part 2 looks like part 1 with one comparison flipped. It isn't, and that is the interesting part of the day.

## The concept

There are two ideas here:

- **Frequency counting:** go through the list once, keeping a mapping from each ID to how many times it has appeared.
- **Top-k selection:** pick a few of the largest or smallest items without putting everything in order. In this puzzle, that is three.

Underneath both parts is a question about **online algorithms**, which keep an answer up to date as each item arrives. When can you safely throw information away before you have seen everything?

The same ideas turn up in trending topics, finding the busiest addresses in network traffic, and caches that evict the least frequently used item.

## The solution

### Part 1: keep a running top three

For each ID, add one to its count, then check it against a list of up to three entries:

1. If it is already there, update its count.
2. Otherwise, if there is an empty slot, add it.
3. Otherwise, if its count beats the lowest of the three, replace that one.

```python
if current in top:
    top[current] = count
elif len(top) < 3:
    top[current] = count
else:
    lowest = min(top, key=top.get)
    if count > top[lowest]:
        del top[lowest]
        top[current] = count
```

Here are the last three lines of `2 2 3 3 5 7 7`. After the first four, the top three holds 2 and 3, each with a count of 2.

| Read | Its count | What happens | Top three (ID: count) |
| --- | --- | --- | --- |
| 5 | 1 | empty slot, so it goes in | 2: 2, 3: 2, 5: 1 |
| 7 | 1 | doesn't beat 5's count of 1 | 2: 2, 3: 2, 5: 1 |
| 7 | 2 | beats 5's count of 1 | 2: 2, 3: 2, 7: 2 |

The answer is 2 × 3 × 7 = 42.

**Why it is correct.** After every line, no ID outside the list has a higher count than the lowest one inside it. Only the current ID's count changes, and it can only go up. If that ID is inside the list, the list is still right. If it is outside, it is the only one that could now deserve a place, and we check it straight away.

### Part 2: count first, then choose

Flip that approach and the argument collapses. A rising count can now push an ID *out* of the bottom three, and its replacement could be any ID passed over earlier.

![Two panels compare the methods on the list 2 3 5 7 2 2 2 3 3 5. The running version keeps 2, 3 and 5 and misses 7, which appears once. Counting first correctly keeps 3, 5 and 7.](viz.svg)

When 7 appears, it is only level with the three IDs already there, so it is passed over. Then 2 climbs to a count of 4 and 7 deserves its place, but 7 never comes up again, so nothing rechecks it.

The fix is to finish counting, then go through the different IDs once:

```python
for current, count in counts.items():
    if len(bottom) < 3:
        bottom[current] = count
    else:
        highest = max(bottom, key=bottom.get)
        if count < bottom[highest]:
            del bottom[highest]
            bottom[current] = count
```

**Why it is correct.** The counts are final before anything is ruled out. An ID is only dropped when three others have counts at least as low, and that can't change later.

### What changed between the parts

Part 1's shortcut relies on counts only going up, which helps when you want the highest. Part 2 wants the lowest, so the same fact works against it.

### Ties

If third place is tied, there is no single right answer. Both parts raise an error instead of silently picking one. The puzzle doesn't promise this won't happen, but the input used here has no such tie.

## Complexity

*n* is the number of lines and *k* is the number of different IDs, so *k* ≤ *n*.

| | Time | Space |
| --- | --- | --- |
| Part 1 | O(*n*) | O(*k*) |
| Part 2 | O(*n* + *k*) = O(*n*) | O(*k*) |

- **Part 1** does one mapping update per line, which takes constant time on average, plus a check of at most three entries. The tie check at the end adds *k* steps.
- **Part 2** does one mapping update per line, then checks at most three entries for each of the *k* IDs.
- **Space** is mostly the mapping, with one entry per ID. The list of three never grows.

Best of several runs on Python 3.13.18, in a small cloud machine:

| Method | *n* = 2,033, *k* = 500 | *n* ≈ 1,000,000, *k* ≈ 200,000 |
| --- | --- | --- |
| Part 1, running top three | 0.46 ms | 399 ms |
| Part 2, count then choose | 0.14 ms | 168 ms |
| Count, then sort (part 1) | 0.08 ms | 175 ms |
| Count, then heap (part 1) | 0.07 ms | 163 ms |
| Count each ID separately (part 1) | 6.3 ms | not run |

The first column uses the real input and the second uses random IDs. The running version is the slowest of the sensible options, because it does its check on every line in plain Python, while `Counter` counts in fast built-in code. Its advantage is having an answer at every moment, not speed.

## Alternatives and trade-offs

| Approach | Time | Choose it when |
| --- | --- | --- |
| **Naive:** for each different ID, scan the whole list to count it | O(*n* × *k*) | The list is tiny, or you can't spare memory for a mapping |
| **Count, then sort** by count | O(*n* + *k* log *k*) | You want the shortest code, or the full ranking. This is the practical choice for a puzzle this size |
| **Count, then heap:** `heapq.nlargest(3, counts, key=counts.get)` | O(*n* + *k* log *m*) for the top *m* | You want the top *m* of a very large set |
| **Running top three** (part 1 here) | O(*n*) | Data keeps arriving and you need the answer at any time |
| **Count, then one pass** (part 2 here) | O(*n*) | You need one answer at the end, for highest or lowest |

A running *bottom* three is possible with more bookkeeping: group the IDs by count, so that when one leaves you can find its replacement. Least-frequently-used caches work this way.

## Pitfalls

- **Checking for an empty slot first.** *(Came up here, before any code.)* In `5 5 5 8 2`, 5 fills all three slots. Check whether the ID is already in the list first.
- **Flipping part 1 for part 2.** *(Came up here, before any code.)* `2 3 5 7 2 2 2 3 3 5` ends with 2, 3 and 5 instead of 3, 5 and 7.
- **"Fixing" the flipped version by also swapping on ties.** That gets the list above right, but fails on `2 3 5 7 3`: it ends with 3, 5 and 7 instead of 2, 5 and 7. When 7 pushes out 2, nothing brings 2 back.
- **Multiplying the counts instead of the IDs.** For `4 9 4 7 9 4 2 7 9 4`, the counts give 4 × 3 × 2 = 24. The IDs give 4 × 9 × 7 = 252.
- **Not noticing a tie.** In `1 1 1 2 2 3 4`, IDs 3 and 4 tie for third. `Counter.most_common(3)` returns 3 without any warning.

## Experiment log

**Model:** Claude Opus 5.6. No other solutions were looked up.

**How part 1 went**
- The owner's first idea was to count, sort and take the first three, which works.
- Asked how to avoid sorting everything, the owner proposed the running top three.
- The model asked for a walkthrough of `5 5 5 8 2`. The owner spotted the empty-slot case. After a nudge to apply the rule to the second 5, the owner added the rule for updating an existing entry.

**How part 2 went**
- The model asked whether flipping part 1 would work. The owner thought it would, with more churn in the list.
- The model gave a list that breaks it. From that, the owner saw that an updated entry was never rechecked, and proposed counting everything first and then going through the unique IDs. The model had listed that approach as an alternative during part 1.

**What the model got right first time:** the code for both parts matched the puzzle's example on its first run.

**What the model added:** the tie check, and storing the three entries as a mapping.

**What needed fixing:** in the first version of the visualisation, the controls covered part of the second panel on a phone screen. A screenshot at phone size showed it.

**How the answers were checked:** the site accepted both parts. Both also match the puzzle's example, and agree with sorting on the real input and on thousands of random lists.
