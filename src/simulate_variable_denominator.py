"""Hypothetical scenario-level simulation: variable original-failure denominators.

Does not use public source responses, labels or real ratings. Coverage conditional
on a nondegenerate interval and unconditional coverage both reported. Target is
ratio E[failures with net]/E[failures], not unweighted scenario-mean share.
"""
import math, random
from analyze import ratio_ci


def logistic(x):
    return 1 / (1 + math.exp(-x))


def main():
    rng = random.Random(20261224)
    print('scenarios,mean_failure_parameter,net_parameter,correlation_direction,target,coverage_all,coverage_estimable,median_width,not_estimable')
    for g in (7, 24):
        for f0 in (0.25, 0.6, 0.9):
            for p0 in (0.1, 0.3, 0.5):
                for direction in (-1, 1):
                    fl, pl = [math.log(p / (1 - p)) for p in (f0, p0)]
                    zs = [-6 + 12 * i / 2000 for i in range(2001)]
                    weights = [math.exp(-z*z/2) for z in zs]
                    target = sum(w*logistic(fl+z)*logistic(pl+direction*z) for w,z in zip(weights,zs))/sum(w*logistic(fl+z) for w,z in zip(weights,zs))
                    runs, covered, widths = 2000, 0, []
                    for _ in range(runs):
                        nums, dens = [], []
                        for _ in range(g):
                            z = rng.gauss(0, 1)
                            n = sum(rng.random() < logistic(fl+z) for _ in range(12))
                            x = sum(rng.random() < logistic(pl+direction*z) for _ in range(n))
                            nums.append(x); dens.append(n)
                        ci = ratio_ci(nums, dens)['ci95']
                        if ci is not None:
                            covered += ci[0] <= target <= ci[1]
                            widths.append(ci[1]-ci[0])
                    widths.sort(); n = len(widths)
                    print(f'{g},{f0},{p0},{direction},{target:.3f},{covered/runs:.3f},{covered/n:.3f},{widths[n//2]:.3f},{1-n/runs:.3f}')


if __name__ == '__main__':
    main()
