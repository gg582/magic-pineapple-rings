#!/usr/bin/env python3
"""
Z3 solver for the generalized puzzle G_{n,m} defined in constraints.md.

Cells:      V_{n,m} = { (r,s,t) | 1<=r<=m, s in Z/nZ, 1<=t<=r }
Size:       N = n*m*(m+1)/2
Labeling:   x : V -> {1..N} bijective
Constraints:
  (R) row sums    sum_{v in R_r} x(v) = n*r*(N+1)/2          (1<=r<=m)
  (C) balanced    column sums S_s in {floor(T/n), ceil(T/n)}, T = N(N+1)/2
  (A) antipodal   x(r,s,t) + x(r,s+n/2,t) = N+1              (only if 2|n)
Quotient:   solutions counted up to the dihedral group D_n acting on s.

Usage:
  python3 solve.py solve  n m [--png out.png]
  python3 solve.py count  n m [--limit L] [--timeout MS]
  python3 solve.py check  n m            # SAT/UNSAT only
"""
import argparse
import json
import math
import sys
import time

from z3 import And, Distinct, Int, Or, Solver, Sum, sat


def cells(n, m):
    return [(r, s, t) for r in range(1, m + 1) for s in range(n) for t in range(1, r + 1)]


def build(n, m):
    """Return (solver, x-dict, cell list, N)."""
    N = n * m * (m + 1) // 2
    cs = cells(n, m)
    x = {c: Int(f"x_{c[0]}_{c[1]}_{c[2]}") for c in cs}
    sv = Solver()
    sv.add([And(1 <= x[c], x[c] <= N) for c in cs])
    sv.add(Distinct(*[x[c] for c in cs]))
    # (R) row sums: 2*sum == n*r*(N+1)  (odd RHS -> immediate UNSAT)
    for r in range(1, m + 1):
        sv.add(2 * Sum([x[(r, ss, t)] for ss in range(n) for t in range(1, r + 1)])
               == n * r * (N + 1))
    # (C) balanced column sums
    T = N * (N + 1) // 2
    lo, hi = T // n, (T + n - 1) // n
    for ss in range(n):
        S = Sum([x[(r, ss, t)] for r in range(1, m + 1) for t in range(1, r + 1)])
        sv.add(S >= lo, S <= hi)
    # (A) antipodal pairing for even n
    if n % 2 == 0:
        h = n // 2
        for r in range(1, m + 1):
            for ss in range(h):
                for t in range(1, r + 1):
                    sv.add(x[(r, ss, t)] + x[(r, ss + h, t)] == N + 1)
    return sv, x, cs, N


def stats(vals, n, m, N):
    row_sums = {r: sum(vals[(r, s, t)] for s in range(n) for t in range(1, r + 1))
                for r in range(1, m + 1)}
    col_sums = {s: sum(vals[(r, s, t)] for r in range(1, m + 1) for t in range(1, r + 1))
                for s in range(n)}
    antipodal_ok = None
    if n % 2 == 0:
        h = n // 2
        antipodal_ok = all(vals[(r, s, t)] + vals[(r, s + h, t)] == N + 1
                           for r in range(1, m + 1) for s in range(h)
                           for t in range(1, r + 1))
    return {"row_sums": row_sums, "col_sums": col_sums, "antipodal_ok": antipodal_ok}


def canonical(vals, n, m, cs):
    """Canonical representative of the D_n orbit (min over 2n transforms)."""
    reps = []
    for k in range(n):
        reps.append(tuple(vals[(r, (s - k) % n, t)] for (r, s, t) in cs))      # rho^k
        reps.append(tuple(vals[(r, (k - s) % n, t)] for (r, s, t) in cs))      # rho^k sigma
    return min(reps)


def enumerate_solutions(n, m, limit, timeout_ms):
    sv, x, cs, N = build(n, m)
    if timeout_ms:
        sv.set("timeout", timeout_ms)
    sols = []
    complete = False
    t0 = time.time()
    while len(sols) < limit:
        res = sv.check()
        if str(res) == "unsat":
            complete = True
            break
        if res != sat:
            break  # unknown (timeout) -> incomplete
        model = sv.model()
        vals = {c: model[x[c]].as_long() for c in cs}
        sols.append(vals)
        sv.add(Or(*[x[c] != vals[c] for c in cs]))
    return sols, complete, time.time() - t0, N, cs


