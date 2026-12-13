#!/usr/bin/env python3
"""
sweep_beta.py
=====================================================================
Parameter-sensitivity analysis for Model 1 (misinformation diffusion).
Sweeps the per-contact transmission probability beta and, for two
debunking rates gamma, records the FINAL cumulative fraction of the
network ever reached. This exposes the epidemic threshold: the value of
beta above which an idea reaches a macroscopic share of the network.
The resulting curve is the quantitative core of the report's argument
that a control is valuable precisely when it moves the system across
this threshold.

Reuses the graph + SIR routines from sim_misinformation.py so there is a
single source of truth for the model. Pure standard library.

Author: Jau Magee (CIS 5931, Florida International University)
"""
import os
import csv
import random

from sim_misinformation import build_small_world, run_sir

RNG_SEED = 101


def final_reach(n, k, p, beta, gamma, steps, trials, seed_count, rng):
    total = 0.0
    for _ in range(trials):
        adj = build_small_world(n, k, p, rng)
        seeds = rng.sample(range(n), seed_count)
        _, cum = run_sir(adj, beta, gamma, seeds, steps, rng)
        total += cum[-1]
    return total / trials


def main():
    rng = random.Random(RNG_SEED)
    N, K, P = 400, 8, 0.1
    STEPS, TRIALS, SEEDS = 40, 15, 3

    betas = [round(0.02 * i, 3) for i in range(1, 16)]  # 0.02 .. 0.30
    gamma_lo = 0.05   # weak / no debunking (unregulated)
    gamma_hi = 0.20   # active debunking (regulated)

    rows = []
    for b in betas:
        r_lo = final_reach(N, K, P, b, gamma_lo, STEPS, TRIALS, SEEDS, rng)
        r_hi = final_reach(N, K, P, b, gamma_hi, STEPS, TRIALS, SEEDS, rng)
        rows.append((b, r_lo, r_hi))

    out_dir = os.path.join(os.path.dirname(__file__), "..", "report", "data")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "sweep.csv")
    with open(out_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["beta", "reach_gamma_lo", "reach_gamma_hi"])
        for b, lo, hi in rows:
            w.writerow([b, round(lo, 5), round(hi, 5)])

    print(f"Wrote {out_path}")
    # crude threshold estimate: first beta where low-gamma reach exceeds 0.5
    thr = next((b for b, lo, hi in rows if lo > 0.5), None)
    print(f"Approx. epidemic threshold (gamma={gamma_lo}): beta ~ {thr}")
    print("beta  reach(lo)  reach(hi)")
    for b, lo, hi in rows:
        print(f"{b:.2f}   {lo:.3f}     {hi:.3f}")


if __name__ == "__main__":
    main()
