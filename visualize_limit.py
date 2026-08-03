#!/usr/bin/env python3
"""
Visualize verified G_{n,2} solutions as n grows.

Panels
  limit_surface.png      normalized label field x/N over (s/n, cell-index/M),
                         bicubically rendered as a continuous visual surface
  limit_surface3d.png    3D surface of the same field for the largest n
  limit_polar.png        polar (disk) rendering: s -> angle, cell index -> radius
  limit_convergence.png  (a) column sums S_s/mu -> 1, (b) relative spread vs n (log-log)

Solutions: exact z3 for n=4,8,16 and verified SLS for n=32,64,128.
Cache: solutions_limit.json
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from z3 import sat

from construct import sls_even, verify
from solve import build

M = 3  # cells per column for m = 2
EXACT_NS = [4, 8, 16]
CELLS = [(1, 1), (2, 1), (2, 2)]  # (r,t) order within a column


def solve_exact(n):
    sv, x, cs, N = build(n, 2)
    if sv.check() != sat:
        return None
    md = sv.model()
    return {f"{c[0]},{c[1]},{c[2]}": md[x[c]].as_long() for c in cs}


def get_solutions():
    cache = "solutions_limit.json"
    sols = {}
    if os.path.exists(cache):
        sols = {int(k): v for k, v in json.load(open(cache)).items()}
        sols = {n: s for n, s in sols.items() if s}  # drop cached failures
    for n in EXACT_NS:
        if n not in sols:
            print("exact", n, flush=True)
            sols[n] = solve_exact(n)
    for n, budget in [(32, (4e5, 50)), (64, (4e5, 50)), (128, (4e6, 200))]:
        if n not in sols:
            print("sls", n, flush=True)
            from construct import sls_even, verify
            v = sls_even(n, 2, steps=int(budget[0]), restarts=int(budget[1]))
            if v is not None and verify(v, n, 2):
                sols[n] = {f"{k[0]},{k[1]},{k[2]}": val for k, val in v.items()}
    sols = {n: s for n, s in sols.items() if s}
    json.dump(sols, open(cache, "w"))
    return sols


def matrix(sol, n):
    """Z[idx, s] = normalized label x/N at cell CELLS[idx], column s."""
    N = 3 * n
    Z = np.zeros((M, n))
    for idx, (r, t) in enumerate(CELLS):
        for s in range(n):
            Z[idx, s] = sol[f"{r},{s},{t}"] / N
    return Z


def col_sums(sol, n):
    S = np.zeros(n)
    for (r, t) in CELLS:
        for s in range(n):
            S[s] += sol[f"{r},{s},{t}"]
    return S


def fig_surface(sols, ns=(8, 16, 64, 256)):
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), constrained_layout=True)
    for ax, n in zip(axes.flat, ns):
        Z = matrix(sols[str(n)] if str(n) in sols else sols[n], n)
        ax.imshow(Z, aspect="auto", interpolation="bicubic", cmap="viridis",
                  extent=[0, 1, 0, 1], origin="lower", vmin=0, vmax=1)
        ax.set_title(f"n = {n}   (grid {n}x{M}, N={3*n})")
        ax.set_xlabel(r"$s/n \to \theta/2\pi$")
        ax.set_ylabel("cell index / M")
    fig.suptitle(r"Normalized label field $x/N$ over $V_{n,2}$: smooth geometric rendering as $n$ grows")
    fig.savefig("limit_surface.png", dpi=150)
    plt.close(fig)


def fig_surface3d(sols, n=256):
    Z = matrix(sols[str(n)] if str(n) in sols else sols[n], n)
    xs = (np.arange(n) + 0.5) / n
    ys = (np.arange(M) + 0.5) / M
    X, Y = np.meshgrid(xs, ys)
    fig = plt.figure(figsize=(10, 7))
    ax = fig.add_subplot(111, projection="3d")
    ax.plot_surface(X, Y, Z, cmap="viridis", linewidth=0, antialiased=True,
                    rcount=200, ccount=400)
    ax.set_xlabel(r"$s/n$")
    ax.set_ylabel("cell index / M")
    ax.set_zlabel("x / N")
    ax.set_title(f"Continuous-surface view of a $G_{{{n},2}}$ solution (N={3*n})")
    fig.savefig("limit_surface3d.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def fig_polar(sols, n=256):
    Z = matrix(sols[str(n)] if str(n) in sols else sols[n], n)
    theta = np.linspace(0, 2 * np.pi, n + 1)
    rad = np.linspace(0, 1, M + 1)
    T, R = np.meshgrid(theta, rad)
    fig = plt.figure(figsize=(7.5, 7))
    ax = fig.add_subplot(111, projection="polar")
    # T/R are cell *edges* (n+1 by M+1), so use flat shading.  Gouraud
    # expects colour values on the grid vertices and rejects this shape.
    ax.pcolormesh(T, R, Z, cmap="viridis", shading="flat", vmin=0, vmax=1)
    ax.set_yticks([])
    ax.set_title(f"$G_{{{n},2}}$ solution on the disk: $s\\in\\mathbb{{Z}}/{n}\\mathbb{{Z}} \\to S^1$,\n"
                 f"column index $s$ = angle, cell slot = radius,  color = $x/N$", pad=18)
    fig.savefig("limit_polar.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def fig_convergence(sols):
    ns = sorted(int(k) for k in sols)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), constrained_layout=True)
    cmap = plt.get_cmap("plasma")
    for i, n in enumerate(ns):
        S = col_sums(sols[str(n)] if str(n) in sols else sols[n], n)
        N = 3 * n
        T = N * (N + 1) // 2
        mu = T / n
        ax1.plot(np.arange(n) / n, S / mu, ".", ms=2 if n > 32 else 4,
                 color=cmap(i / max(len(ns) - 1, 1)), label=f"n={n}")
    ax1.axhline(1, color="gray", ls="--", lw=1)
    ax1.set_xlabel(r"$s/n$")
    ax1.set_ylabel(r"$S_s / \mu$")
    ax1.set_title(r"Column sums $\to$ equidistribution:  $S_s/\mu \to 1$")
    ax1.legend(fontsize=8, markerscale=2)

    bns = np.array(ns, dtype=float)
    bound = 2 / (M * (3 * bns + 1))         # 1/mu with mu = M(N+1)/2
    meas = []
    for n in ns:
        S = col_sums(sols[str(n)] if str(n) in sols else sols[n], n)
        N = 3 * n
        mu = (N * (N + 1) // 2) / n
        meas.append((S.max() - S.min()) / mu)
    ax2.loglog(bns, bound, "o-", label=r"bound $1/\mu = 4/(M(N+1))$")
    ax2.loglog(bns, meas, "s--", label=r"measured $\max|S_s-S_{s'}|/\mu$")
    ax2.loglog(bns, 0.9 / bns, ":", color="gray", label=r"slope $1/n$")
    ax2.set_xlabel("n")
    ax2.set_ylabel("relative column spread")
    ax2.set_title(r"Relative spread $\leq 1/\mu \sim 2/(9n)\to 0$  (m=2)")
    ax2.legend(fontsize=8)
    fig.savefig("limit_convergence.png", dpi=150)
    plt.close(fig)


def main():
    sols = get_solutions()
    have = sorted(sols)
    print("have n:", have, flush=True)
    # panel ns: 4-term geometric-ish progression ending at the largest available
    big = have[-1]
    cand = [n for n in (8, 16, 32, 64, 128) if n in sols and n < big]
    panel_ns = (cand + [big])[-4:]
    fig_surface(sols, ns=panel_ns)
    print("limit_surface.png", flush=True)
    fig_surface3d(sols, n=big)
    print("limit_surface3d.png", flush=True)
    fig_polar(sols, n=big)
    print("limit_polar.png", flush=True)
    fig_convergence(sols)
    print("limit_convergence.png", flush=True)


if __name__ == "__main__":
    main()