def cmd_solve(n, m, png=None):
    sv, x, cs, N = build(n, m)
    if sv.check() != sat:
        print(f"G_{{{n},{m}}} = empty  (UNSAT)")
        return
    model = sv.model()
    vals = {c: model[x[c]].as_long() for c in cs}
    st = stats(vals, n, m, N)
    print(f"G_{{{n},{m}}} : SAT, N = {N}")
    for r in range(1, m + 1):
        for s in range(n):
            print(f"  r={r} s={s}: {[vals[(r, s, t)] for t in range(1, r + 1)]}")
    print("  row sums:", st["row_sums"], " target n*r*(N+1)/2:",
          {r: n * r * (N + 1) // 2 for r in range(1, m + 1)})
    print("  col sums:", st["col_sums"], " antipodal_ok:", st["antipodal_ok"])
    if png:
        make_png(vals, n, m, N, png)


def cmd_count(n, m, limit, timeout_ms):
    sols, complete, dt, N, cs = enumerate_solutions(n, m, limit, timeout_ms)
    orbits = {canonical(v, n, m, cs) for v in sols}
    out = {"n": n, "m": m, "N": N, "raw": len(sols), "orbits": len(orbits),
           "complete": complete, "seconds": round(dt, 2)}
    print(json.dumps(out))
    return out


def cmd_check(n, m, timeout_ms=60000):
    sv, x, cs, N = build(n, m)
    sv.set("timeout", timeout_ms)
    res = sv.check()
    print(f"({n},{m}): {res}")
    return str(res)


def make_png(vals, n, m, N, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    cell = 1.0
    gap = 0.6
    col_w = m * cell
    fig_w = n * col_w + (n - 1) * gap + 2
    fig_h = m * (cell + 0.35) + 2.5
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    cmap = plt.get_cmap("viridis")

    y = 1.8
    for r in range(1, m + 1):
        x0 = 1.0
        for s in range(n):
            # right-align row r inside its m-wide column block
            off = (m - r) * cell
            for t in range(1, r + 1):
                v = vals[(r, s, t)]
                ax.add_patch(Rectangle((x0 + off + (t - 1) * cell, y), cell, cell,
                                       facecolor=cmap((v - 1) / max(N - 1, 1)),
                                       edgecolor="black", lw=0.8))
                ax.text(x0 + off + (t - 0.5) * cell, y + 0.5 * cell, str(v),
                        ha="center", va="center", fontsize=11,
                        color="white" if v <= N * 0.6 else "black")
            x0 += col_w + gap
        ax.text(0.55, y + 0.5 * cell, f"r={r}", ha="center", va="center", fontsize=10)
        y += cell + 0.35

    # column labels + sums
    x0 = 1.0
    T = N * (N + 1) // 2
    for s in range(n):
        S = sum(vals[(r, s, t)] for r in range(1, m + 1) for t in range(1, r + 1))
        ax.text(x0 + col_w / 2, 1.25, f"s={s}", ha="center", fontsize=10)
        ax.text(x0 + col_w / 2, 0.75, f"S={S}", ha="center", fontsize=10)
        x0 += col_w + gap
    ax.text(0.55, 0.75, f"T/n={T/n:.1f}", ha="center", va="center", fontsize=9)
    ax.set_xlim(0, fig_w)
    ax.set_ylim(0, fig_h)
    ax.set_aspect("equal")
    ax.axis("off")
    extra = ", antipodal x(v)+x(iota(v))=N+1" if n % 2 == 0 else ""
    ax.set_title(f"$\\mathcal{{G}}_{{{n},{m}}}$ solution,  $N={N}$,  "
                 f"row sums $A_r={n}r(N+1)/2${extra}", fontsize=11)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    print(f"png written: {path}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["solve", "count", "check"])
    p.add_argument("n", type=int)
    p.add_argument("m", type=int)
    p.add_argument("--png", default=None)
    p.add_argument("--limit", type=int, default=200000)
    p.add_argument("--timeout", type=int, default=120000, help="ms")
    a = p.parse_args()
    if a.cmd == "solve":
        cmd_solve(a.n, a.m, a.png)
    elif a.cmd == "count":
        cmd_count(a.n, a.m, a.limit, a.timeout)
    else:
        cmd_check(a.n, a.m, a.timeout)


if __name__ == "__main__":
    main()
