# Day 8: Word Pass

[Puzzle](https://adventofcode.com/2026/day/8) · [Solution](solution.py) · [Tests](test_solution.py) · [Visualisation](https://cianc.github.io/AoC2026/day08/viz.html)

**Spoilers below.**

## The problem

A short seed grows into a long string, one step at a time. Step *N* takes the *N* letters starting at letter *N*, reverses them, and adds them to the end. The password is a slice of the result.

- **Part 1:** the password starts a thousand or so letters in.
- **Part 2:** it starts 100 trillion letters later.

Part 1 only needs care with counting. In part 2, the string would take about 100 terabytes to store, so you have to find a few letters without building the rest.

## The concept

- **Working backwards.** Instead of building everything and reading one spot, start from that spot and ask where it came from. Only the things that matter get worked out.
- **Implicit data.** A list doesn't have to exist to be read. If a formula tells you what is at any position, the formula *is* the list.
- **Triangular numbers** are the totals 1, 1 + 2, 1 + 2 + 3 and so on. The *N*th one is *N*(*N* + 1)/2. They turn up whenever step *N* adds *N* things.

Working backwards from a position is how some compression formats let you jump into the middle of a file, and how programs generate huge game worlds without storing them.

## The solution

Letters are counted from 1 throughout, as in the puzzle.

### Part 1: build the string

Here is the seed `xyz`:

| Step | Copies letters | Adds | String |
| --- | --- | --- | --- |
| 1 | 1 | `x` | `xyzx` |
| 2 | 2 to 3 | `zy` | `xyzxzy` |
| 3 | 3 to 5 | `zxz` | `xyzxzyzxz` |
| 4 | 4 to 7 | `zyzx` | `xyzxzyzxzzyzx` |

A password that starts at letter 8 and is 2 letters long needs letters 8 and 9, so the string can stop at 9 letters. In general it needs *start + length − 1*.

```python
while len(letters) < needed:
    step += 1
    first = step - 1
    copied = letters[first : first + step]
    letters.extend(reversed(copied))
```

**Why it is correct.** Each step only adds to the end, so once a letter is in place it never changes.

### Part 2: trace each letter back

Every letter after the seed is a copy of an earlier one. In the string above, letter 12 is a copy of letter 5, which is a copy of letter 3, which is in the seed. So letter 12 is `z`, and only three positions were looked at.

Two rules make this work for any position *p*, with a seed of *s* letters:

1. **Which step added it?** After *N* steps the string has *s* + *N*(*N* + 1)/2 letters. So it is the smallest *N* where *N*(*N* + 1)/2 is at least *p* − *s*.
2. **Which letter did it copy?** Step *N* copies letters *N* to 2*N* − 1 in reverse. Its first new letter is a copy of 2*N* − 1, the next of 2*N* − 2, and so on. If the string had *before* letters when the step began, the source is 2*N* + *before* − *p*.

For letter 12, step 4 began with 9 letters, so the source is 8 + 9 − 12 = 5.

```python
def source(position: int, seed_length: int) -> int:
    added = position - seed_length
    step = (isqrt(8 * added - 7) + 1) // 2
    before = seed_length + step * (step - 1) // 2
    return 2 * step + before - position
```

![On the left, letter 37 is traced through letters 10, 7, 5 and 3, all of them z. On the right, letter 100 trillion reaches the seed in 8 hops, passing 26,534,455, then 12,088, then 160.](viz.svg)

**Why it is correct.** A copy is the same letter as its source, so following sources never changes the answer. A source always comes earlier (as long as the seed has at least two letters), so the hops must end in the seed.

**Why it is so quick.** Reaching letter *p* takes about √(2*p*) steps, and step *N* copies from no further than letter 2*N* − 1. So each hop goes from *p* to roughly its square root, which halves the number of digits. From 100 trillion, that takes about 8 hops.

### What changed between the parts

The rule for making the string is the same. Part 1 runs it forwards and builds everything. Part 2 runs it backwards and looks only at the positions it needs.

## Complexity

*p* is the position of a letter and *k* is the length of the password.

| | Time | Space |
| --- | --- | --- |
| Part 1, building the string | O(*p* + *k*) | O(*p* + *k*) |
| Part 2, tracing back | O(*k* × log log *p*) | O(*k*) |

A hop halves the number of digits, and the number of digits is about log *p*. Halving that until it is small takes about log log *p* hops, which grows extraordinarily slowly. Even a position with 31 digits needs only 8.

Best of several runs on Python 3.13.18, in a small cloud machine, for 16 letters:

| Method | Around letter 1,000 | Around letter 100 trillion |
| --- | --- | --- |
| Build the string | 0.019 ms | about 100 TB, so not possible |
| Trace each letter back | 0.008 ms | 0.016 ms |
| Trace one hop, then build the string that far | not needed | 295 ms |

Tracing back is quicker even for part 1.

## Alternatives and trade-offs

| Approach | Time | Choose it when |
| --- | --- | --- |
| **Naive:** make a new string at every step | O(*p*^1.5), because each step copies everything so far | The string is short. Building 10 million letters took 1,027 ms, against 85 ms with a list |
| **Keep a list and add to its end** (part 1 here) | O(*p*) | You want the whole string, or many letters from the start of it |
| **One hop, then build the string that far** | O(√*p*) | You want most of the speed with only one use of the formula. For 100 trillion, it means building 26.5 million letters |
| **Trace each letter to the seed** (part 2 here) | O(log log *p*) per letter | You want a few letters from anywhere |

## Pitfalls

- **Being off by one in the length.** *(Came up here, before any code.)* A password starting at letter 8 with 2 letters ends at letter 9, not 10. One letter too many does no harm when building, but one too few cuts the password short.
- **Mixing up counting from 1 and from 0.** With the seed `xyz`, the password at letter 8 is `xz`. Reading from index 8 gives `zz`, because index 8 is the 9th letter.
- **Forgetting to reverse.** Without it, the first three steps give `xyzxyzzxy` instead of `xyzxzyzxz`.
- **Copying the first *N* letters** instead of *N* letters starting at letter *N*. That gives `xyzxyxzyx`.
- **Using an ordinary square root.** It is rounded, so for very large positions it can pick the wrong step. In tests here it first went wrong at about 7 quadrillion, so 100 trillion happens to be safe. `math.isqrt` is exact at any size.
- **A one-letter seed.** Step 2 would need a letter that isn't there yet, and tracing back would go round in circles. The code raises an error.

## Experiment log

**Model:** Claude Opus 5.6. No other solutions were looked up.

**How part 1 went**
- The owner built the small string correctly by hand.
- Asked when to stop, the owner used triangular numbers to estimate the number of steps. The length was one letter too long, which the small example showed.

**How part 2 went**
- The model pointed out that every letter is a copy of an earlier one, and asked where letter 12 came from. The owner traced it back to the seed.
- Asked for general rules, the owner worked out both: which step added a letter, and which letter it copied. They needed no corrections, and the code follows them directly.
- The model combined the second rule into one line, and suggested the exact square root.

**What the model got right first time:** the code for both parts matched the puzzle's examples on its first run.

**What the model got wrong**
- It called the one-hop alternative "far slower". It takes 0.3 seconds.
- It warned about ordinary square roots without checking whether they matter at this size. They don't.

**How the answers were checked:** the site accepted both parts. Tracing back matches the built string on about 900,000 letters from random seeds. For part 2, hopping once and then building 26.5 million letters gives the same password.
