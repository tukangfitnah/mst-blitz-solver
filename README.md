# Minimum Spanning Tree Blitz — Fastest Python Solver

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![make.fun rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/tukangfitnah/mst-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![make.fun reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/tukangfitnah/mst-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Exact MST solver in pure Python 3.13 (standard library only) for the
[make.fun bounty](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
"Minimum Spanning Tree Blitz: Fastest Solver Wins".

## Contract

The harness mounts one graph at `/input/<id>.in` and expects the answer
in `/output/<id>.out`. The program reads that file and writes one line:
the exact total weight of a minimum spanning tree, or `-1` when the
graph is not connected. A single vertex is connected; its answer is `0`.

Input format: first line `n m` (vertices, edges); then `m` lines
`u v w` with 0-based endpoints and integer weights `0 <= w < 2**62`.
The answer may exceed 2**63; Python integers are exact, so it is
written in full. Loops and repeated edges are handled (a loop can
never join a tree; of repeated edges only the lightest can).

## Algorithm

Kruskal with an iterative union-find (path halving + union by size,
both inlined in the scan loop — no per-edge function call). The scan
stops as soon as `n-1` tree edges are taken.

Two orderings, chosen adaptively by density:

- **Sparse / ordinary graphs (`m <= 8*n`)**: edges are built as
  `(u, v, w)` triples with a C-level zip over the parsed numbers, then
  sorted with `list.sort(key=itemgetter(2))`. Sorting by key compares
  only the weight (a single int), which is much cheaper than comparing
  `(w, u, v)` tuples when many weights are equal.
- **Dense graphs (`m > 8*n`)**: edges are heapified as `(w, u, v)` and
  popped lightest-first until the tree is done. Heapify is linear,
  and a dense graph's tree is finished after a small fraction of the
  edges, so most edges are never touched.

Input is parsed with one C-level `split` + `map(int, ...)` pass, and
no Python-level loop runs over the edges before the scan.

## Speed (local, Python 3.13, solve() only, best of 3)

| case (hidden-test shape) | n | m | time |
|---|---|---|---|
| dense, one vertex heavy | 390 | 77,865 | 0.082 s |
| many repeated weights (1/2/3) | 27,720 | 87,120 | 0.086 s |
| long chain | 49,800 | 59,000 | 0.097 s |
| star | 39,600 | 58,079 | 0.090 s |
| disconnected | 49,800 | 59,000 | 0.116 s |
| practice test (kit) | 17,600 | 50,600 | 0.085 s |

For reference, the house reference (plain Kruskal) took 0.23–0.32 s
of wall time per hidden test on the graders, Python start included.

## Tests

```
python3.13 tests/run_tests.py
```

Checks 10 edge cases, 300 random small graphs against an independent
O(V²) Prim reference, and benchmarks the shapes above (including the
kit's practice test, whose answer is verified against the kit).

## Files

- `main.py` — the solver (the entrypoint).
- `tests/run_tests.py` — correctness + benchmark suite.
- `LICENSE` — 0BSD.
