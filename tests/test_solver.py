"""Tests for main.py: correctness against an independent reference
(Bellman-Ford on small graphs, plain Dijkstra on larger ones), edge cases,
the file-based grading channel, and performance on hidden-test-shaped
graphs. Run: python3 tests/test_solver.py (uses the python3 that runs it).
"""

import os
import random
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
MAIN = os.path.join(REPO, "main.py")
PY = sys.executable


def run_solver(inp: bytes) -> str:
    """Run main.py in stdin/stdout mode."""
    p = subprocess.run([PY, MAIN], input=inp, capture_output=True, timeout=120)
    assert p.returncode == 0, f"exit {p.returncode}: {p.stderr.decode()[:500]}"
    assert p.stderr == b"", f"stderr not empty: {p.stderr.decode()[:500]}"
    return p.stdout.decode()


def parse_case(text: str):
    nums = list(map(int, text.split()))
    n, m, q = nums[0], nums[1], nums[2]
    idx = 3
    edges = []
    for _ in range(m):
        edges.append((nums[idx], nums[idx + 1], nums[idx + 2]))
        idx += 3
    queries = []
    for _ in range(q):
        queries.append((nums[idx], nums[idx + 1]))
        idx += 2
    return n, m, q, edges, queries


def bellman_ford(n, edges, queries):
    """Independent reference: Bellman-Ford per distinct source."""
    by_src = {}
    for qi, (s, t) in enumerate(queries):
        by_src.setdefault(s, []).append((qi, t))
    ans = [None] * len(queries)
    for s, qs in by_src.items():
        dist = [None] * n
        dist[s] = 0
        for _ in range(n - 1):
            changed = False
            for u, v, w in edges:
                du = dist[u]
                if du is not None and (dist[v] is None or du + w < dist[v]):
                    dist[v] = du + w
                    changed = True
            if not changed:
                break
        for qi, t in qs:
            ans[qi] = -1 if dist[t] is None else dist[t]
    return ans


def plain_dijkstra(n, edges, queries):
    """Independent reference: textbook Dijkstra with dict adjacency."""
    adj = {}
    for u, v, w in edges:
        adj.setdefault(u, []).append((v, w))
    import heapq
    by_src = {}
    for qi, (s, t) in enumerate(queries):
        by_src.setdefault(s, []).append((qi, t))
    ans = [None] * len(queries)
    for s, qs in by_src.items():
        dist = {s: 0}
        heap = [(0, s)]
        done = set()
        want = {t for _, t in qs}
        while heap and len(done & want) < len(want):
            d, u = heapq.heappop(heap)
            if d != dist.get(u):
                continue
            done.add(u)
            for v, w in adj.get(u, ()):
                nd = d + w
                if nd < dist.get(v, 1 << 62):
                    dist[v] = nd
                    heapq.heappush(heap, (nd, v))
        for qi, t in qs:
            ans[qi] = dist.get(t, -1)
    return ans


def fmt_case(n, edges, queries):
    lines = [f"{n} {len(edges)} {len(queries)}"]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    lines += [f"{s} {t}" for s, t in queries]
    return ("\n".join(lines) + "\n").encode()


def test_random_small(cases=200):
    rng = random.Random(20261211)
    for case in range(cases):
        n = rng.randrange(1, 31)
        m = rng.randrange(0, 90)
        edges = []
        for _ in range(m):
            u = rng.randrange(n)
            v = rng.randrange(n)
            w = rng.choice([0, 0, 1, 2, 3, 10, 10**9, 10**12])
            edges.append((u, v, w))
        q = rng.randrange(1, 40)
        queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(q)]
        # sprinkle repeated pairs and s == t
        if queries:
            queries += [queries[0]] * rng.randrange(0, 3)
            queries.append((queries[0][0], queries[0][0]))
        want = bellman_ford(n, edges, queries)
        got = [int(x) for x in run_solver(fmt_case(n, edges, queries)).split()]
        assert got == want, f"case {case}: got {got} want {want}\nn={n} edges={edges} queries={queries}"
    print(f"random small vs Bellman-Ford: {cases} cases OK")


