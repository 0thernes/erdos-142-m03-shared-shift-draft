"""Exact finite checks for tag frequencies and paired grids, Python 3.9+.

Use Fourier coefficients of 2*f, so all expansion coefficients are integers.
The small trace example includes all phase terms, even those with nonzero
polynomial phase. These finite checks do not prove an asymptotic estimate.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import prod
import json


def check(ok, detail):
    if not ok:
        raise AssertionError(detail)


def spectrum(t, p):
    if t >= 4:
        return ((0, 2),)
    k = 1 if t in (0, 3) else 3
    c = -1 if t == 3 else 1
    return ((0, 2), (k, c), (-k % p, c))


def surviving(tags, slopes, relation, p):
    """Compare direct cancellation against the proposed one-dimensional kernel."""
    degree = len(slopes)-2
    actual = {}
    for terms in product(*(spectrum(t, p) for t in tags)):
        freq, coeff = zip(*terms)
        if any(freq) and all(sum(x*s**j for x, s in zip(freq, slopes)) % p == 0
                             for j in range(degree+1)):
            actual[freq] = prod(coeff)
    expected = {}
    rows = [dict(spectrum(t, p)) for t in tags]
    for g in range(1, p):
        freq = tuple(g*a % p for a in relation)
        weight = prod(row.get(x, 0) for row, x in zip(rows, freq))
        if weight:
            expected[freq] = weight
    check(actual == expected, (p, tags, slopes, actual, expected))
    return actual


def tag_test(p):
    # Successive tags on four sites have step b, including zero.
    four = {}
    for a, b in product(range(p), repeat=2):
        tags = tuple((a+j*b) % p for j in range(4))
        hits = surviving(tags, (0, 1, 2, 3), (1, -3, 3, -1), p)
        if hits:
            check(sorted(hits.values()) == [-1, -1], ("sign", p, tags))
            four[tags] = sum(hits.values())
    expected = {(0, 1, 2, 3), (3, 2, 1, 0)}
    if p == 5:
        expected.update({(1, 3, 0, 2), (2, 0, 3, 1)})
    check(set(four) == expected, ("four sites", p, four))
    principal = 1 + F(sum(four.values()), 16*p*p)

    # Normalize arbitrary distinct slopes to 0,1,u. Every nontrivial
    # relation has all entries nonzero, so an inactive tag rules it out.
    # Count unrestricted triples separately from genuine affine tags.
    free = affine = 0
    for u in range(2, p):
        for tags in product(range(4), repeat=3):
            hits = surviving(tags, (0, 1, u), (u-1, -u, 1), p)
            if u == 2:
                free += len(hits)
            a, b, c = tags
            if (a+u*(b-a)-c) % p == 0:
                affine += len(hits)
    check(affine == 0, ("affine triple survived", p))
    check((free > 0) == (p in (5, 7)), ("unrestricted triple", p))
    return {"p": p, "T4_principal": str(principal), "T4_tag_lines": len(four),
            "T3_unrestricted_terms_step_1": free, "T3_affine_terms_all_slopes": affine}


# F_25=F_5[w]/(w^2-2), Tr((x+y*w)^2)=2*x^2+4*y^2.
K = range(5)
points = tuple(product(K, repeat=2))
V = (1, 2)


def real_product(x, y):
    # tau=z+z^(-1), z a primitive fifth root, tau^2=1-tau.
    a, b = x
    c, d = y
    return (a*c+b*d, a*d+b*c-b*d)


def twice_f(t, Q):
    if t >= 4:
        return (2, 0)
    sign = -1 if t == 3 else 1
    e = (Q if t in (0, 3) else 3*Q) % 5
    if e == 0:
        return (2+2*sign, 0)
    if e in (1, 4):
        return (2, sign)
    return (2-sign, -sign)


def direct(tags, sites):
    a = b = 0
    for x, y in product(points, repeat=2):
        value = (1, 0)
        for t, (j, side) in zip(tags, sites):
            z0 = x[0]+j*y[0]+side*V[0]
            z1 = x[1]+j*y[1]+side*V[1]
            value = real_product(value, twice_f(t, 2*z0*z0+4*z1*z1))
        a += value[0]
        b += value[1]
    return a, b


@lru_cache(None)
def phase_histogram(freq, sites, axis):
    # Factor the character sum over the two independent coordinates.
    hist = [0]*5
    for x, y in points:
        phase = sum(f*(x+j*y+side*V[axis])**2 for f, (j, side) in zip(freq, sites))
        hist[((2, 4)[axis]*phase) % 5] += 1
    return hist


def expanded(tags, sites):
    counts = [0]*5
    for terms in product(*(spectrum(t, 5) for t in tags)):
        freq, coeff = zip(*terms)
        weight = prod(coeff)
        left = phase_histogram(freq, sites, 0)
        right = phase_histogram(freq, sites, 1)
        for i, n in enumerate(left):
            for j, m in enumerate(right):
                counts[(i+j) % 5] += n*m*weight
    check(counts[1] == counts[4] and counts[2] == counts[3], "nonreal phase sum")
    return counts[0]-counts[2], counts[1]-counts[2]


def block(sites, shift):
    a = b = 0
    for start, step in points:
        tags = tuple((start+j*step+side*shift) % 5 for j, side in sites)
        value = direct(tags, sites)
        check(value == expanded(tags, sites), ("trace block", sites, tags))
        a += value[0]
        b += value[1]
    denominator = 5**6 * 2**len(sites)
    return [str(F(a, denominator)), str(F(b, denominator))]


def block_tests():
    out = {"T4": block(tuple((j, 0) for j in range(4)), 0)}
    for u in (2, 3):
        sites = tuple(product((0, 1, u), (0, 1)))
        for shift in (0, 1):
            out["parallel_01%d_tagshift%d" % (u, shift)] = block(sites, shift)
    return out


def paired_grids():
    """Both roots use the same cell mask. Include every subset and mask at q=2."""
    axes = [(i+k, i+l, j+k, j+l) for i, j, k, l in product(K, repeat=4)]
    for A in range(32):
        mu = [(A >> x) & 1 for x in K]  # Raw indicators, also valid for A empty.
        left = [0]*16
        right = [0]*16
        pairs = [[mu[x]*mu[(x+h) % 5] for x in K] for h in K]
        for cells in axes:
            roots = [sum(mu[(x+t) % 5] << i for i, t in enumerate(cells)) for x in K]
            for r, s in product(roots, repeat=2):
                left[r & s] += 1
            for row in pairs:
                right[sum(row[t % 5] << i for i, t in enumerate(cells))] += 1
        for mask in range(16):
            full = sum(left[m] for m in range(16) if m & mask == mask)
            reduced = sum(right[m] for m in range(16) if m & mask == mask)
            check(full == 5*reduced, ("paired mask", A, mask))
    return {"p": 5, "q": 2, "subsets": 32, "mask_checks": 32*16}


if __name__ == "__main__":
    report = {"tags": [tag_test(p) for p in (5, 7, 11, 13, 17, 19, 23, 29, 31, 37)],
              "trace_F25_basis_1_z_plus_z_inverse": block_tests(),
              "paired_grids": paired_grids()}
    print(json.dumps(report, sort_keys=True, separators=(",", ":")))
