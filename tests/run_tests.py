#!/usr/bin/env python3
"""Tests for main.py: correctness vs an independent slow reference,
edge cases, determinism, and benchmarks shaped like the hidden tests.

Run: python3.13 tests/run_tests.py   (from the repo root)
The reference below is a plain O(V^2) Prim written independently of the
solver's Kruskal; it is slow on purpose and only used for verification.
"""
import importlib.util
import os
import random
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PY = os.environ.get("MST_PY", sys.executable)


def load_solver():
    spec = importlib.util.spec_from_file_location("mst_main", os.path.join(ROOT, "main.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def prim_reference(n, edges):
    """O(V^2) Prim, no heap. Returns MST total or -1. Independent of Kruskal."""
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        if u == v:
            continue
        adj[u].append((v, w))
        adj[v].append((u, w))
    INF = None
    dist = [INF] * n
    used = [False] * n
    dist[0] = 0
    total = 0
    for _ in range(n):
        u = -1
        best = INF
        for i in range(n):
            if not used[i] and dist[i] is not None and (best is None or dist[i] < best):
                best = dist[i]
                u = i
        if u < 0:
            return -1
        used[u] = True
        total += dist[u]
        for v, w in adj[u]:
            if not used[v] and (dist[v] is None or w < dist[v]):
                dist[v] = w
    return total


def to_input(n, edges):
    lines = ["%d %d" % (n, len(edges))]
    lines += ["%d %d %d" % (u, v, w) for u, v, w in edges]
    return ("\n".join(lines) + "\n").encode()


def run_solver_bytes(data):
    mod = load_solver()
    return mod.solve(data)


def check_random(trials=300):
    rng = random.Random(20261211)
    for t in range(trials):
        n = rng.randint(1, 12)
        m = rng.randint(0, n * (n - 1) // 2 + 6) if n > 1 else rng.randint(0, 4)
        edges = []
        for _ in range(m):
            u = rng.randrange(n)
            v = rng.randrange(n)
            w = rng.choice([0, 1, 2, 3, rng.randrange(0, 10 ** 6), rng.randrange(0, 2 ** 62)])
            edges.append((u, v, w))
        got = run_solver_bytes(to_input(n, edges))
        want = prim_reference(n, edges)
        assert got == want, (t, n, edges, got, want)
    print("random small graphs vs Prim reference: %d trials OK" % trials)


def check_edge_cases():
    cases = [
        # (input bytes, expected)
        (b"1 0\n", 0),
        (b"2 0\n", -1),
        (b"2 1\n0 1 0\n", 0),
        (b"3 1\n0 1 7\n", -1),
        (b"4 5\n0 1 1\n1 2 2\n2 3 3\n0 3 4\n1 3 5\n", 6),
        (b"5 6\n0 1 2\n1 2 2\n2 3 2\n3 4 2\n0 4 9\n1 3 1\n", 7),
        # loops + repeated edges + giant weights, answer > 2**63
        (b"6 11\n0 0 5\n0 1 4611686018427387903\n1 0 4611686018427387902\n"
         b"2 2 0\n1 2 4611686018427387903\n2 3 0\n3 4 9007199254740993\n"
         b"4 3 9007199254740995\n4 5 4611686018427387903\n"
         b"3 5 4611686018427387903\n5 5 1\n", 13844065254536904701),
        # all weights equal
        (b"4 6\n0 1 5\n0 2 5\n0 3 5\n1 2 5\n1 3 5\n2 3 5\n", 15),
        # negative-weight-free but zero-heavy disconnected by one vertex
        (b"4 3\n0 1 0\n1 2 0\n0 2 0\n", -1),
        # single edge, negative weights are out of spec but must not break
        (b"2 1\n0 1 4611686018427387904\n", 4611686018427387904),
    ]
    for i, (data, want) in enumerate(cases):
        got = run_solver_bytes(data)
        assert got == want, (i, got, want)
    print("edge cases: %d OK" % len(cases))


def gen_dense(rng, n=390, extra=2000, loops=10):
    edges = []
    for u in range(n):
        for v in range(u + 1, n):
            edges.append((u, v, rng.randrange(0, 2 ** 62)))
    for _ in range(extra):
        u, v = rng.randrange(n), rng.randrange(n)
        edges.append((u, v, rng.randrange(0, 2 ** 62)))
    for _ in range(loops):
        u = rng.randrange(n)
        edges.append((u, u, rng.randrange(0, 2 ** 62)))
    rng.shuffle(edges)
    return n, edges


def gen_repeated_weights(rng, n=27720, m=87120):
    edges = []
    # random spanning tree first (guarantees connected), then extra edges
    order = list(range(n))
    rng.shuffle(order)
    for i in range(1, n):
        u = order[i]
        v = order[rng.randrange(i)]
        edges.append((u, v, rng.choice([1, 2, 3])))
    while len(edges) < m:
        u, v = rng.randrange(n), rng.randrange(n)
        edges.append((u, v, rng.choice([1, 2, 3])))
    rng.shuffle(edges)
    return n, edges


def gen_chain(rng, n=49800, extra=9201):
    order = list(range(n))
    rng.shuffle(order)
    edges = []
    for i in range(n - 1):
        edges.append((order[i], order[i + 1], rng.randrange(0, 10 ** 6)))
    for _ in range(extra):
        u, v = rng.randrange(n), rng.randrange(n)
        edges.append((u, v, rng.randrange(10 ** 6, 2 ** 62)))
    rng.shuffle(edges)
    return n, edges


def gen_star(rng, n=39600, extra=18480):
    edges = [(0, v, rng.randrange(0, 2 ** 62)) for v in range(1, n)]
    for _ in range(extra):
        u, v = rng.randrange(1, n), rng.randrange(1, n)
        edges.append((u, v, rng.randrange(0, 2 ** 62)))
    rng.shuffle(edges)
    return n, edges


def gen_disconnected(rng, n=49800, m=59000):
    half = n // 2
    edges = []
    for _ in range(m):
        comp = rng.randrange(2)
        base = 0 if comp == 0 else half
        size = half if comp == 0 else n - half
        u = base + rng.randrange(size)
        v = base + rng.randrange(size)
        edges.append((u, v, rng.randrange(1, 10 ** 19)))
    return n, edges


def bench(name, n, edges, runs=3):
    data = to_input(n, edges)
    mod = load_solver()
    best = None
    ans = None
    for _ in range(runs):
        t0 = time.perf_counter()
        ans = mod.solve(data)
        dt = time.perf_counter() - t0
        best = dt if best is None else min(best, dt)
    print("bench %-18s n=%6d m=%6d  best %.3fs  ans=%s" % (name, n, len(edges), best, ans))
    return ans


def main():
    check_edge_cases()
    check_random()
    rng = random.Random(777)
    bench("dense", *gen_dense(rng))
    bench("repeated-weights", *gen_repeated_weights(rng))
    bench("chain", *gen_chain(rng))
    bench("star", *gen_star(rng))
    bench("disconnected", *gen_disconnected(rng))
    # practice test from the kit, if present
    kit = os.path.expanduser(
        "~/workspace/makefun/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa-kit"
    )
    p1 = os.path.join(kit, "examples/input/p1-practice.in")
    if os.path.exists(p1):
        with open(p1, "rb") as f:
            data = f.read()
        mod = load_solver()
        best = None
        ans = None
        for _ in range(3):
            t0 = time.perf_counter()
            ans = mod.solve(data)
            dt = time.perf_counter() - t0
            best = dt if best is None else min(best, dt)
        with open(os.path.join(kit, "examples/reference/p1-practice.out")) as f:
            want = int(f.read().strip())
        assert ans == want, (ans, want)
        print("bench practice          n= 17600 m= 50600  best %.3fs  ans=%s (matches kit)" % (best, ans))
    print("ALL OK")


if __name__ == "__main__":
    main()
