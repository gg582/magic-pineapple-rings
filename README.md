# Generalized G(n,m) Puzzle — Z3 Report

This directory contains a Z3 solver, verified witnesses, and asymptotic diagnostics for the puzzle defined in `constraints.md`.

## Model

The cells are V(n,m) = {(r,s,t): 1 <= r <= m, s in Z/nZ, 1 <= t <= r}, with N = n*m*(m+1)/2. A solution is a bijection x: V -> {1,...,N} satisfying:

- row sums sum(R_r) = n*r*(N+1)/2;
- column sums differing by at most one;
- for even n, antipodal complements x(r,s,t) + x(r,s+n/2,t) = N+1.

Solutions are quotiented by the dihedral action D_n.

## Files and reproduction

- `solve.py`: exact Z3 model (`solve`, `check`, and complete `count` commands).
- `construct.py`: large even-n, m=2 constructor with Z3 verification.
- `experiment.py`: existence-grid and enumeration driver.
- `visualize_limit.py`: discrete (non-interpolated) surface, 3D, polar, and convergence plots.
- `README.ko.md`: original Korean report.

```bash
python3 solve.py solve 4 2 --png example_n4_m2.png
python3 solve.py count 3 2
python3 solve.py check 3 4
python3 visualize_limit.py
```

## Verified examples

| instance | result | image |
|---|---:|---|
| (3,2) | SAT, N=9 | [example_n3_m2.png](example_n3_m2.png) |
| (4,2) | SAT, N=12 | [example_n4_m2.png](example_n4_m2.png) |

The cached m=2 witnesses for n=4, 8, 16, 32, 64, and 128 all pass the original Z3 constraints. Large witnesses are produced from the antipodal-pair reduction and then checked by the full model.

The plots use nearest-neighbour/flat rendering: every coloured block is an actual discrete cell. No bicubic interpolation is used. The 3D plot is a geometric display of the grid, not a claim that a unique continuous limiting function exists.

![Discrete label field](limit_surface.png)

![Polar layout](limit_polar.png)

## Existence experiment

The exact model was given a 60-second timeout for 3 <= n <= 8 and 1 <= m <= 6. `S`, `U`, and `?` mean SAT, UNSAT, and timeout/unknown.

| n / m | 1 | 2 | 3 | 4 | 5 | 6 |
|---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 3 | U | S | U | U | S (139 s) | ? |
| 4 | U | S | S | S | S | S |
| 5 | U | S | U | U | ? | ? |
| 6 | U | S | S | S | ? | ? |
| 7 | U | S | U | U | ? | ? |
| 8 | U | S | S | ? | ? | ? |

The longer-time rerun also returned unknown for (3,6) and (5,5) after 300 seconds each. Unknown is not evidence of nonexistence. Additional 600-second reduced-Z3 attempts for n=256, 512, and 1024, followed by a bounded SLS attempt, did not produce verified witnesses; those three attempts are recorded as computational timeouts rather than fabricated as solutions.

## Complete counts

Only small instances were exhaustively enumerated. `raw` counts labelled solutions; `orbits` removes D_n duplicates.

| instance | N | raw | orbits | time |
|---|---:|---:|---:|---:|
| (3,2) | 9 | 480 | 80 | 0.7 s |
| (4,2) | 12 | 576 | 72 | 1.5 s |

In both cases raw = 2n * orbits; no nontrivial stabilizer occurred in the complete enumeration.

## Exact deductions and limits

Let T = N(N+1)/2 and mu = T/n = m(m+1)(N+1)/4.

1. **Necessary obstructions.** m=1 is impossible for n >= 3, because singleton columns cannot have pairwise differences at most one. If n is odd and m is 0 or 3 modulo 4, then N is even and the r=1 row-sum target is half-integral. These are mathematical parity obstructions; the grid confirms them with UNSAT.
2. **Row-mass limit.** The fraction of total label mass in row r is 2r/[m(m+1)]. The cumulative mass through r <= alpha*m tends to alpha^2, i.e. density 2*alpha d(alpha), independently of n.
3. **Column equidistribution.** Since column sums differ by at most one, relative spread <= 1/mu. This is O(1/n) at fixed m, and O(1/m^4) at fixed n.
4. **Variance invariant.** Writing f = mu - floor(mu), every solution has Var(S) = f(1-f), independent of the arrangement. It is zero when n divides T, and at most 1/4 otherwise.
5. **Even-n complement structure.** S_s + S_(s+n/2) = m(m+1)(N+1)/2 = 2*mu. The problem reduces to matching value pairs {i,N+1-i} with antipodal position pairs plus orientations.

![Column convergence](limit_convergence.png)

The tested range suggests the conjecture: G(n,m) is nonempty exactly when m >= 2 and (n is even or m is not 0 or 3 modulo 4). This remains a conjecture: timeout cells and the growth rate of the solution count require further work. Large-n witnesses demonstrate existence only; they do not estimate the number of solutions.
