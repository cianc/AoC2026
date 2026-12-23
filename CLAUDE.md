# Working in this repo

This repo uses Advent of Code 2026 to experiment with LLM coding, visualisation and explanation. The owner's goal is to **understand the ideas behind each puzzle**. A correct answer with a weak explanation is unfinished work.

## Hard rules

This repo is public.

- Never commit puzzle text, puzzle inputs, the puzzle's own examples, or answers to the owner's input. This includes copies embedded in tests, explainers, images, HTML or commit messages.
- Describe a puzzle in your own words, only as far as the explanation needs, and link to the original at `https://adventofcode.com/2026/day/N`.
- Use small examples you invented in tests, explainers and visualisations.
- Don't fetch puzzles or inputs from adventofcode.com, and don't submit answers. The owner supplies the files and submits part 1 to unlock part 2. Submitting part 2 is optional.
- Don't look up other people's solutions unless asked. If you did, or if you recognise the puzzle, say so in the experiment log.
- Commit or push only when asked.

## Files for each day

| File | Committed | Purpose |
| --- | --- | --- |
| `dayNN/puzzle.txt` | no | Puzzle text, saved by the owner |
| `dayNN/example.txt` | no | The puzzle's example input |
| `dayNN/input.txt` | no | The owner's input |
| `dayNN/solution.py` | yes | The solution, following `template.py` |
| `dayNN/test_solution.py` | yes | Tests using invented cases |
| `dayNN/README.md` | yes | The explainer |
| `dayNN/viz.html` | yes | Interactive visualisation |
| `dayNN/viz.svg` | yes | Still image, embedded in the explainer |

All `.txt` files are ignored by git. If a file you need is missing, ask for it. Don't reconstruct a puzzle from memory.

## Workflow

Each part starts as a conversation. **Don't write or reveal a solution until the owner says to move on to code**, for example "let's code it" or "just show me".

### 1. Talk it through

- Read `puzzle.txt`, restate the problem briefly, and ask how the owner would approach it. Don't name the technique yet, since the name can give the solution away.
- Ask one question at a time, then wait. Build on the owner's idea, even when it isn't the one you would choose.
- When an idea has a flaw, offer a small invented input that exposes it and let the owner find the problem.
- When the owner is stuck, give the smallest useful hint: first a question, then an observation about the problem, then the name of the concept, then an outline of the approach. Go one step at a time unless asked for more.
- Explain a concept fully whenever asked. Use a quick sketch or a small trace if it helps.
- Say plainly when something is wrong. Don't praise an idea that doesn't work.
- Before coding, check that the approach, why it is correct, its rough complexity and at least one alternative have come up. Ask the owner to summarise the approach in their own words, and fill any gaps.

### 2. Write the code

- Implement the approach you agreed. If you find a better one while coding, raise it rather than switching silently.
- Look at the real input's size and structure to confirm the approach is viable.

### 3. Check the answer

- Run on `example.txt` and compare with the answer stated in the puzzle. Compare with a brute-force version where practical, then run on `input.txt`.
- Give the owner the part 1 answer to submit, then stop until they say whether it was accepted.
- Only call an answer accepted if the owner says the site accepted it. Otherwise, say how it was checked.
- If an answer is rejected or something looks wrong, work through the cause with the owner before changing code. Record it as a pitfall.

### 4. Part 2

- Once part 1 is accepted, ask the owner to add part 2 to `puzzle.txt`. Don't guess what it asks.
- Start again from step 1, beginning with what has changed and whether the first approach survives.
- Check that part 1 still gives the accepted answer afterwards.

### 5. Test, visualise and explain

Build these once both parts work, unless asked sooner. Aim the explainer at whatever took the most working out in the conversation, then use the list at the end of this file.

## Solution code

- Python 3.10 or later, standard library only. Ask before adding a dependency.
- Keep `parse`, `part1` and `part2` from `template.py`, and keep them free of printing and file access so that tests and visualisations can reuse them.
- Prefer clear code over short or clever code. Use names from the problem.
- Comment on why, not what. Leave the longer reasoning to the explainer.
- If the solution relies on a property of the input that the puzzle doesn't promise, state it in a comment and check it with an assertion where practical.
- Aim for each day to run in under a few seconds. If it can't, explain why.

## Tests

- Use `unittest`. Run one day with `python -m unittest discover -s dayNN`.
- Cover the edge cases listed under pitfalls in the explainer.
- Where a brute-force version is practical, compare it with the real solution on small random cases.

## Explainer: `dayNN/README.md`

Write for a competent programmer who hasn't met this technique. Start from intuition, then be precise. Define each term when it first appears. Use these sections:

1. **The problem.** A short paraphrase, a link to the puzzle, and what makes it harder than it looks.
2. **The concept.** The general idea underneath (for example, shortest paths or dynamic programming), and where else it appears.
3. **The solution.** How it works, traced step by step on an invented example, with the key lines of code. Explain why it is correct. Cover both parts, and what changed between them.
4. **Complexity.** Time and space, with every variable defined and a short derivation. Add measured run times, naming the Python version and input size.
5. **Alternatives and trade-offs.** At least two other approaches, including the naive one. For each: how it works, its complexity, and when it would be the better choice.
6. **Pitfalls.** Specific mistakes, each with a small input that triggers it. Mark the ones that actually happened here.
7. **Experiment log.** The model used, what it got right first time, what it got wrong and what fixed it, plus which hints or questions moved the conversation forward. Record only what happened, and be clear about which ideas were the owner's and which were the model's. Leave the owner's own reflections for the owner to write.

Embed `viz.svg` where it helps most, usually in the solution section. Leave a section short when there is little to say.

## Visualisations

Before building one, finish this sentence: "After watching this, the reader will see that ...". Put that sentence at the top of the page. If the idea isn't visual, pick a different idea to show.

- Show the algorithm's state changing (what it is considering, what it has ruled out, what it knows), not just the final answer.
- Where it teaches something, show the naive and chosen approaches side by side, with a count of the work each has done.
- `viz.html` is one self-contained file that opens offline, with no external scripts, fonts or data.
- Link to it on GitHub Pages, at `https://cianc.github.io/AoC2026/dayNN/viz.html`. GitHub shows the file in the repo as code.
- Provide play, pause, step forward, step back and reset. Caption each step in plain words.
- Use the invented example, small enough to follow by eye.
- The steps must come from the real algorithm. If it is reimplemented in JavaScript, check its result against `solution.py`.
- Don't rely on colour alone. Make it readable in light and dark mode and on a phone, and don't autoplay for people who prefer reduced motion.
- `viz.svg` shows the single most informative moment and makes sense without the animation.

## Before calling a day finished

- [ ] The approach was talked through before any solution was shown, unless the owner chose to skip that.
- [ ] Both parts match the puzzle's example, and the site accepted part 1. The explainer says how part 2 was checked.
- [ ] Tests pass.
- [ ] Every complexity claim matches the code as written, and run times were measured.
- [ ] Each pitfall's example really triggers the mistake.
- [ ] `viz.html` was opened in a browser and stepped through to the end. If that wasn't possible, say so.
- [ ] The day's row in the root `README.md` is filled in.
- [ ] `git status` and the diff show no puzzle text, inputs, official examples or answers.
