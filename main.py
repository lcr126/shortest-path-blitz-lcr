"""Single-source shortest path solver for Shortest Path Blitz.

Reads one case and writes one answer per query: the exact minimum total
weight of a directed path from s to t, or -1 when t is unreachable.

Input (one case): first line N M Q, then M lines "u v w" (a directed edge
from u to v of weight w, 0 <= w <= 10**12, parallel edges and self-loops
allowed), then Q lines "s t" (a query). Nodes are numbered 0..N-1.

Grading channel: the case is read from <input-dir>/<id>.in (the only file
in the input directory) and the answers are written to
<output-dir>/<id>.out. The directories come from the MAKEFUN_INPUT_DIR and
MAKEFUN_OUTPUT_DIR environment variables where the grader sets them; in a
container they are /input and /output. When there is no input directory
(local testing), the case is read from standard input and the answers go
to standard output.

Method: queries are grouped by their source and duplicate (s, t) pairs are
answered once. For each distinct source one Dijkstra run (binary heap,
exact integers) settles nodes until every target asked from that source is
settled, then stops -- it never searches past the last target. A fresh
distance list per source keeps the per-pop stale check to a single integer
compare. Edge weights are non-negative, so Dijkstra is exact, including
zero-weight edges and zero-weight cycles; s == t answers 0 and a target
never reached answers -1.

Standard library only, no network, no threads, deterministic: two runs
write the same bytes.
"""

import os
import sys
from heapq import heappush, heappop

INF = 1 << 62


INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def read_case():
    """Return (case_bytes, stem) where stem names the output file, or None
    when the case came from standard input."""
    try:
        names = [f for f in os.listdir(INPUT_DIR) if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join(INPUT_DIR, name), "rb") as fh:
            return fh.read(), name[:-3]
    return sys.stdin.buffer.read(), None


def write_out(text, stem):
    if stem is not None:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        with open(os.path.join(OUTPUT_DIR, stem + ".out"), "wb") as fh:
            fh.write(text)
    else:
        sys.stdout.buffer.write(text)


def main():
    data, stem = read_case()
    if not data:
        write_out(b"", stem)
        return

    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]

    adj = [[] for _ in range(n)]
    idx = 3
    for _ in range(m):
        u = nums[idx]
        v = nums[idx + 1]
        w = nums[idx + 2]
        idx += 3
        adj[u].append((w, v))

    # Group queries by source; duplicate (s, t) pairs share one answer.
    by_src = {}
    for qi in range(q):
        s = nums[idx]
        t = nums[idx + 1]
        idx += 2
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [qi]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [qi]
            else:
                lst.append(qi)

    ans = [-1] * q

    if m == 0:
        # No edges: only s == t is reachable, with distance 0.
        for s, d in by_src.items():
            lst = d.get(s)
            if lst is not None:
                for qi in lst:
                    ans[qi] = 0
        write_out(("\n".join(map(str, ans)) + "\n").encode(), stem)
        return

    push = heappush
    pop = heappop
    for s, tq in by_src.items():
        remaining = len(tq)
        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        while heap:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            lst = tq.get(u)
            if lst is not None:
                for qi in lst:
                    ans[qi] = d
                remaining -= 1
                if remaining == 0:
                    break
            for w, v in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))

    write_out(("\n".join(map(str, ans)) + "\n").encode(), stem)


main()
