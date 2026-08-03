#!/usr/bin/env python3
"""
Stochastic local search constructor for large G_{n,m} instances,
used where exact z3 solving becomes slow. Result is verified against
the z3 model (solve.build) before being accepted.

Only m=2 style column constraints matter for even n (row sums are then
automatic from the antipodal pairing), but the verifier checks everything.
"""
import random
import sys

from z3 import sat

from solve import build, cells


def target_sums(n, m, N):
    T = N * (N + 1) // 2
    return T // n, (T + n - 1) // n


def sls_even(n, m, seed=0, steps=400000, restarts=50):
    """
    Even n, min-conflicts with L1 penalty on column sums.
    State: one value per antipodal value-pair at each free position (s < n/2);
    antipodes are forced to the complement, which makes row sums automatic.
    Layout: free positions are grouped by column, M = m(m+1)/2 cells each.
    """
    rng = random.Random(seed)
    N = n * m * (m + 1) // 2
    h = n // 2
    M = m * (m + 1) // 2
    lo, hi = target_sums(n, m, N)
    npairs = N // 2
    # free position i (0..h*M-1) -> (column s=i//M, cell index within column)
    cell_list = [(r, t) for r in range(1, m + 1) for t in range(1, r + 1)]

    for _ in range(restarts):
        order = list(range(1, npairs + 1))
        rng.shuffle(order)
        big = [rng.random() < 0.5 for _ in range(h * M)]
        val = [(N + 1 - p) if b else p for p, b in zip(order, big)]
        S = [sum(val[M * s:M * s + M]) for s in range(h)]

        def viol(x):
            return max(lo - x, x - hi, 0)

        pen = sum(viol(x) for x in S)
        for _step in range(steps):
            if pen == 0:
                vals = {}
                for i in range(h * M):
                    s = i // M
                    r, t = cell_list[i % M]
                    vals[(r, s, t)] = val[i]
                    vals[(r, s + h, t)] = N + 1 - val[i]
                return vals
            bad = [s for s in range(h) if viol(S[s]) > 0]
            s = rng.choice(bad)
            i = M * s + rng.randrange(M)
            best = None
            for _try in range(40):
                j = rng.randrange(h * M)
                sj = j // M
                if i == j or sj == s:
                    continue  # same-column swap leaves all column sums unchanged
                vi, vj = val[i], val[j]
                old = viol(S[s]) + viol(S[sj])
                nsi = S[s] - vi + vj
                nsj = S[sj] - vj + vi
                new = viol(nsi) + viol(nsj)
                d = new - old
                if best is None or d < best[0]:
                    best = (d, j, nsi, nsj, sj)
            if best is None:
                continue
            d, j, nsi, nsj, sj = best
            if d <= 0 or rng.random() < 0.02:
                order[i], order[j] = order[j], order[i]
                big[i], big[j] = big[j], big[i]
                val[i], val[j] = val[j], val[i]
                S[s] = nsi
                if sj != s:
                    S[sj] = nsj
                pen += d
            elif rng.random() < 0.1:
                old = viol(S[s])
                nsi = S[s] - val[i] + (N + 1 - val[i])
                d = viol(nsi) - old
                if d <= 0 or rng.random() < 0.05:
                    big[i] = not big[i]
                    val[i] = N + 1 - val[i]
                    S[s] = nsi
                    pen += d
    return None


def verify(vals, n, m):
    sv, x, cs, N = build(n, m)
    sv.add([x[c] == vals[c] for c in cs])
    return sv.check() == sat


