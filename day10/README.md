# Day 10: Icy Expanse

[Puzzle](https://adventofcode.com/2026/day/10) · [Solution](solution.py) · [Tests](test_solution.py) · [Visualisation](https://cianc.github.io/AoC2026/day10/viz.html)

**Spoilers below.**

## The problem

Each region is a maze with several robots (`@`) and as many shelters (`S`). An instruction moves a robot one step. Find the fewest instructions that put every robot on a shelter of its own.

- **Part 1:** each instruction goes to one robot.
- **Part 2:** each instruction goes to *every* robot. Those that can move do, and the rest stay put. All of them have to be on shelters at the same moment.

In part 1, the robots have nothing to do with each other. In part 2 they are tied together by the instructions, and the number of possible arrangements explodes.

## The concept

- **State-space search.** A search doesn't have to be over places on a map. Each node can be a complete snapshot of a situation, and each link an action that changes it.
- **A heuristic** is a quick estimate of how far a node is from the goal.
- **A\* search** explores the node with the smallest *cost so far + estimate* first. If the estimate is never too high, the first answer it finds is the best one.
- **A priority queue** is a list that always gives you its smallest item next, without sorting everything.

A\* is used for route planning in maps and games, for robot motion, and for solving puzzles like sliding tiles.

## The solution

### Part 1: one search per robot

```
#########
#@..#@..#
#.#.###.#
#..S#S..#
#########
```

The wall down the middle seals the robots off from each other. The real regions are all like this: each robot is alone with one shelter. So find each robot's shortest path with breadth-first search and add them up. Here that is 4 + 6 = 10.

**Why it is correct.** Each robot needs at least its own shortest path, and none can get in another's way. The code checks that every robot really is alone with one shelter.

### Part 2: search over snapshots

On its own, the left robot needs right, right, down, down (`RRDD`) and the right one needs `RRDDLL`. Broadcasting `RRDDLL` brings the right robot home, but the last two moves drag the left one off its shelter again.

**What a node is.** From a node alone, you must be able to tell what each instruction leads to. So it has to hold the position of every robot, such as `((1, 1), (1, 5))`. Each node has four links, one per direction. A robot facing a crystal stays where it is:

```python
moved = tuple(
    (r + dr, c + dc) if (r + dr, c + dc) in region else (r, c)
    for r, c in robots
)
```

**The size of the problem.** The number of possible nodes is the number of tiles for each robot, multiplied together. For the small region that is 8 × 7 = 56. One real region has 12 robots with 17 tiles each, and 17¹² is about 580 trillion. Plain breadth-first search was still nearly doubling in size every round when it was stopped after 6 million nodes.

**Steering the search.** One broadcast brings each robot at most one step closer to home. So however well things go, you still need at least as many broadcasts as the *furthest* robot has steps left:

```python
def still_needed(robots):
    return max(home[robot] for home, robot in zip(steps_home, robots))
```

Take a node reached in 2 broadcasts with its furthest robot 5 steps away. It can't finish in fewer than 7. Another, reached in 5 with its furthest robot 3 steps away, can't finish in fewer than 8. So look at the first one first.

**Why it is correct.** Nodes are explored in order of the smallest total they could possibly reach. When a finished node comes up, every other node waiting would need at least as many broadcasts, so nothing can beat it.

Going closer to home isn't always possible for everyone at once. The shortest answer for the small region is `DRURDRDLLD`, and its third broadcast takes robot 1 further away:

![A chart of each robot's steps from home after each broadcast of DRURDRDLLD. Robot 1 goes from 3 back up to 4 on the third broadcast. Both robots reach 0 on the tenth.](viz.svg)

### What changed between the parts

Part 1's nodes are places, and part 2's are arrangements of every robot. Part 1's distances come back in part 2, not as the answer but as the estimate that steers the search.

## Complexity

*n* is the number of open tiles in a region, *k* is the number of robots, and *t* is the number of tiles each robot can reach.

| | Time | Space |
| --- | --- | --- |
| Part 1 | O(*n*) | O(*n*) |
| Part 2, at worst | O(*t*ᵏ × *k* × log(*t*ᵏ)) | O(*t*ᵏ × *k*) |

- **Part 1:** the robots are sealed apart, so the searches together visit each tile a fixed number of times.
- **Part 2:** in the worst case, every arrangement gets explored. Each has four links, each link moves *k* robots, and the priority queue adds the log factor. The estimate doesn't change that worst case. It just means the search rarely gets near it.

Measured on Python 3.13.18, in a small cloud machine, on the real regions:

| Region | Robots | Breadth-first: nodes | Time | A\*: nodes | Time |
| --- | --- | --- | --- | --- | --- |
| 1 | 4 | 324,389 | 0.5 s | 4,815 | 0.03 s |
| 2 | 12 | gave up after 6 million | | 20,421 | 0.3 s |
| 3 | 5 | 4,782,454 | 10 s | 13,490 | 0.1 s |
| 4 | 3 | 899,323 | 1.5 s | 20,303 | 0.1 s |
| 5 | 2 | 785,718 | 1.2 s | 147,292 | 0.7 s |

Part 1 takes 3 ms for all five regions.

The gain is smallest for region 5. At the start, the estimate there falls short by many more steps than in any other region, so far more nodes still look promising.

## Alternatives and trade-offs

**Part 1**

| Approach | Time | Choose it when |
| --- | --- | --- |
| **Breadth-first search** (used here) | O(*n*) | Always a safe choice for shortest paths where every step costs the same |
| **Naive: depth-first search,** taking the first route found | O(*n*) | The maze has no loops, so there is only one route. True of the real input, but not of the small region above |
| **Fill in dead ends** until only the route is left | O(*n*), with a to-do list | The maze has no loops and you like doing it by eye |

**Part 2**

| Approach | Nodes explored in region 2 | Choose it when |
| --- | --- | --- |
| **Naive: breadth-first over snapshots** | over 6 million, unfinished | There are few robots with little room |
| **A\* with the furthest robot** (used here) | 20,421 | You want a big gain for very little code |
| **A\* with the hardest pair:** work out the exact answer for every pair of robots, and use the largest | about 250 | The simple estimate is too weak. Takes more code and some preparation |
| **Search from both ends** and meet in the middle | not tried | There is no good estimate, and moves are easy to reverse. Here a blocked robot makes reversing awkward |

## Pitfalls

- **Leaving positions out of the node.** *(Came up here, before any code.)* Storing only whether each robot is on `.` or `S` makes different arrangements look the same, so the search thinks it has been there already and stops.
- **Banning moves that increase the total distance.** *(Came up here, before any code.)* On the small region, that rule never finds an answer.
- **Using the total distance as the estimate.** One broadcast can move several robots, so the total can be too high. On this region it finds a sequence of 10, when 6 is possible:

  ```
  #############
  #.#@..#.#..@#
  #.###.#.###.#
  #.....#.....#
  #####.#####.#
  #....S#....S#
  #############
  ```

- **Letting robots stay on their shelters.** They still follow instructions once they arrive. Assuming they stay put gives 6 for the small region instead of 10.
- **Forgetting that some regions have no answer.** If two corridors are identical but their shelters are at opposite ends, no sequence works. The code raises an error once it has explored everything.

## Experiment log

**Model:** Claude Opus 5.6. No other solutions were looked up.

**How part 1 went**
- The owner recognised it straight away as a shortest-path search that breadth-first search would solve.
- The model pointed out that each robot is sealed in with its own shelter, so the paths can simply be added up.

**How part 2 went**
- The owner saw what broadcasting does to a robot that is already home, and that a blocked move is a link back to the same place.
- What a node should hold took some working out. The owner first stored the kind of tile each robot was on. Tracing `DDRR` showed that three different arrangements looked the same.
- The owner worked out that the number of nodes multiplies up, and that the furthest robot sets the minimum number of broadcasts.
- The owner's idea of never increasing the total distance was tested, and found no answer at all. It led to using distance to decide the order instead.
- Given two nodes to compare, the owner picked the right one for the right reason, which is the rule behind A\*. The model supplied the name.

**What the model got right first time:** the code for both parts matched the puzzle's examples on its first run.

**What the model got wrong:** it miscounted the open tiles in one of its own test regions, so a test failed until the number was corrected.

**How the answers were checked:** the site accepted both parts. For part 1, filling in dead ends gives the same results. For part 2, breadth-first search agrees on the four regions it can finish and on hundreds of small random ones. The pair estimate agrees on the fifth.
