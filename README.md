# shortest-path-blitz-lcr

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/lcr126/shortest-path-blitz-lcr/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/lcr126/shortest-path-blitz-lcr/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Fast single-source shortest path solver for make.fun's "Shortest Path Blitz: Fastest Solver Wins" bounty. A Python 3.13 program (standard library only) that answers exact shortest-path queries on large sparse directed graphs with non-negative integer edge weights.

## Run it

```sh
python3 main.py < case.in > answers.out
```

In grading, the case is read from `/input/<id>.in` and the answers are written to `/output/<id>.out` (outside a container the grader passes those directories as `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR`); with no input directory the program reads standard input and writes standard output instead.

Input: first line `N M Q`, then `M` lines `u v w` (a directed edge from `u` to `v` of weight `w`), then `Q` lines `s t` (a query). Output: one line per query, the exact minimum total weight from `s` to `t`, or `-1` when `t` is unreachable. Answers are exact integers (paths can pass 2^53).

## Method

Queries are grouped by source and duplicate `(s, t)` pairs are answered once. For each distinct source, one Dijkstra run (binary heap, exact integers) settles nodes until every target asked from that source is settled, then stops — it never searches past the last target. A fresh distance list per source keeps the stale-pop check to a single integer compare, and target hits are found with a per-source dictionary lookup. Zero-weight edges and zero-weight cycles are handled exactly (Dijkstra only needs non-negative weights); `s == t` answers `0`. The no-edge case is answered without any search.

## Tests

```sh
python3 tests/test_solver.py
```

200 random small graphs checked against an independent Bellman-Ford reference, 18 hand-made edge cases (parallel edges, zero cycles, greedy traps, answers past 2^53, unreachable targets), all four public examples against the kit's reference outputs, the `/input` → `/output` grading channel, and performance benches on hidden-test-shaped graphs (random sparse 15k nodes, 20k chain, 21k fan-out, 150 small components, 50k repeated pairs, 0/1/2-weight ties).

---

<sub>Entered on [make.fun](https://make.fun/?ref=4ynzjbh4&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