def solve_pair_z3(n, timeout_ms=120000):
    """
    Reduced z3 model for m=2, even n: one variable per antipodal pair.
    Position-pairs: A_s=(1,s,1), B_s=(2,s,1), C_s=(2,s,2) for s < n/2.
    Returns vals dict or None.
    """
    from z3 import If, Int, Distinct, And, Solver, Sum, sat
    N = 3 * n
    h = n // 2
    lo, hi = target_sums(n, 2, N)
    pA = [Int(f"pA_{s}") for s in range(h)]
    pB = [Int(f"pB_{s}") for s in range(h)]
    pC = [Int(f"pC_{s}") for s in range(h)]
    oA = [Int(f"oA_{s}") for s in range(h)]
    oB = [Int(f"oB_{s}") for s in range(h)]
    oC = [Int(f"oC_{s}") for s in range(h)]
    sv = Solver()
    sv.set("timeout", timeout_ms)
    P = pA + pB + pC
    sv.add([And(1 <= p, p <= N // 2) for p in P])
    sv.add(Distinct(*P))
    sv.add([And(0 <= o, o <= 1) for o in oA + oB + oC])
    # rotation symmetry break: value 1 sits at (1,0,1)
    sv.add(pA[0] == 1, oA[0] == 0)
    for s in range(h):
        vA = If(oA[s] == 0, pA[s], N + 1 - pA[s])
        vB = If(oB[s] == 0, pB[s], N + 1 - pB[s])
        vC = If(oC[s] == 0, pC[s], N + 1 - pC[s])
        sv.add(lo <= vA + vB + vC, vA + vB + vC <= hi)
    if sv.check() != sat:
        return None
    md = sv.model()
    vals = {}
    for s in range(h):
        for (P_, o_, key) in ((pA, oA, (1, s, 1)), (pB, oB, (2, s, 1)), (pC, oC, (2, s, 2))):
            p = md[P_[s]].as_long()
            v = p if md[o_[s]].as_long() == 0 else N + 1 - p
            vals[key] = v
            vals[(key[0], s + h, key[2])] = N + 1 - v
    assert verify(vals, n, 2)
    return vals


def sls_odd(n, m, seed=0, steps=600000, restarts=50):
    """
    Odd n (no antipodal constraint): full permutation, L1 penalty on
    row sums (target A_r = n*r*(N+1)/2) and column sums (target band [lo,hi]).
    """
    rng = random.Random(seed)
    N = n * m * (m + 1) // 2
    T = N * (N + 1) // 2
    lo, hi = T // n, (T + n - 1) // n
    A = {r: n * r * (N + 1) // 2 for r in range(1, m + 1)}
    order_cells = [(r, s, t) for r in range(1, m + 1) for s in range(n) for t in range(1, r + 1)]
    row_of = [c[0] for c in order_cells]
    col_of = [c[1] for c in order_cells]

    for _ in range(restarts):
        perm = list(range(1, N + 1))
        rng.shuffle(perm)
        Rsum = {r: 0 for r in range(1, m + 1)}
        Csum = [0] * n
        for i, v in enumerate(perm):
            Rsum[row_of[i]] += v
            Csum[col_of[i]] += v

        def rviol(r):
            return abs(Rsum[r] - A[r])

        def cviol(s):
            return max(lo - Csum[s], Csum[s] - hi, 0)

        pen = sum(rviol(r) for r in Rsum) + sum(cviol(s) for s in range(n))
        for _step in range(steps):
            if pen == 0:
                return {order_cells[i]: perm[i] for i in range(N)}
            bad_rows = [r for r in Rsum if rviol(r) > 0]
            bad_cols = [s for s in range(n) if cviol(s) > 0]
            if bad_rows and (not bad_cols or rng.random() < 0.5):
                r = rng.choice(bad_rows)
                cand = [i for i in range(N) if row_of[i] == r]
            else:
                s = rng.choice(bad_cols)
                cand = [i for i in range(N) if col_of[i] == s]
            i = rng.choice(cand)
            ri, si = row_of[i], col_of[i]
            best = None
            for _try in range(40):
                j = rng.randrange(N)
                if i == j:
                    continue
                rj, sj = row_of[j], col_of[j]
                vi, vj = perm[i], perm[j]
                old = rviol(ri) + cviol(si) + (0 if rj == ri else rviol(rj)) + (0 if sj == si else cviol(sj))
                save = {}
                Rsum[ri] += vj - vi
                Csum[si] += vj - vi
                Rsum[rj] += vi - vj
                Csum[sj] += vi - vj
                new = rviol(ri) + cviol(si) + (0 if rj == ri else rviol(rj)) + (0 if sj == si else cviol(sj))
                Rsum[ri] -= vj - vi
                Csum[si] -= vj - vi
                Rsum[rj] -= vi - vj
                Csum[sj] -= vi - vj
                d = new - old
                if best is None or d < best[0]:
                    best = (d, j)
            d, j = best
            if d <= 0 or rng.random() < 0.02:
                rj, sj = row_of[j], col_of[j]
                vi, vj = perm[i], perm[j]
                Rsum[ri] += vj - vi
                Csum[si] += vj - vi
                Rsum[rj] += vi - vj
                Csum[sj] += vi - vj
                perm[i], perm[j] = vj, vi
                pen += d
    return None


def solve_large_odd(n, m, seed=0):
    vals = sls_odd(n, m, seed=seed)
    if vals is None:
        return None
    assert verify(vals, n, m), "SLS result failed z3 verification"
    return vals


def solve_large(n, m, seed=0):
    if n % 2 != 0:
        raise NotImplementedError("odd n constructor not implemented")
    vals = sls_even(n, m, seed=seed)
    if vals is None:
        return None
    assert verify(vals, n, m), "SLS result failed z3 verification"
    return vals


if __name__ == "__main__":
    n, m = int(sys.argv[1]), int(sys.argv[2])
    vals = solve_large(n, m)
    print("OK" if vals else "FAILED")
