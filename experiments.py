import sys
import time
from collections import Counter
from pathlib import Path

script_folder = Path(__file__).resolve().parent
if not (script_folder / "lab1_fixed.py").exists():
    current_folder = Path.cwd()
    if (current_folder / "lab1_fixed.py").exists():
        sys.path.insert(0, str(current_folder))

from lab1_fixed import count_naive, count_fastpow, count_iter, kappa_lab


def measure(function, *args, repeats=1):
    best = None
    for _ in range(repeats):
        start = time.perf_counter()
        function(*args)
        elapsed = time.perf_counter() - start
        if best is None or elapsed < best:
            best = elapsed
    return best


def draw_full_range():
    import matplotlib.pyplot as plt

    b_values = [100, 300, 1000, 3000, 10**4]
    times = {"count_naive": [], "count_fastpow": [], "count_iter": []}

    for b in b_values:
        repeats = 3 if b <= 1000 else 1
        times["count_naive"].append(measure(count_naive, 2, b, 1, repeats=repeats))
        times["count_fastpow"].append(measure(count_fastpow, 2, b, 1, repeats=repeats))
        times["count_iter"].append(measure(count_iter, 2, b, 1, repeats=repeats))

    for name in times:
        plt.loglog(b_values, times[name], label=name)

    plt.xlabel("b")
    plt.ylabel("Время, с")
    plt.title("Время работы при полном переборе")
    plt.legend()
    plt.savefig("fig_time_full.png", dpi=150)
    plt.close()


def make_counts(b):
    result = {}
    for a in range(b):
        counts = Counter()
        remainder = 1 % b
        for _ in range(b):
            counts[remainder] += 1
            remainder = (remainder * a) % b
        result[(a, b)] = counts
    return result


def draw_sensitivity_graphs():
    import matplotlib.pyplot as plt

    all_counts = {}
    histogram = Counter()

    for b in range(2, 51):
        all_counts.update(make_counts(b))
        for a in range(b):
            for c in range(b):
                histogram[all_counts[(a, b)].get(c, 0)] += 1
    all_counts.update(make_counts(51))

    def get_n(a, b, c):
        return all_counts[(a, b)].get(c, 0)

    plt.bar(list(histogram.keys()), list(histogram.values()))
    plt.yscale("log")
    plt.xlabel("N")
    plt.ylabel("Количество точек")
    plt.title("Распределение N при b ≤ 50")
    plt.savefig("fig_hist_N.png", dpi=150)
    plt.close()

    b_values = []
    changed_fractions = []
    for b in range(2, 51):
        changed = 0
        for a in range(b):
            for c in range(b):
                if kappa_lab((a, b, c), get_n) != 0:
                    changed += 1
        b_values.append(b)
        changed_fractions.append(changed / (b * b))

    plt.plot(b_values, changed_fractions)
    plt.xlabel("b")
    plt.ylabel("Доля точек с изменением N")
    plt.title("Доля изменяющихся точек")
    plt.savefig("fig_frac_dN.png", dpi=150)
    plt.close()


def main():
    draw_full_range()
    draw_sensitivity_graphs()


if __name__ == "__main__":
    main()
