"""Small deterministic evidence checks. Nothing here confers release or problem standing."""
from fractions import Fraction
from math import gcd, isqrt

EDITION = "evidence-constraints/0.1.0"

def require(ok, why):
    if not ok:
        raise ValueError(why)

def integer(n, lo=0, hi=10**10):
    require(type(n) is int and lo <= n <= hi, "integer outside declared domain")
    return n

def series(values, maximum=4096):
    require(type(values) is list and 0 < len(values) <= maximum, "incomplete sequence")
    return values

def endpoint(values, ceiling, closed):
    """Validate a reported subset of positive even values. No assertion of exhaustiveness."""
    integer(ceiling, 2)
    require(type(closed) is bool, "missing endpoint rule")
    for n in series(values):
        require(integer(n, 2, ceiling if closed else ceiling - 1) % 2 == 0, "odd value")
    require(values == sorted(set(values)), "unordered or duplicate")
    return len(values)

def prime(n):
    integer(n, 2, 10**7)
    return all(n % d for d in range(2, isqrt(n)+1))

def good_reduction(p, a, b):
    """Only for short Weierstrass form over prime fields of characteristic >3."""
    integer(p, 5, 10**7)
    require(prime(p), "prime field required")
    integer(a, -10**9, 10**9)
    integer(b, -10**9, 10**9)
    require((4*a**3 + 27*b*b) % p != 0, "singular")
    return p

def offsets(mapping, size, end):
    integer(size, 1, 128)
    integer(end)
    require(type(mapping) is dict and set(mapping) == {str(k+1) for k in range(size)}, "prefix keys")
    xs = [integer(mapping[str(k+1)]) for k in range(size)]
    require(xs[0] == 0 and xs[-1] == end and xs == sorted(set(xs)), "prefix order")
    missing = {}
    for p in range(2, size+1):
        if prime(p):
            omitted = set(range(p)) - {n % p for n in xs}
            require(omitted, "all residues present")
            missing[p] = min(omitted)
    return missing

def prefix_error(xs, limit, low, high):
    integer(limit, 1, 1024)
    integer(low, 1, limit)
    integer(high, low, limit)
    series(xs, 128)
    require(low <= len(xs) <= high, "sample size")
    for n in xs:
        integer(n, 0, limit-1)
    require(xs == sorted(set(xs)) and xs[0] == 0, "unique, with origin")
    length = 2*limit + 1
    bins = [0] * length
    for a in xs:
        for b in xs:
            bins[a+b] += 1
    total = worst = 0
    for j, count in enumerate(bins, 1):
        total += count
        worst = max(worst, abs(total*length - j*len(xs)**2))
    return Fraction(worst, length), length

def sign_pair(n, expected_n, delta, density, digits):
    integer(n, 1)
    require(n == integer(expected_n, 1), "scope")
    integer(delta, -n, n)
    require((n + delta) % 2 == 0, "parity")
    ones = (n + delta)//2
    integer(digits, 0, 12)
    require(type(density) is Fraction and round(Fraction(ones, n), digits) == density, "density")
    return ones, n-ones, -delta

def first_positions(n, expected_n, mapping, mean, digits):
    integer(n, 1)
    require(n == integer(expected_n, 1), "scope")
    require(type(mapping) is dict and 0 < len(mapping) <= min(n, 4096), "positions")
    for key, value in mapping.items():
        require(type(key) is str and key.isascii() and key.isdecimal() and
                0 < len(key) <= 9 and str(int(key)) == key and int(key)>0, "symbol")
        integer(value, 1, n)
    require(mapping.get("1") == 1 and len(set(mapping.values())) == len(mapping), "collision or initial symbol")
    integer(digits, 0, 12)
    require(type(mean) is Fraction and mean >= 1, "displayed mean")
    # Only report a sum when the rounding cell fits at most one integer.
    require(n < 10**digits, "indeterminate sum")
    total = round(n*mean)
    require(round(Fraction(total, n), digits) == mean, "no compatible sum")
    minimum = sum(map(int, mapping)) + n-len(mapping)
    require(minimum <= total <= sum(map(int, mapping)) + (n-len(mapping))*max(map(int, mapping)), "sum outside symbol support")
    return total

def finite_word(word, length):
    """Check a supplied word only, using literal nonempty substitutions."""
    integer(length, 1, 64)
    require(type(word) is str and len(word) == length and set(word) <= {"0", "1"}, "binary word")
    for i in range(length):
        for width in range(3, (length-i-1)//2+1):
            block = word[i:i+width]
            if any(block[:a] == block[-a:] for a in range(1, (width-1)//2+1)):
                require(word.find(block, i+width+1) == -1, "forbidden occurrence")
    return length

def connected(vertices, edges):
    integer(vertices, 1, 128)
    require(type(edges) is list and len(edges) <= vertices*(vertices-1)//2, "simple edges")
    adj = [set() for _ in range(vertices)]
    for e in edges:
        require(type(e) is list and len(e) == 2, "edge ends")
        a, b = (integer(x, 0, vertices-1) for x in e)
        require(a < b and b not in adj[a], "repeat or ordering")
        adj[a].add(b)
        adj[b].add(a)
    seen, todo = {0}, [0]
    while todo:
        new = adj[todo.pop()] - seen
        todo.extend(new)
        seen.update(new)
    require(len(seen) == vertices, "disconnected")
    return vertices

def cyclic_maps(rank, invariant_factors, order):
    """Count maps to a cyclic target, given the invariant factors of the abelianization."""
    integer(rank, 0, 128)
    integer(order, 2, 10**6)
    require(type(invariant_factors) is list and len(invariant_factors) <= 128, "torsion list")
    count, previous = order**rank, 1
    for d in invariant_factors:
        require(integer(d, 2) % previous == 0, "noncanonical invariant factors")
        count *= gcd(order, d)
        previous = d
    return count

def equicorrelation(n, c):
    """Exact spectrum extrema and determinant of a constant off-diagonal control."""
    integer(n, 2, 32)
    require(type(c) is Fraction and Fraction(-1, n-1) <= c <= 1, "PSD range")
    a, b = 1-c, 1+(n-1)*c
    return min(a, b), max(a, b), a**(n-1)*b

def axis(times, sizes, regime, exponent):
    for seq in [series(times), series(sizes)]:
        for value in seq:
            integer(value, 1)
    require(len(times) == len(sizes) >= 2, "paired measurements")
    if exponent == "growth" and regime == "growth":
        fixed, varying = sizes, times
    elif exponent == "roughness" and regime == "saturated":
        fixed, varying = times, sizes
    else:
        raise ValueError("unsupported regime")
    require(len(set(fixed)) == 1 and varying == sorted(set(varying)), "wrong axis")
    return len(varying)

def split(epochs, evaluation, expected_epochs):
    """Fixed evaluation subset must be disjoint from every recorded training epoch."""
    def ids(rows):
        values = [integer(n) for n in series(rows)]
        require(len(values) == len(set(values)), "duplicate sample ID within list")
        return set(values)
    integer(expected_epochs, 1, 512)
    require(len(series(epochs, 512)) == expected_epochs, "missing epoch")
    test = ids(evaluation)
    for rows in epochs:
        require(not ids(rows).intersection(test), "prior exposure")
    return len(test)
