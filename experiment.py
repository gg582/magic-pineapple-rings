#!/usr/bin/env python3
"""Run the G_{n,m} experiment grid and dump results.json."""
import json
import time

from z3 import sat

from solve import build, canonical, enumerate_solutions, stats


def predicted_empty(n, m):
    """Emptiness rule from constraints.md."""
    return m == 1 or (n % 2 == 1 and m % 4 in (0, 3))


def existence_grid(ns, ms, timeout_ms):
    rows = []
    for n in ns:
        for m in ms:
            sv, x, cs, N = build(n, m)
            sv.set("timeout", timeout_ms)
            t0 = time.time()
            res = str(sv.check())
            dt = time.time() - t0
            row = {"n": n, "m": m, "N": N, "result": res,
                   "seconds": round(dt, 3),
                   "predicted_empty": predicted_empty(n, m),
                   "consistent": (res == "unsat") == predicted_empty(n, m) if res != "unknown" else None}
            if res == "sat":
                model = sv.model()
                vals = {c: model[x[c]].as_long() for c in cs}
                st = stats(vals, n, m, N)
                row["col_sums"] = {str(k): v for k, v in st["col_sums"].items()}
                row["antipodal_ok"] = st["antipodal_ok"]
            rows.append(row)
            print("exist", row["n"], row["m"], res, f"{dt:.1f}s", flush=True)
    return rows


def count_cases(cases, limit, timeout_ms):
    rows = []
    for n, m in cases:
        sols, complete, dt, N, cs = enumerate_solutions(n, m, limit, timeout_ms)
        orbits = {canonical(v, n, m, cs) for v in sols}
        # invariant data from solutions
        T = N * (N + 1) // 2
        mu = T / n
        spreads = []
        vars_ = []
        for v in sols[:200]:  # sample for stats
            S = [sum(v[(r, s, t)] for r in range(1, m + 1) for t in range(1, r + 1))
                 for s in range(n)]
            spreads.append(max(S) - min(S))
            vars_.append(sum((Si - mu) ** 2 for Si in S) / n)
        row = {"n": n, "m": m, "N": N, "raw": len(sols), "orbits": len(orbits),
               "complete": complete, "seconds": round(dt, 2),
               "col_mean": mu,
               "col_spread_max": max(spreads) if spreads else None,
               "col_rel_spread": (max(spreads) / mu) if spreads else None,
               "col_variance": vars_[0] if vars_ else None,
               "col_variance_const": all(abs(x - vars_[0]) < 1e-9 for x in vars_) if vars_ else None}
        rows.append(row)
        print("count", row, flush=True)
    return rows


def main():
    out = {}
    out["existence"] = existence_grid(range(3, 9), range(1, 7), 60000)
    out["counts"] = count_cases(
        [(3, 2), (4, 2), (5, 2), (6, 2), (4, 3), (3, 5), (4, 4)],
        limit=500000, timeout_ms=300000)
    with open("results.json", "w") as f:
        json.dump(out, f, indent=1)
    print("done")


if __name__ == "__main__":
    main()
