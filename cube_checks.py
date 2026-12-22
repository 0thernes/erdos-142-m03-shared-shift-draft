"""Exact nonlinear coefficient ranks over small prime fields, Python 3.9+.

All admissible shift subsets use Gaussian elimination on the two matrix
factors. Selected cases also use the complete sparse coefficient matrix
with entries computed by polynomial multiplication. These finite tests
address the coefficient claim only.
"""
from functools import lru_cache
from itertools import combinations
from math import comb, factorial, prod
import json


def check(ok, detail):
    if not ok:
        raise AssertionError(detail)


def rank(rows, p):
    """Sparse Gaussian elimination over F_p. Keys are column indices."""
    pivots = {}
    for raw in rows:
        row = {k: x % p for k, x in raw.items() if x % p}
        while row:
            j = min(row)
            a = row[j]
            if j not in pivots:
                inv = pow(a, -1, p)
                pivots[j] = {k: b*inv % p for k, b in row.items()}
                break
            for k, b in pivots[j].items():
                x = (row.get(k, 0)-a*b) % p
                if x:
                    row[k] = x
                else:
                    row.pop(k, None)
    return len(pivots)


@lru_cache(None)
def supersets(r):
    return tuple(tuple(w for w in range(1 << r) if w & S == S)
                 for S in range(1 << r))


@lru_cache(None)
def coefficient(p, d, h, j, m):
    # Coefficient of x^(d-j-m) times a fixed squarefree y product of
    # size m, when its support is contained in the active vertex.
    if min(j, m) < 0 or j+m > d:
        return 0
    if d == 0:
        return 1
    return (coefficient(p, d-1, h, j, m)
            + h*coefficient(p, d-1, h, j-1, m)
            + m*coefficient(p, d-1, h, j, m-1)) % p


def matrix(p, d, H, r, all_degrees=False):
    # Column (w,l) has index len(H)*w+l. Rows are indexed by (S,j).
    for S, vertices in enumerate(supersets(r)):
        m = bin(S).count("1")
        stop = d-max(2, m)+1 if all_degrees else len(H)
        for j in range(stop):
            values = [coefficient(p, d, h, j, m) for h in H]
            yield {len(H)*w+i: a for w in vertices for i, a in enumerate(values) if a}


def sharpness(p, d, H, r):
    # At one extra cube direction the alternating vertex weights times
    # reciprocal differences give a nonzero null vector. Larger y powers
    # with the same support and degree yield proportional rows on {0,1}^r.
    s = len(H)
    weights = [pow(prod(h-t for t in H if t != h), -1, p) for h in H]
    vector = [(-1)**bin(w).count("1")*a for w in range(1 << r) for a in weights]
    rows = list(matrix(p, d, H, r, all_degrees=True))
    check(all(sum(a*vector[i] for i, a in row.items()) % p == 0 for row in rows),
          ("alternating null vector", p, d, H, r))
    check(rank(rows, p) == len(vector)-1, ("one extra direction", p, d, H, r))


def powers(p):
    # Columns (x+t y)^e on all slope subsets up through the first
    # overdetermined size e+2. The powers span at most e+1 dimensions.
    count = 0
    for e in range(2, p-1):
        for size in range(1, e+3):
            for T in combinations(range(p), size):
                rows = ({i: comb(e, j)*pow(t, j, p) for i, t in enumerate(T)}
                        for j in range(e+1))
                check(rank(rows, p) == min(size, e+1), ("powers", p, e, T))
                count += 1
    return count


def exercise(p):
    factored = direct = repeated = extra = largest = 0
    for d in range(2, p-1):
        for s in range(1, d):
            r = d-s+1
            width = s*(1 << r)
            # Entries factor as a nonzero row scalar times a shift
            # Vandermonde entry and the Boolean inclusion indicator.
            for j in range(s):
                for m in range(r+1):
                    check(d-j >= 2 and d-j >= m, "degree range")
                    scalar = factorial(d)//(factorial(j)*factorial(d-j-m))
                    check(scalar % p != 0, "zero scalar")
                    for h in range(p):
                        check(coefficient(p, d, h, j, m) == scalar*pow(h, j, p) % p,
                              ("coefficient", p, d, h, j, m))
            boolean = rank(({w: 1 for w in ws} for ws in supersets(r)), p)
            check(boolean == 1 << r, ("Boolean inclusion", p, r))
            for H in combinations(range(p), s):
                V = ({i: pow(h, j, p) for i, h in enumerate(H)} for j in range(s))
                check(boolean*rank(V, p) == width, ("factor ranks", p, d, H))
                factored += 1
                if p <= 7 or width <= 24 or H == tuple(range(s)):
                    check(rank(matrix(p, d, H, r), p) == width, ("direct", p, d, H))
                    direct += 1
                    largest = max(largest, width)

            H = tuple(range(s))
            if s > 1:
                duplicate = H[:-1] + (H[0],)
                check(rank(matrix(p, d, duplicate, r), p) == width-(1 << r),
                      ("duplicate shift", p, d, duplicate))
                repeated += 1
            if width <= 64:
                sharpness(p, d, H, r+1)
                extra += 1
    return {"p": p, "all_shift_subsets": factored, "direct_ranks": direct,
            "largest_direct_width": largest, "duplicate_controls": repeated,
            "extra_direction_controls": extra, "slope_power_ranks": powers(p)}


if __name__ == "__main__":
    print(json.dumps({"cases": [exercise(p) for p in (5, 7, 11)]},
                     sort_keys=True, separators=(",", ":")))
