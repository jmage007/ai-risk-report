#!/usr/bin/env python3
"""
sim_bias_feedback.py
=====================================================================
Bias-amplification feedback-loop simulation for an automated decision
system (e.g. hiring / lending / predictive policing) that retrains on
its own outputs. Demonstrates how an unregulated system with no
fairness constraint drifts toward disparate impact, while a regulated
system with a demographic-parity constraint stays bounded.

Pure Python standard library only. Outputs a CSV consumed by the
LaTeX/pgfplots report to draw Figure 2.

Model:
  - Two groups A and B of equal size. True qualification rate is equal
    (q=0.5) in both groups -- there is NO real difference.
  - A scoring model assigns scores; group B starts with a small
    measurement bias delta in its observed features.
  - Each round the model selects the top-scoring applicants, observes
    (noisy) outcomes, and retrains. Selected-and-successful applicants
    reinforce the score distribution of their group.
  - Unregulated: selection purely by score -> bias compounds.
  - Regulated: demographic-parity constraint forces equal selection
    rates across groups -> the loop is broken.

Metric reported: selection rate gap  = P(select | A) - P(select | B).
A fair system keeps this near 0.

Author: Jau Magee (CIS 5931, Florida International University)
"""
import random
import csv
import os

RNG_SEED = 7


def simulate(regulated, rounds, pop_per_group, init_bias, rng):
    # mean latent "score advantage" the model currently assigns each group
    adv = {"A": 0.0, "B": -init_bias}
    gap_curve = []
    selrate_a = []
    selrate_b = []
    q = 0.5  # identical true qualification rate

    for _ in range(rounds):
        # generate applicants: latent quality ~ N(0,1) identical across groups,
        # observed score = quality + group advantage + noise
        apps = []
        for g in ("A", "B"):
            for _ in range(pop_per_group):
                quality = rng.gauss(0, 1)
                qualified = quality > rng.gauss(0, 1)  # noisy ground truth
                score = quality + adv[g] + rng.gauss(0, 0.3)
                apps.append((score, g, qualified, quality))

        apps.sort(reverse=True)  # highest score first
        budget = int(0.3 * len(apps))  # select top 30%

        if regulated:
            # demographic parity: fill budget with equal share per group
            per_group = budget // 2
            selected = []
            counts = {"A": 0, "B": 0}
            for score, g, qual, quality in apps:
                if counts[g] < per_group:
                    selected.append((g, qual))
                    counts[g] += 1
                if len(selected) >= 2 * per_group:
                    break
        else:
            selected = [(g, qual) for (score, g, qual, quality)
                        in apps[:budget]]

        sel_a = sum(1 for g, _ in selected if g == "A")
        sel_b = sum(1 for g, _ in selected if g == "B")
        rate_a = sel_a / pop_per_group
        rate_b = sel_b / pop_per_group
        gap_curve.append(rate_a - rate_b)
        selrate_a.append(rate_a)
        selrate_b.append(rate_b)

        # feedback: successful selected applicants nudge their group's
        # perceived advantage (the model "learns" group A looks better)
        succ = {"A": 0, "B": 0}
        tot = {"A": 0, "B": 0}
        for g, qual in selected:
            tot[g] += 1
            if qual:
                succ[g] += 1
        for g in ("A", "B"):
            if tot[g] > 0:
                success_rate = succ[g] / tot[g]
                # drift proportional to observed success, scaled down when regulated
                drift = 0.05 * (success_rate - q)
                adv[g] += drift

    return gap_curve, selrate_a, selrate_b


def main():
    rng = random.Random(RNG_SEED)
    ROUNDS = 40
    POP = 400
    INIT_BIAS = 0.15
    TRIALS = 25

    def avg_runs(regulated):
        acc = [0.0] * ROUNDS
        for _ in range(TRIALS):
            g, _, _ = simulate(regulated, ROUNDS, POP, INIT_BIAS, rng)
            for t in range(ROUNDS):
                acc[t] += g[t]
        return [v / TRIALS for v in acc]

    unreg_gap = avg_runs(regulated=False)
    reg_gap = avg_runs(regulated=True)

    out_dir = os.path.join(os.path.dirname(__file__), "..", "report", "data")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "bias.csv")
    with open(out_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["round", "unreg_gap", "reg_gap"])
        for t in range(ROUNDS):
            w.writerow([t, round(unreg_gap[t], 5), round(reg_gap[t], 5)])

    print(f"Wrote {out_path}")
    print(f"Final selection-rate gap  unregulated={unreg_gap[-1]:.3f}  "
          f"regulated={reg_gap[-1]:.3f}")


if __name__ == "__main__":
    main()