def test_edge_cases():
    cases = [
        # single node, no edges, s == t
        ("1 0 1\n0 0\n", [0]),
        # no edges, unreachable
        ("5 0 3\n0 1\n2 2\n4 0\n", [-1, 0, -1]),
        # parallel edges, lightest last
        ("2 3 1\n0 1 9\n0 1 5\n0 1 7\n0 1\n", [5]),
        # parallel edges, lightest first
        ("2 3 1\n0 1 5\n0 1 9\n0 1 7\n0 1\n", [5]),
        # zero-weight cycle
        ("3 3 1\n0 1 0\n1 2 0\n2 0 0\n0 2\n", [0]),
        # zero edge vs positive
        ("3 3 2\n0 1 0\n1 2 5\n0 2 9\n0 2\n2 0\n", [5, -1]),
        # longer path lighter than shorter one
        ("4 4 1\n0 1 100\n0 2 1\n2 3 1\n1 3 1\n0 3\n", [2]),
        # lightest edge first misses (greedy trap)
        ("4 4 1\n0 1 1\n0 2 2\n1 3 100\n2 3 2\n0 3\n", [4]),
        # node first reached by a heavier edge than its best
        ("4 4 1\n0 1 10\n0 2 1\n2 1 1\n1 3 1\n0 3\n", [3]),
        # huge answers past 2**53
        ("3 2 1\n0 1 1000000000000\n1 2 10000000000000\n0 2\n", [11000000000000]),
        # answers 10**9+1, 2**31, 2*10**13
        ("2 1 1\n0 1 1000000001\n0 1\n", [1000000001]),
        ("2 1 1\n0 1 2147483648\n0 1\n", [2147483648]),
        ("2 1 1\n0 1 20000000000000\n0 1\n", [20000000000000]),
        # self-loop only
        ("1 1 1\n0 0 7\n0 0\n", [0]),
        # one-way edge
        ("2 1 2\n0 1 3\n0 1\n1 0\n", [3, -1]),
        # source with no edge out
        ("3 1 2\n1 2 4\n0 2\n1 2\n", [-1, 4]),
        # one target from three sources
        ("4 3 3\n0 3 5\n1 3 2\n2 3 9\n0 3\n1 3\n2 3\n", [5, 2, 9]),
        # chain against id order
        ("5 4 1\n4 3 1\n3 2 1\n2 1 1\n1 0 1\n4 0\n", [4]),
    ]
    for text, want in cases:
        got = [int(x) for x in run_solver(text.encode()).split()]
        assert got == want, f"{text!r}: got {got} want {want}"
    print(f"edge cases: {len(cases)} OK")


def test_examples():
    kit = "/tmp/sp-kit/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6-kit/examples"
    for cid in ("ex1-brief", "ex2-edges", "ex3-single", "p1-practice"):
        inp = open(f"{kit}/input/{cid}.in", "rb").read()
        want = open(f"{kit}/reference/{cid}.out").read().strip().split()
        t0 = time.process_time()
        got = run_solver(inp).split()
        dt = time.process_time() - t0
        assert got == want, f"{cid}: mismatch ({len(got)} vs {len(want)} lines)"
        print(f"example {cid}: OK ({dt:.3f}s cpu incl. subprocess spawn)")
    print("public examples: all OK")


def test_file_channel():
    """Grader mode: /input/<id>.in -> /output/<id>.out, stdin closed."""
    if not os.access("/", os.W_OK):
        print("file channel: skipped (cannot create /input)")
        return
    os.makedirs("/input", exist_ok=True)
    os.makedirs("/output", exist_ok=True)
    for f in os.listdir("/input"):
        os.remove(os.path.join("/input", f))
    for f in os.listdir("/output"):
        os.remove(os.path.join("/output", f))
    open("/input/t1.in", "w").write("3 3 2\n0 1 4\n1 2 5\n0 2 20\n0 2\n2 0\n")
    p = subprocess.run([PY, MAIN], stdin=subprocess.DEVNULL,
                       capture_output=True, timeout=60)
    assert p.returncode == 0, p.stderr.decode()[:500]
    assert p.stdout == b"", f"stdout must be empty, got {p.stdout!r}"
    out = open("/output/t1.out").read()
    assert out.split() == ["9", "-1"], f"file channel: {out!r}"
    print("file channel /input -> /output: OK")
    # Clean up so later stdin-mode tests are not shadowed by a stale /input.
    os.remove("/input/t1.in")
    os.remove("/output/t1.out")


