# 64-Maze Blitz: Fastest Python Solver Wins

[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/hadhi2004xx/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/hadhi2004xx/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact shortest-path maze solver in pure Python 3.13 (standard library only),
built for the [make.fun competition](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142).

## How it works

`main.py` reads one case from `/input/<id>.in` and writes one answer per maze
to `/output/<id>.out` (it also answers on stdin/stdout when no `/input` case
file exists, which is how the listing's sample check runs it). For each maze:

- Parse rows into LSB-first bitmasks (`bit c` is column `c`) and one
  whole-grid integer (`bit r*C+c` is cell `(r, c)`).
- Fast paths first: a straight line, or an L-shaped Manhattan route with no
  wall in the way, is the shortest possible route, so it is the answer.
- Otherwise a bidirectional breadth-first search over the whole-grid
  integers: one layer expands the entire grid in a few bigint operations
  (shifts for the four directions, masked so no bit spills across a row
  edge). Both sides expand strictly one layer at a time, alternating; the
  first time the two frontiers share a cell, the sum of their depths is
  exactly the shortest distance. A side whose frontier empties means the
  exit is unreachable, so the answer is -1.
- Exact integers throughout, deterministic output, no imports beyond `os`
  and `sys`.

## Run it locally

```sh
python3.13 main.py < sample.txt
```

or, grader-style, with a case file mounted:

```sh
MAKEFUN_INPUT_DIR=/path/to/input MAKEFUN_OUTPUT_DIR=/path/to/output python3.13 main.py
```

## Verification

- Kit examples: ex1-brief, ex2-edges, p1-practice all pass; practice runs
  in ~32 ms wall on this machine (cap 750 ms).
- 520 random/structured mazes agree with a plain per-cell deque BFS
  reference; 13 hand edge cases (2x2, 2x120, 120x2, diagonal-only exit,
  boxed-in start, wrap/row-join traps) all pass.
- Hidden-like stress suite (open, dense-wall, rooms, serpentine, braided,
  up to 244,800 cells per file) all pass, every file far inside the cap,
  outputs byte-identical across two runs.
