#!/usr/bin/env python3
"""
sim_misinformation.py
=====================================================================
Independent-cascade style simulation of misinformation diffusion on a
synthetic social network, contrasting an UNREGULATED platform (no
fact-checking / no friction) against a REGULATED platform (content
provenance + rate limiting modelled as a reduced effective
transmission probability and a debunking recovery rate).

Pure Python standard library only (random, statistics, csv, math) so it
runs in any environment with no third-party dependencies. Outputs a CSV
that the LaTeX/pgfplots report consumes to draw Figure 1.

Model (discrete-time SIR-on-a-graph):
  - N agents on a Watts-Strogatz-like small-world ring graph.
  - A node is Susceptible (S), Infected/believes-and-spreads (I), or
    Recovered/debunked (R).
  - Each timestep an I node infects each S neighbour with probability
    beta; an I node recovers with probability gamma.
  - Regulation lowers effective beta (friction/provenance) and raises
    gamma (active debunking).

Author: Jau Magee (CIS 5931, Florida International University)
"""
import random
import csv
import math
import os

RNG_SEED = 42


def build_small_world(n, k, p, rng):
    """Watts-Strogatz small-world graph as an adjacency list.

    n nodes arranged on a ring, each joined to k nearest neighbours,
    then each edge rewired with probability p.
    """
    adj = [set() for _ in range(n)]
    half = k // 2
    for i in range(n):
        for j in range(1, half + 1):
            adj[i].add((i + j) % n)
            adj[i].add((i - j) % n)
    # Rewire
    for i in range(n):
        for j in list(adj[i]):
            if j > i and rng.random() < p:
                adj[i].discard(j)
                adj[j].discard(i)
                new = rng.randrange(n)
                while new == i or new in adj[i]:
                    new = rng.randrange(n)
                adj[i].add(new)
                adj[new].add(i)
    return [sorted(s) for s in adj]


def run_sir(adj, beta, gamma, seeds, steps, rng):
    """Return per-step count of nodes that currently believe (state I)
    and cumulative fraction ever infected."""
    n = len(adj)
    S, I, R = 0, 1, 2
    state = [S] * n
    for s in seeds:
        state[s] = I
    ever_infected = set(seeds)
    infected_curve = []
    cum_curve = []
    for _ in range(steps):
        new_state = state[:]
        for node in range(n):
            if state[node] == I:
                # try to infect susceptible neighbours
                for nb in adj[node]:
                    if state[nb] == S and rng.random() < beta:
                        new_state[nb] = I
                        ever_infected.add(nb)
                # recovery / debunking
                if rng.random() < gamma:
                    new_state[node] = R
        state = new_state
        infected_curve.append(sum(1 for x in state if x == I))
        cum_curve.append(len(ever_infected) / n)
    return infected_curve, cum_curve


def average_runs(n, k, p, beta, gamma, steps, trials, seed_count, rng):
    inf_acc = [0.0] * steps
    cum_acc = [0.0] * steps
    for _ in range(trials):
        adj = build_small_world(n, k, p, rng)
        seeds = rng.sample(range(n), seed_count)
        inf, cum = run_sir(adj, beta, gamma, seeds, steps, rng)
        for t in range(steps):
            inf_acc[t] += inf[t]
            cum_acc[t] += cum[t]
    inf_avg = [v / trials for v in inf_acc]
    cum_avg = [v / trials for v in cum_acc]
    return inf_avg, cum_avg


def main():
    rng = random.Random(RNG_SEED)
    N = 500
    K = 8
    P = 0.1
    STEPS = 40
    TRIALS = 30
    SEEDS = 3

    # Unregulated: high transmission, slow/absent debunking
    unreg_inf, unreg_cum = average_runs(
        N, K, P, beta=0.18, gamma=0.05, steps=STEPS,
        trials=TRIALS, seed_count=SEEDS, rng=rng)

    # Regulated: provenance + friction lowers beta, active debunking raises gamma
    reg_inf, reg_cum = average_runs(
        N, K, P, beta=0.07, gamma=0.20, steps=STEPS,
        trials=TRIALS, seed_count=SEEDS, rng=rng)

    out_dir = os.path.join(os.path.dirname(__file__), "..", "report", "data")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "misinformation.csv")
    with open(out_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t", "unreg_active_frac", "reg_active_frac",
                    "unreg_cum_frac", "reg_cum_frac"])
        for t in range(STEPS):
            w.writerow([t,
                        round(unreg_inf[t] / N, 5),
                        round(reg_inf[t] / N, 5),
                        round(unreg_cum[t], 5),
                        round(reg_cum[t], 5)])

    peak_unreg = max(unreg_inf) / N
    peak_reg = max(reg_inf) / N
    print(f"Wrote {out_path}")
    print(f"Peak active fraction  unregulated={peak_unreg:.3f}  "
          f"regulated={peak_reg:.3f}")
    print(f"Final cumulative reach unregulated={unreg_cum[-1]:.3f}  "
          f"regulated={reg_cum[-1]:.3f}")


if __name__ == "__main__":
    main()