def test_env_channel():
    """Grader mode on the process driver: MAKEFUN_INPUT_DIR/OUTPUT_DIR."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        inp = os.path.join(d, "in")
        out = os.path.join(d, "out")
        os.makedirs(inp)
        open(os.path.join(inp, "env1.in"), "w").write(
            "3 3 2\n0 1 4\n1 2 5\n0 2 20\n0 2\n2 0\n")
        env = dict(os.environ)
        env["MAKEFUN_INPUT_DIR"] = inp
        env["MAKEFUN_OUTPUT_DIR"] = out
        p = subprocess.run([PY, MAIN], stdin=subprocess.DEVNULL,
                           capture_output=True, timeout=60, env=env)
        assert p.returncode == 0, p.stderr.decode()[:500]
        assert p.stdout == b"", f"stdout must be empty, got {p.stdout!r}"
        got = open(os.path.join(out, "env1.out")).read()
        assert got.split() == ["9", "-1"], f"env channel: {got!r}"
    print("env channel MAKEFUN_INPUT_DIR/OUTPUT_DIR: OK")


def bench(name, text):
    n, m, q, edges, queries = parse_case(text)
    want = plain_dijkstra(n, edges, queries)
    t0 = time.process_time()
    got = [int(x) for x in run_solver(text.encode()).split()]
    dt = time.process_time() - t0
    assert got == want, f"{name}: wrong answers"
    print(f"bench {name}: n={n} m={m} q={q} cpu={dt:.3f}s OK")


def test_perf():
    rng = random.Random(7)
    # large random sparse, 2 sources (hidden-test shape)
    n, m, q = 15000, 30000, 15000
    es = set()
    while len(es) < m:
        u = rng.randrange(n)
        v = rng.randrange(n)
        if u != v:
            es.add((u, v))
    edges = [(u, v, rng.randrange(0, 10**9)) for u, v in es]
    srcs = rng.sample(range(n), 2)
    queries = [(rng.choice(srcs), rng.randrange(n)) for _ in range(q)]
    bench("random-15k", fmt_case(n, list(edges), queries).decode())
    # long chain, 3 sources at start, huge weights
    n, m = 20000, 19999
    edges = [(i, i + 1, rng.randrange(10**11, 10**12)) for i in range(n - 1)]
    queries = [(rng.choice([0, 1, 2]), rng.randrange(n)) for _ in range(10001)]
    bench("chain-20k", fmt_case(n, edges, queries).decode())
    # fan-out hub
    n = 21003
    edges = [(0, i, rng.randrange(1, 1000)) for i in range(1, 15001)]
    edges += [(i, 15001 + (i % 6000), rng.randrange(1, 1000)) for i in range(1, 15001)]
    edges += [(15001 + i, 20001 + (i % 1000), rng.randrange(1, 1000)) for i in range(6000)]
    queries = [(rng.choice([0, 1]), rng.randrange(n)) for _ in range(10001)]
    bench("fanout-21k", fmt_case(n, edges, queries).decode())
    # many sources: 150 small components
    edges = []
    queries = []
    base = 0
    for _ in range(150):
        cn = rng.randrange(40, 201)
        for _ in range(rng.randrange(cn, 2 * cn)):
            edges.append((base + rng.randrange(cn), base + rng.randrange(cn),
                          rng.randrange(0, 1000)))
        for _ in range(rng.randrange(1, 12)):
            queries.append((base + rng.randrange(cn), base + rng.randrange(cn)))
        base += cn
    bench("many-sources-150", fmt_case(base, edges, queries).decode())
    # repeated pairs: 50k queries, 25 pairs
    n, m = 7500, 17500
    es = set()
    while len(es) < m:
        u = rng.randrange(n)
        v = rng.randrange(n)
        if u != v:
            es.add((u, v))
    edges = [(u, v, rng.randrange(0, 10**9)) for u, v in es]
    pairs = [(rng.randrange(n), rng.randrange(n)) for _ in range(25)]
    queries = [rng.choice(pairs) for _ in range(50000)]
    bench("repeated-pairs-50k", fmt_case(n, edges, queries).decode())
    # zero/one/two weights
    n, m = 12345, 35249
    es = set()
    while len(es) < m:
        u = rng.randrange(n)
        v = rng.randrange(n)
        if u != v:
            es.add((u, v))
    edges = [(u, v, rng.choice([0, 1, 2])) for u, v in es]
    queries = [(rng.choice([0, 1, 2]), rng.randrange(n)) for _ in range(10000)]
    bench("ties-012", fmt_case(n, edges, queries).decode())


if __name__ == "__main__":
    test_random_small()
    test_edge_cases()
    test_examples()
    test_file_channel()
    test_env_channel()
    test_perf()
    print("ALL TESTS PASSED")
