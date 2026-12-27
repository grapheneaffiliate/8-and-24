"""Independent rational check of the manuscript witnesses and four base ranks."""
from fractions import Fraction as F
from functools import cache
from itertools import product
from pathlib import Path
import json
import re


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def convolution(x, y):
    return tuple(sum(x[i]*y[j-i] for i in range(j+1)) for j in range(len(x)))


@cache
def coefficients(a, b, c, length):
    """E2^a E4^b E6^c, through degree length, by direct divisor sums."""
    result = (1,) + (0,) * length
    for exponent, power, scale in ((a, 1, -24), (b, 3, 240), (c, 5, -504)):
        series = (1,) + tuple(
            scale * sum(t**power for t in range(1, n+1) if n % t == 0)
            for n in range(1, length+1)
        )
        for _ in range(exponent):
            result = convolution(result, series)
    return result


def monomials(weight):
    return [(b, c) for b in range(weight//4+1) for c in range(weight//6+1)
            if 4*b+6*c == weight]


def matrix(k, length):
    rows = []
    for a in range(3):
        for b, c in monomials(k+2-2*a):
            values = coefficients(a, b, c, length)
            derivatives = tuple(
                6*a*x for x in coefficients(max(0, a-1), b, c, length)[:length]
            )
            rows.append(values + derivatives)
    return rows


def rank(rows):
    a = [list(map(F, row)) for row in rows]
    i = 0
    for j in range(len(a[0])):
        r = next((u for u in range(i, len(a)) if a[u][j]), None)
        if r is None:
            continue
        a[i], a[r] = a[r], a[i]
        for u in range(i+1, len(a)):
            multiplier = a[u][j] / a[i][j]
            a[u] = [x - multiplier*y for x, y in zip(a[u], a[i], strict=True)]
        i += 1
    return i


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def solution(d, length, u, v, x, y, p):
    check(d > 0 and d % 8 == 0 and 0 < length <= d//24 + 1, "range")
    # These two cases use integer exponents. (1-i)^4=-4 and ((1-i)/2)^4=-1/4.
    check(u != 0 and (-4)**(d//8)*u == v and F(-1, 4)**(d//8)*v == u, "phase")
    check(len(x) == len(y) == length and len(p) == length+1 and y[0] == 1, "shape")
    k = d//2
    diff = [a-b for a, b in zip(x, y, strict=True)]
    n = lambda seq: [i*q for i, q in enumerate(seq)]
    for b, c in monomials(k):
        g = coefficients(0, b, c, length)
        check(dot(g[:-1], diff) == 0, "first")
        check(2*dot(g, n(p)) + k*dot(g[:-1], y) == 0, "second")
    for left, right in product(monomials(k+2), repeat=2):
        check(dot(coefficients(0, *left, length), p) ==
              dot(coefficients(0, *right, length), p), "third")
    for b, c in monomials(k-2):
        g = coefficients(0, b, c, length)
        h = coefficients(1, b, c, length)
        check(dot(g, n(n(p))) + (k-1)*dot(g[:-1], n(y)) +
              F((k-1)*(k-2), 24)*dot(h[:-1], diff) == 0, "fourth")
    # In the original equations p[0] is free. Check the specific representative
    # reported in the paper, which also annihilates all reduced rows.
    for row in matrix(k, length):
        check(dot(row, tuple(p)+tuple(y)) == 0, "representative")


def reject(func, *args):
    try:
        func(*args)
    except ValueError:
        return
    raise RuntimeError("Invalid witness accepted")


def determinant(rows):
    if not rows:
        return 1
    return sum((-1)**j * x * determinant([row[:j]+row[j+1:] for row in rows[1:]])
               for j, x in enumerate(rows[0]))


MINORS = {(8, 1): 10368, (16, 2): -55725627801600,
          (24, 3): 146075456736230676095198822400, (12, 1): -10368}


def full_rank(k, length, rows):
    n = 2*length+1
    check(len(rows) >= n and all(len(r) == n for r in rows), "dimensions")
    check(determinant(rows[:n]) == MINORS[k, length] != 0, "leading minor")
    check(rank(rows) == 2*length+1, "rank")



# Sparse integer polynomials in X=E2, Y=E4, Z=E6. Check the
# commutator identity on the algebra generators by the product rule.
def derivative(poly, i):
    out = {}
    for power, value in poly.items():
        if power[i]:
            q = list(power)
            q[i] -= 1
            out[tuple(q)] = value*power[i]
    return out


def add(*parts):
    result = {}
    for p in parts:
        for m, c in p.items():
            result[m] = result.get(m, 0) + c
    return {m: c for m, c in result.items() if c}


def mul(a, b):
    return add(*({tuple(i+j for i, j in zip(m, n, strict=True)): x*y}
                 for m, x in a.items() for n, y in b.items()))


RAMANUJAN = ({(2, 0, 0): 1, (0, 1, 0): -1},
             {(1, 1, 0): 4, (0, 0, 1): -4},
             {(1, 0, 1): 6, (0, 2, 0): -6})


def commutator(generators):
    def delta(p):
        return add(*(mul(derivative(p, i), generators[i]) for i in range(3)))

    for i, weight in enumerate((2, 4, 6)):
        m = tuple(int(i == j) for j in range(3))
        p = {m: 1}
        result = add(derivative(delta(p), 0),
                     mul({(0, 0, 0): -1}, delta(derivative(p, 0))))
        check(result == {m: weight}, "commutator")

def main():
    commutator(RAMANUJAN)
    for i in range(3):
        changed = list(RAMANUJAN)
        m = next(iter(changed[i]))
        changed[i] = add(changed[i], {m: 1})
        reject(commutator, changed)
    print("PASS commutator on the three generators, REJECT three coefficient changes")
    raw = json.loads(Path(__file__).with_name("witnesses.json").read_bytes())
    check(sorted(raw) == ["24", "8"], "witness list")
    count = 0
    for d, length in ((8, 1), (24, 2)):
        src = raw[str(d)]
        check(len(src) == 5 and all(type(row) is list and
              all(type(s) is str and re.fullmatch(r"-?\d+(?:/[1-9]\d*)?", s) for s in row)
              for row in src), "witness format")
        data = [list(map(F, row)) for row in src]

        def run(rows):
            (u,), (v,), x, y, p = rows
            solution(d, length, u, v, x, y, p)

        run(data)
        print("PASS exact solution", d, length, flush=True)
        for j, row in enumerate(data):
            for i in range(len(row)):
                altered = [r[:] for r in data]
                altered[j][i] += F(1, 1000003)
                reject(run, altered)
                count += 1
    print("REJECT", count, "single-entry mutations, including the selected P(0)")
    for k, length in ((8, 1), (16, 2), (24, 3), (12, 1)):
        rows = matrix(k, length)
        full_rank(k, length, rows)
        reject(full_rank, k, length, [r[:-1]+(0,) for r in rows])
        print("PASS weight", k, "length", length, "rank", 2*length+1,
              "minor", MINORS[k, length], "REJECT erased column")
    check(coefficients(0, 2, 0, 1) == (1, 480) and
          coefficients(0, 0, 1, 1) == (1, -504), "dimension 16 constants")
    check(F(-8, 2*480) == F(-1, 120) and -504*F(-1, 120) != 0, "conflict")
    print("PASS incompatible equations in dimension 16")


if __name__ == "__main__":
    main()
