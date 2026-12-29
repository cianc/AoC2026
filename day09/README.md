# Day 9: Peaceful Parlor

[Puzzle](https://adventofcode.com/2026/day/9) · [Solution](solution.py) · [Tests](test_solution.py) · [Visualisation](https://cianc.github.io/AoC2026/day09/viz.html)

**Spoilers below.**

## The problem

A circuit board is a grid of tiles. Each tile is either an obstruction (`#`) or a piece of wire that connects to exactly two of its four neighbours. There are six shapes: `|`, `-`, `F`, `7`, `L` and `J`. Many are damaged and shown as `.`.

- **Part 1:** work out as many damaged tiles as you can be certain of.
- **Part 2:** all the wire forms one single closed loop. Use that to work out the rest.

The answer to each is a total print time, which depends on every known tile's shape and position.

Part 1 is about knowing when you are certain and when you aren't. Part 2 is harder because its rule is about the whole board, and no single tile can see whether it is being broken.

## The concept

- **Constraint propagation.** Each tile limits what its neighbours can be. When one is settled, that can settle others, so certainty spreads across the board. Sudoku is usually solved this way.
- **A local rule** can be checked by looking at a tile's neighbours. **A global rule**, like "one single loop", can't.
- **Union-find** keeps track of which things belong to the same group while groups are being joined. It answers "are these two connected?" without following the connections.

Propagation is used in timetabling and in checking types in programming languages. Union-find is used for finding connected areas in images and for building the cheapest network that joins every point.

## The solution

### Part 1: let the neighbours decide

Take the damaged tile in the centre here:

```
. . 7
# . |
. J .
```

| Side | Neighbour | What it says |
| --- | --- | --- |
| Up | `.` | nothing, it is damaged too |
| Right | `\|` | can't connect, because `\|` only goes up and down |
| Down | `J` | must connect, because `J` goes up |
| Left | `#` | can't connect |

The bottom must connect, which leaves `|`, `F` and `7`. Right rules out `F` and left rules out `7`, so it is `|`.

Filling in a tile can settle its neighbours, so they go back on a to-do list:

```python
while todo:
    position = todo.pop()
    ...
    shapes = fitting(board, position, wires)
    if len(shapes) == 1:
        board[position] = shapes[0]
        # put its damaged neighbours back on the list
```

When the list is empty, nothing left can change. Some tiles may still be unknown, and that can be the right answer. Two rows of four damaged tiles can be finished in two ways, so the middle four can't be deduced:

```
F--7      F7F7
L--J      LJLJ
```

**Why it is correct.** A shape is only filled in when all the others are impossible.

**Is it enough to look at settled neighbours?** A damaged neighbour might be narrowed down to two or three shapes, and you might expect that to help. It never does. A tile stays undecided only if its neighbours have told it at most one "must" and one "can't". Either way, its other sides could still go both ways, so it has nothing new to pass on.

### Part 2: don't close the loop early

If the wire has to be one loop, the two-by-four block has only one answer, because the other makes two loops. The trick is to notice that *before* a loop closes.

A loop closes when two ends of the **same** piece of wire are joined. So give every piece an id, and check it whenever two damaged tiles are next to each other:

| Damaged neighbour is | Then this side |
| --- | --- |
| on a different wire | could go either way |
| on the same wire | can't connect, unless that wire already has every tile |

A damaged tile counts as part of a wire as soon as a known shape connects to it, even though its own shape isn't known yet.

![Three copies of a small board. The damaged one has 19 tiles to work out. Using neighbours only, it gets stuck with 12 left and the wire in several pieces. With the one-loop rule, every tile is settled and the wire is a single loop.](viz.svg)

When two wires are joined, the smaller one takes the larger one's id:

```python
if len(self.tiles[larger]) < len(self.tiles[smaller]):
    larger, smaller = smaller, larger
moved = self.tiles.pop(smaller)
for tile in moved:
    self.wire[tile] = larger
```

**What to recheck.** A join can change things far away. If the two far ends of the new wire are next to each other, the side between them has just gone from "could go either way" to "can't connect". Two tiles can only have *become* part of the same wire if one of them changed id. So the tiles that moved go back on the to-do list, along with their neighbours.

**Why it is correct.** The only extra rule removes shapes that would close a loop with tiles left out, and the puzzle says that can't happen. At the end, the code follows the wire all the way round and checks that it visits every tile.

**It doesn't always finish.** These rules can still leave tiles unsettled on some boards, and then you would have to guess. The real board needed no guesses. The code raises an error if any tile is left.

### What changed between the parts

The to-do list and the neighbour rules carry over unchanged. Part 2 adds one more reason to rule out a side, and a wider set of tiles to recheck after each change.

## Complexity

*n* is the number of tiles.

| | Time | Space |
| --- | --- | --- |
| Part 1 | O(*n*) | O(*n*) |
| Part 2 | O(*n* log *n*) | O(*n*) |

- **Part 1:** a tile is checked once at the start, and again only when one of its four neighbours is filled in. That is at most five times.
- **Part 2:** when a tile changes id, it moves into a wire at least twice the size of its old one. So it can move at most log₂ *n* times, and each move means rechecking at most five tiles. On the real board, no tile moved more than 7 times.

Best of several runs on Python 3.13.18, in a small cloud machine, on the real 140 × 140 board:

| Method | Time |
| --- | --- |
| Part 1, to-do list | 43 ms |
| Part 1, going over the whole board until nothing changes | 96 ms |
| Part 2, wire ids | 139 ms |
| Part 2, following the wire to answer each question | 2,191 ms |

## Alternatives and trade-offs

**Part 1**

| Approach | Time | Choose it when |
| --- | --- | --- |
| **Naive:** go over the whole board until a pass changes nothing | O(*n* × passes) | You want the simplest code. The real board took 23 passes |
| **To-do list** (used here) | O(*n*) | You want to do only the work that could matter |

**Part 2**

| Approach | Time | Choose it when |
| --- | --- | --- |
| **Naive:** guess a shape, follow what it leads to, and undo it if a rule breaks | Exponential at worst | The rules alone can't finish the board. It handles any board, and works best combined with the rules |
| **Follow the wire** whenever you need to know whether two ends meet | O(*n*²) at worst | The board is small |
| **Wire ids, smaller joins larger** (used here) | O(*n* log *n*) | You also need to know which tiles changed |
| **Union-find as a tree,** where each tile points towards its group's leader | Very nearly O(*n*) | You only need to ask whether two tiles are connected. It doesn't give you the list of tiles that changed |
| **Store only the other end of each wire** | O(*n*) | You are comfortable tracking just the two ends. It is the quickest, but easier to get wrong |

## Pitfalls

- **Treating every connected tile as a loop.** *(Came up here, before any code.)* Joining onto a wire that already has other tiles is fine. Only joining a wire to *itself* makes a loop.
- **Never allowing a loop at all.** The very last join has to close it. Without that exception, `F..7` over `L..J` ends with no shape fitting.
- **Forgetting that the edge of the board counts.** It rules out a connection exactly as `#` does. Otherwise the corners never get settled.
- **Stopping after one pass.** On two rows of three damaged tiles, the first look settles only the corners. The two in the middle need a second.
- **Rechecking only the four neighbours after a join.** The far ends of the wire may have changed too. Out of 360 random boards that these rules can finish, 13 were left unfinished that way.
- **Guessing in part 1.** If two shapes fit, leave the tile out of the total.

## Experiment log

**Model:** Claude Opus 5.6. No other solutions were looked up.

**How part 1 went**
- The owner worked out the centre tile correctly, and saw that some neighbours force a connection, some forbid one, and damaged ones say nothing.
- On the two-block board, the owner settled everything that could be settled and left the rest.
- The model turned that into the repeated method and suggested the to-do list.

**How part 2 went**
- The owner saw that joining a wire to itself makes a loop, and that this is only allowed at the very end.
- Asked how to check quickly whether two tiles are on the same wire, the owner came up with wire ids, including letting the larger wire keep its id. That is union-find, and the size rule is what keeps it fast.
- The owner saw that the two far ends can no longer connect after a join. The model added which tiles to recheck.

**What the model got right first time:** the code for both parts matched the puzzle's examples on its first run.

**What the model got wrong**
- Its first example of tiles having to wait for others was one where none of them did.
- Its question about which tiles to recheck after a join was unclear. The owner wasn't sure what was being asked, but answered it correctly anyway.

**How the answers were checked:** the site accepted both parts. For part 1, going over the whole board repeatedly gives the same result. For part 2, a second program that works with the links between tiles gives the same total, and following the wire visits every tile once.
