# Day 4: Perilous Pier

[Puzzle](https://adventofcode.com/2026/day/4) · [Solution](solution.py) · [Tests](test_solution.py) · [Visualisation](https://cianc.github.io/AoC2026/day04/viz.html)

**Spoilers below.**

## The problem

A barcode is a string of colours, and some of them can't be read and are shown as `?`. A printer takes a list of colours and repeats it until the barcode is long enough, cutting off any extra. A `?` can be printed as anything, but every readable colour has to match.

- **Part 1:** find the shortest list for each of many short barcodes, and add up the lengths.
- **Part 2:** the lines are really one very long barcode. Join them and find its shortest list.

The hard part is the `?`s. It is tempting to fill each one with some nearby colour, but which colour it needs depends on the length you are trying.

## The concept

- **Period of a string.** A string has period *n* if it repeats every *n* characters. The last repeat can be incomplete. This puzzle asks for the shortest period.
- **Wildcards.** A `?` matches anything. That sounds like a small change, but it breaks the usual fast methods, as explained under alternatives.
- **Remainders again.** With a list of *n* items, position *p* is printed by item `p % n`. This is the same wrap-around idea as day 2.

Finding periods is used in text compression, in music and signal analysis, and in searching DNA for repeated sections.

## The solution

### Check one length

Wrap the barcode into rows of *n*. Each column then holds everything that one item of the list has to print. The length works if no column holds two different colours.

![The barcode ?r??rbo wrapped into rows of 1, 2 and 3. In rows of 1 and 2, some column holds two different colours. In rows of 3, every column holds one colour, giving the list orb.](viz.svg)

In code, the list starts as a copy of the first *n* characters. Then each later position is compared with the item that prints it:

```python
items = list(barcode[:length])
for position in range(length, len(barcode)):
    colour = barcode[position]
    item = position % length
    if colour == "?":
        continue                  # can be any colour
    if items[item] == "?":
        items[item] = colour      # the first readable colour in this column
    elif items[item] != colour:
        return None               # one item can't print two colours
```

Here is `?r??rbo` with a list of 3, which starts as `?r?`:

| Position | Colour | Item | What happens | List |
| --- | --- | --- | --- | --- |
| 3 | ? | 0 | could be anything | `?r?` |
| 4 | r | 1 | matches | `?r?` |
| 5 | b | 2 | fills the gap | `?rb` |
| 6 | o | 0 | fills the gap | `orb` |

### Try lengths in order

Start with 1, then 2, then 3, and stop at the first that works. The full length always works, so there is always an answer.

**Why it is correct.** Every position is printed by exactly one item, so the items never affect each other. If an item's column holds two colours, no list of that length can work. If no column does, the colours found in the columns are a list that works. Trying lengths from the shortest up means the first success is the shortest.

### What changed between the parts

The method is the same, but the barcode is thousands of times longer, so speed starts to matter.

The first version began checking at position 0. Those first *n* steps compare the list with the characters it was just copied from, so they can never fail. Starting at position *n* skips them. On a long, mixed-up barcode, a wrong length fails soon after the list starts repeating, so those wasted steps were most of the work.

## Complexity

*L* is the length of the barcode and *n* is the length being tried.

| | Time | Space |
| --- | --- | --- |
| Checking one length | O(*L*) at worst | O(*n*) |
| Finding the shortest | O(*L*²) at worst | O(*L*) |

- **Worst case.** Take a barcode of all `r` with a single `g` at the end. Every wrong length gets nearly to the end before failing. Skipping the copied part leaves (*L* − 1) + (*L* − 2) + … + 1 steps, which is about *L*² / 2. That is half as many as before, but it still grows with the square of *L*.
- **In practice** a mismatch turns up quickly. On the real barcode, a wrong length failed after about 20 steps on average.

Best of several runs on Python 3.13.18, in a small cloud machine:

| Method | Part 1: 4,001 barcodes of 2 to 8 | Part 2: one barcode of 20,000 | Worst case, *L* = 4,000 |
| --- | --- | --- | --- |
| Used here | 2.5 ms | 6.1 ms | 508 ms |
| Without the skip | 3.3 ms | 85 ms | 996 ms |
| Colours of each column in a set | 4.9 ms | 2.4 ms | 485 ms |

The set version is quicker on the long barcode because Python's slicing and sets run in fast built-in code. In the worst case, doubling *L* from 2,000 to 4,000 took about four times as long with every method, as expected.

## Alternatives and trade-offs

| Approach | Time | Choose it when |
| --- | --- | --- |
| **Naive:** try every possible list of colours | O(6ⁿ × *L*) for lists of length *n* | Only for testing on tiny barcodes. There are about 1.7 million lists of length 8 alone |
| **Collect each column's colours in a set,** and reject any with two or more | O(*L*²) at worst | You only need the length, and like short code |
| **Fill in the list as you go** (used here) | O(*L*²) at worst | You want the list itself, and to stop at the first clash |
| **Prefix function,** from the KMP string search | O(*L*) | Every character is readable. It doesn't work with `?` |

**Why the fast method fails here.** It relies on matches carrying over: if A matches B and B matches C, then A matches C. With a `?` that isn't true. `r` matches `?`, and `?` matches `g`, but `r` doesn't match `g`.

## Pitfalls

- **Filling a gap with the first readable colour after the list.** *(Came up here, before any code.)* For `?r??rbo` at length 3, that puts `r` in item 0, which has to be `o`. Length 3 is wrongly rejected, and the answer comes out as 6.
- **Filling gaps with the next colour not used yet.** *(Came up here, before any code.)* This gets `?g?b?g` right, but on `?r??rbo` it gives `rrb` at length 3 and again ends up with 6. What matters is which positions the item prints, not the order the colours appear in.
- **Stopping at half the barcode.** *(Came up here, before any code.)* `rgbor` needs `rgbo`, which is 4 out of 5. The printer cuts off the extra, so long lists can still be the shortest.
- **Only trying lengths that divide the barcode evenly.** `rgr` needs 2, not 3, for the same reason.
- **Letting a `?` in the list match everything without filling it in.** `?rg` then passes at length 1, although one item can't print both `r` and `g`. The answer is 2.
- **Only comparing each row with the next.** `r?g` passes at length 1, because `r` matches `?` and `?` matches `g`. The answer is 3.

## Experiment log

**Model:** Claude Opus 5.6. No other solutions were looked up.

**How part 1 went**
- The owner's first description already had the overall plan: try each length from 1 up, and stop at the first that matches.
- Filling in the `?`s took the most working out. The owner's rule went from "the first readable colour" to "the first one not already used". Each worked on `?g?b?g`, but `?r??rbo` broke them.
- What settled it was a row under the barcode showing which list item prints each position. From that, the owner stated the final rule in full.

**How part 2 went**
- Asked whether the first method was fast enough, the owner came up with the worst case: all `r` with one `g` at the end.
- Asked what the first *n* steps achieve, the owner saw they were pointless and could be skipped.
- The owner also suggested stopping at the middle. `rgbor` ruled that out, and the owner explained why: the printer trims the last repeat.

**What the model got right first time:** the code for both parts matched the puzzle's examples on its first run.

**What the model got wrong**
- It misread the owner's first rule for filling gaps, and tested a version of it that they hadn't meant.
- It said a bit under half of the characters were readable, when it is about a third, and corrected that later.
- It guessed that a wrong length would fail after about 11 steps. The real figure was about 20, because gaps in the list can't clash until they have been filled.

**How the answers were checked:** the site accepted both parts. The set method gives the same results on the real input, and trying every possible list agrees on thousands of short random barcodes.
