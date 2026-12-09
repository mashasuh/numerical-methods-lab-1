K = 500
def count_naive(a: int, b: int, c: int) -> int:
    cnt = 0
    for y in range(b):
        r = 1 % b                
        for _ in range(y):
            r = (r * a) % b
        if r == c:
            cnt += 1
    return cnt

def power_binary(a: int, y: int, b: int) -> int:
    result, base = 1 % b, a % b
    while y > 0:
        if y & 1:
            result = (result * base) % b
        base = (base * base) % b
        y >>= 1
    return result

def count_fastpow(a: int, b: int, c: int) -> int:
    return sum(1 for y in range(b) if pow(a, y, b) == c)

def count_fastpow_own(a: int, b: int, c: int) -> int:
    return sum(1 for y in range(b) if power_binary(a, y, b) == c)

def count_iter(a: int, b: int, c: int) -> int:
    cnt = 0
    r = 1 % b                     
    for _ in range(b):
        if r == c:
            cnt += 1
        r = (r * a) % b
    return cnt

def make_Y(b: int, k: int = K):
    return sorted({i * (b - 1) // (k - 1) for i in range(k)})

def count_sp_naive(a: int, b: int, c: int) -> int:
    cnt = 0
    for y in make_Y(b):
        r = 1 % b
        for _ in range(y):
            r = (r * a) % b
        if r == c:
            cnt += 1
    return cnt

def count_sp_fastpow(a: int, b: int, c: int) -> int:
    return sum(1 for y in make_Y(b) if pow(a, y, b) == c)

def count_sp_iter(a: int, b: int, c: int) -> int:
    ys = make_Y(b)
    targets = set(ys)
    cnt = 0
    r = 1 % b
    for y in range(b):
        if y in targets and r == c:
            cnt += 1
        r = (r * a) % b
    return cnt

INF = float("inf")

def perturbations(p):
    a, b, c = p
    out = []
    for d in (+1, -1):
        out.append(((a + d) % b, b, c))           
    for d in (+1, -1):
        out.append((a, b, (c + d) % b))           
    for d in (+1, -1):
        b2 = b + d
        if b2 >= 2:
            out.append((a % b2, b2, c % b2))      
    return out

def sensitivity(p, p2, model, regularized=True):
    n1, n2 = model(*p), model(*p2)
    den = max(abs(q2 - q1) / max(abs(q1), 1) for q1, q2 in zip(p, p2))
    if den == 0:
        return None
    dn = abs(n2 - n1)
    if regularized:
        num = dn / max(n1, 1)
    else:
        num = 0.0 if dn == 0 else (INF if n1 == 0 else dn / n1)
    return num / den

def kappa_lab(p, model, return_arg=False):
    best, arg = 0.0, None
    for p2 in perturbations(p):
        s = sensitivity(p, p2, model)
        if s is not None and s > best:
            best, arg = s, p2
    return (best, arg) if return_arg else best

if __name__ == "__main__":
    test_points = [(2, 7, 4), (2, 7, 3), (3, 11, 1), (0, 7, 0), (0, 7, 1)]
    print("Проверка алгоритмов полной модели:")
    for a, b, c in test_points:
        n_naive = count_naive(a, b, c)
        n_fast = count_fastpow(a, b, c)
        n_iter = count_iter(a, b, c)
        print(f"(a={a}, b={b}, c={c}): naive={n_naive}, fastpow={n_fast}, iter={n_iter}")
        if not (n_naive == n_fast == n_iter):
            raise AssertionError("Алгоритмы полной модели дали разные результаты")
    print("\nПроверка разреженной модели:")
    for a, b, c in [(2, 7, 4), (3, 11, 1), (0, 7, 0)]:
        n_naive = count_sp_naive(a, b, c)
        n_fast = count_sp_fastpow(a, b, c)
        n_iter = count_sp_iter(a, b, c)
        print(f"(a={a}, b={b}, c={c}): sparse_naive={n_naive}, sparse_fastpow={n_fast}, sparse_iter={n_iter}")
        if not (n_naive == n_fast == n_iter):
            raise AssertionError("Алгоритмы разреженной модели дали разные результаты")
    print("\nВсе быстрые проверки пройдены.")
