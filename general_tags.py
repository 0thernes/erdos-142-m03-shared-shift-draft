"""Barycentric tag checks over F5, F7 and F11 (Python 3.9+, stdlib).

The slopes and their tags are related by a common affine map. The negative
control explains why an arbitrary reassignment of distinct tags is unsafe.
Only principal terms in the Fourier expansion are tested here.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import prod
import json


def check(ok, detail):
    if not ok:
        raise AssertionError(detail)


def kernel(p, S):
    """Find the complete nonzero moment kernel modulo independent signs.

    The rows are moments 0 through |S|-2. Eliminate their first |S|-1
    columns, then independently compare the result with barycentric weights.
    """
    n = len(S)
    rows = [[pow(t, j, p) for t in S] for j in range(n-1)]
    for i in range(n-1):
        k = next(j for j in range(i, n-1) if rows[j][i])
        rows[k], rows[i] = rows[i], rows[k]
        factor = pow(rows[i][i], -1, p)
        rows[i] = [factor*x % p for x in rows[i]]
        for j in range(n-1):
            if j != i:
                m = rows[j][i]
                rows[j] = [(x-m*y) % p for x, y in zip(rows[j], rows[i])]
    vector = tuple(-row[-1] % p for row in rows) + (1,)
    weights = tuple(pow(prod(t-u for u in S if u != t), -1, p) for t in S)
    check(tuple(v*weights[-1] % p for v in vector) == weights, ("kernel", p, S))
    check(sum(w*pow(t, n-1, p) for w, t in zip(weights, S)) % p == 1,
          ("normalization", p, S))
    # Each nonzero vector has every coordinate nonzero. It contributes iff
    # its coordinates match the available frequencies, up to sign at each site.
    signatures = Counter(tuple(min(a*x % p, -a*x % p) for x in vector)
                         for a in range(1, p))
    check(sum(signatures.values()) == p-1, "kernel size")
    return weights, signatures


def exercise(p):
    field = range(p)
    kernels = {}
    for length in range(3, p+1):
        for S in combinations(field, length):
            kernels[S] = kernel(p, S)
    lines = distinct = constants = positive = 0
    counts = {}
    for k in range(4, p+1):
        cases = 0
        shorter = list(combinations(field, k-1))
        # For each slope set, precompute the number of solutions for each
        # constant nonzero magnitude. This handles every tag of every T.
        forbidden = set()
        for S in shorter:
            patterns = kernels[S][1]
            for a in range(1, (p+1)//2):
                if patterns[(a,)*(k-1)]:
                    forbidden.add(a)

        for T in combinations(field, k):
            cases += 1
            weights, patterns = kernels[T]
            freq = [0]*p
            sign = [0]*p
            for t, w in zip(T, weights):
                freq[t] = min(w, p-w)
                sign[t] = -1 if k == p or t == T[0] else 1
            signed = automorphisms = 0
            for a, b in product(field, repeat=2):
                tags = tuple((a+b*t) % p for t in T)
                hits = patterns[tuple(freq[t] for t in tags)]
                auto = b != 0 and tuple(sorted(tags)) == T
                automorphisms += auto
                expected = auto or (b == 0 and k == p)
                check(hits == 2*expected, ("line", p, T, a, b, hits))
                if hits:
                    signed += hits * prod(sign[t] for t in tags)
                    positive += 1
                lines += 1
            actual = 1 + F(signed, (2**k)*p*p)
            predicted = 1 - (F(automorphisms, (2**(k-1))*p*p) if k < p
                             else F(1, 2**(p-1)))
            check(actual == predicted, ("principal coefficient", p, T, actual))

            # For distinct affine tags, the moment equations are unchanged
            # by normalizing the slopes to those tags (invertible triangular
            # change of the monomial basis). The image omits exactly one tag.
            for omitted in T:
                S = tuple(t for t in T if t != omitted)
                check(not kernels[S][1][tuple(freq[t] for t in S)],
                      ("distinct tags", p, T, omitted))
                distinct += 1
            check(all(freq[t] not in forbidden for t in T), ("constant", p, T))
            constants += k*len(shorter)
        counts[k] = cases
    return {"p": p, "sets_by_size": counts, "affine_lines": lines,
            "surviving_lines": positive, "short_distinct_images": distinct,
            "short_constant_cases": constants, "moment_matrices": len(kernels)}


def negative_control():
    p = 5
    weights, _ = kernel(p, (0, 1, 2, 3))
    slopes, tags, freq = (0, 1, 2), (1, 3, 2), (2, 1, 2)
    check((tags[0]-2*tags[1]+tags[2]) % p != 0, "tags must be nonaffine")
    check(all(x in (weights[t], -weights[t] % p) for t, x in zip(tags, freq)),
          "frequency availability")
    check(all(sum(w*t**j for w, t in zip(freq, slopes)) % p == 0 for j in range(2)),
          "nonaffine cancellation")
    return {"p": p, "slopes": slopes, "nonaffine_tags": tags, "frequencies": freq}


if __name__ == "__main__":
    print(json.dumps({"checks": [exercise(p) for p in (5, 7, 11)],
                      "negative_control": negative_control()},
                     sort_keys=True, separators=(",", ":")))
