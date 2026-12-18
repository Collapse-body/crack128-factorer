import os
import math

_ODD_SMALL_PRIMES = (
    3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41,
    43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
)
_SMALL_PRIMES_SET = frozenset((2,) + _ODD_SMALL_PRIMES)
_ODD_SMALL_PROD = math.prod(_ODD_SMALL_PRIMES)
_SMALL_LIMIT = 101 * 101

_MR_BASES_32 = (2, 7, 61)
_MR_BASES_64 = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
_MR_BASES_LARGE = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
_U64_LIMIT = 1 << 64


def _miller_rabin(n: int) -> bool:
    n_minus_1 = n - 1
    d = n_minus_1
    s = (d & -d).bit_length() - 1
    d >>= s

    if n < 4759123141:
        bases = _MR_BASES_32
    elif n < _U64_LIMIT:
        bases = _MR_BASES_64
    else:
        bases = _MR_BASES_LARGE

    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n_minus_1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n_minus_1:
                break
        else:
            return False
    return True


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n in _SMALL_PRIMES_SET:
        return True
    if (n & 1) == 0 or math.gcd(n, _ODD_SMALL_PROD) > 1:
        return False
    if n < _SMALL_LIMIT:
        return True
    return _miller_rabin(n)


def pollard(n: int) -> int:
    if (n & 1) == 0:
        return 2
    if n % 3 == 0:
        return 3
    gcd = math.gcd
    c = 1
    while True:
        y = (c + 1) % n
        r = 1
        q = 1
        g = 1
        m = 128
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                limit = m if m < r - k else r - k
                for _ in range(limit):
                    y = (y * y + c) % n
                    q = (q * (x - y)) % n
                g = gcd(q, n)
                k += limit
            r <<= 1
        if g == n:
            while True:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
                if g > 1:
                    break
        if g < n:
            return g
        c += 1


def _factor_rec(n: int, out: list) -> None:
    if n < _SMALL_LIMIT or _miller_rabin(n):
        out.append(n)
        return
    d = pollard(n)
    _factor_rec(d, out)
    _factor_rec(n // d, out)


def factor(n: int, out: list) -> None:
    if n <= 1:
        return
    if (n & 1) == 0:
        tz = (n & -n).bit_length() - 1
        out.extend([2] * tz)
        n >>= tz
    if n > 1:
        g = math.gcd(n, _ODD_SMALL_PROD)
        if g > 1:
            for p in _ODD_SMALL_PRIMES:
                if g == 1:
                    break
                if g % p == 0:
                    g //= p
                    while n % p == 0:
                        out.append(p)
                        n //= p
        if n > 1:
            _factor_rec(n, out)
def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    os.makedirs(out_dir, exist_ok=True)

    in_files = [f for f in os.listdir(in_dir) if f.endswith('.in')]
    if not in_files:
        raise FileNotFoundError(f'No .in file found in {in_dir}')

    in_file = in_files[0]
    in_path = os.path.join(in_dir, in_file)
    out_path = os.path.join(out_dir, in_file[:-3] + '.out')

    with open(in_path, 'r', encoding='utf-8') as f:
        tokens = f.read().split()

    if not tokens:
        with open(out_path, 'w', encoding='utf-8') as f:
            pass
        return

    n = int(tokens[0])
    cache = {}
    results = []

    for tok in tokens[1:n + 1]:
        x = int(tok)
        res = cache.get(x)
        if res is None:
            out = []
            factor(x, out)
            out.sort()
            res = ' '.join(map(str, out))
            cache[x] = res
        results.append(res)

    with open(out_path, 'w', encoding='utf-8') as f:
        if results:
            f.write('\n'.join(results) + '\n')


if __name__ == '__main__':
    main()
