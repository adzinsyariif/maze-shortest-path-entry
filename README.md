# Fastest Python 3.13 Maze Shortest-Path Solver

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/adzinsyariif/maze-shortest-path-entry/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/adzinsyariif/maze-shortest-path-entry/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

`main.py` reads the mazes from the single file in `/input`, and writes one
answer per maze to the matching file in `/output`: the number of moves in a
shortest path from `S` to `E` (four-directional, never through `#`), or `-1`
when `E` cannot be reached.

## How it stays fast

No single search wins on every maze shape, so the program first measures
the maze's junction share — open cells with at least three open neighbours —
counted bit-parallel over a big-integer bitmask of the grid:

- **Open grids** (junctions everywhere): a bitset breadth-first search.
  The whole frontier advances one level per step of big-integer shifts,
  with the row-end newline acting as the extra wall column that stops a
  horizontal step from wrapping.
- **Corridors and perfect mazes** (almost no junctions, paths far longer
  than the grid is wide): a plain cell-by-cell breadth-first search over a
  padded byte grid, where the frontier stays a handful of cells wide.
- **In between**: the same cell search run from both ends at once,
  expanding whichever frontier is smaller, so the two searches meet in
  the middle.
