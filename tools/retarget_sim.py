#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 benxy031
"""Equilibrium of the Gapcoin per-block retarget under exponential block times.

Model (an assumption, stated): at difficulty d the expected block interval is
150 * e^(d - D0) seconds and intervals are exponential, because a gap of merit
>= d is e times rarer per unit of difficulty.  The retarget arithmetic is the
exact integer next_difficulty() of gapcoin_pow_check.py.

Run from any directory: python3 tools/retarget_sim.py
See https://benxy031.github.io/pow/#retarget for the derivation.
"""
import math, os, random, statistics, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gapcoin_pow_check as g   # tools/gapcoin_pow_check.py, same directory

D0 = 24 * g.TWO48
GAMMA = 0.5772156649015329

def e1(y, terms=60):
    s, term = 0.0, 1.0
    for k in range(1, terms):
        term *= -y / k
        s += term / k
    return -GAMMA - math.log(y) - s

def analytic(up=256, down=64):
    r = up / down
    lo, hi = 0.5, 2.0              # y = 150 / mean interval
    for _ in range(100):
        y = (lo + hi) / 2
        if (r - 1) * e1(y) > math.log(y) + GAMMA:
            lo = y
        else:
            hi = y
    return 150 / y

def simulate(n, burn, seed, integer_seconds=True):
    rnd = random.Random(seed)
    d, real, t_prev = D0, 0.0, 0
    gaps = []
    for i in range(burn + n):
        mean = 150.0 * math.exp((d - D0) / g.TWO48)
        real += rnd.expovariate(1.0 / mean)
        if integer_seconds:
            t = int(real)
            span = t - t_prev
            t_prev = t
            d = g.next_difficulty(d, max(span, 1))
        else:
            span = real - t_prev
            t_prev = real
            lt, la = math.log(150), math.log(span)
            step = (lt - la) / (256 if la <= lt else 64)
            d = max(int(d + max(-1, min(1, step)) * g.TWO48), g.MIN_DIFFICULTY)
        if i >= burn:
            gaps.append(span)
    return statistics.fmean(gaps), statistics.median(gaps)

print("analytic mean interval, 1/256 up 1/64 down: %.2f s" % analytic())
print("analytic mean interval, symmetric 1/256:    %.2f s" % (150 * math.exp(GAMMA)))
for integer_seconds in (False, True):
    for seed in (1, 2, 3):
        m, med = simulate(400000, 20000, seed, integer_seconds)
        print("simulated %-17s seed %d: mean %.2f s, median %.2f s"
              % ("integer seconds" if integer_seconds else "continuous time", seed, m, med))
