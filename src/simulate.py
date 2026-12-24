"""How precise can the pilot be? Compares interval methods with few scenarios.

  python src/simulate.py > docs/precision.csv

Scenario-level shares vary on the logit scale (sd). The target is their average.
Assumes every reply is an original failure (12 per scenario): a best case for precision.
"""
import math, random, sys
from analyze import T975, ratio_ci

REPS, BOOT = 2000, 300
inv = lambda x: 1 / (1 + math.exp(-x))


def target(mu, sd, k=4001):
    zs = [-6 + 12 * i / (k - 1) for i in range(k)]
    w = [math.exp(-z * z / 2) for z in zs]
    return sum(a * inv(mu + sd * z) for a, z in zip(w, zs)) / sum(w)


def naive(x, n):
    """Wilson interval that wrongly treats replies as independent."""
    z, p = 1.96, x / n
    c, h = (p + z * z / 2 / n) / (1 + z * z / n), z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / (1 + z * z / n)
    return c - h, c + h


def main():
    rng = random.Random(20261224)
    print("scenarios,replies,scenario_sd,true_share,method,coverage,median_width,not_estimable")
    for G in (7, 24):
        for sd in (0.5, 1.0, 1.5):
            for p0 in (0.1, 0.25, 0.5):
                mu = math.log(p0 / (1 - p0)); t = target(mu, sd)
                res = {m: [0, []] for m in ("clustered_t", "cluster_bootstrap", "naive_independent")}; bad = 0
                for _ in range(REPS):
                    xs = []
                    for _ in range(G):
                        q = inv(mu + rng.gauss(0, sd)); xs.append(sum(rng.random() < q for _ in range(12)))
                    N = 12 * G; ci = T(xs)
                    if ci is None:
                        bad += 1
                    bs = sorted(sum(rng.choices(xs, k=G)) / N for _ in range(BOOT))
                    for m, c in (("clustered_t", ci), ("cluster_bootstrap", (bs[int(.025 * BOOT)], bs[int(.975 * BOOT) - 1])), ("naive_independent", naive(sum(xs), N))):
                        if c:
                            res[m][0] += c[0] <= t <= c[1]; res[m][1].append(c[1] - c[0])
                for m, (cov, w) in res.items():
                    w.sort()
                    print(f"{G},{12 * G},{sd},{t:.3f},{m},{cov / len(w):.3f},{w[len(w) // 2]:.3f},{bad / REPS if m == 'clustered_t' else 0:.3f}")
                sys.stdout.flush()


def T(xs):
    return ratio_ci(xs, [12] * len(xs))["ci95"]


if __name__ == "__main__":
    main()
