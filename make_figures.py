"""Redraw Figures 1 and 2 of the paper from the simulations.

Requires: numpy, matplotlib.   Run: python make_figures.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from zeno_chanting_simulations import SEED, conviction, quantum, renewal

BLUE, ORANGE, GREEN, GREY = "#257de0", "#f47230", "#00b894", "#666666"
NS = [1, 2, 4, 8, 16, 32, 64]
OUT = Path(__file__).parent / "figures"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.3, "font.size": 9,
                     "axes.axisbelow": True, "legend.frameon": False})


def log_axis(ax, label):
    ax.set_xscale("log", base=2)
    ax.set_xticks(NS, [str(n) for n in NS])
    ax.set(xlabel=label, ylim=(-0.03, 1.09))


def figure1(rng):
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.5, 4))
    fine = np.arange(1, 65)
    exact = np.cos(np.pi / (2 * fine)) ** (2 * fine)
    short = (1 - (np.pi / (2 * fine[1:])) ** 2) ** fine[1:]
    a.plot(fine, exact, color=BLUE, lw=2, label="Exact")
    a.plot(NS, [quantum(N, rng=rng)[0] for N in NS], "o", color=BLUE, mec="w", ms=7,
           label="Simulated")
    a.plot(fine[1:], short, "--", color=GREY, label="Short-time formula")
    a.set_title("(a) Quantum two-level system", loc="left")
    a.set_ylabel("Probability of never leaving initial state")
    log_axis(a, "Number of measurements, N")
    a.legend(loc="lower right")
    for k, c, m, t in [(2, BLUE, "o", "k = 2: slow start (Zeno-like)"),
                       (1, ORANGE, "s", "k = 1: constant rate"),
                       (0.5, GREEN, "^", "k = 0.5: fast start (anti-Zeno)")]:
        b.plot(fine, 0.2 ** (fine ** (1.0 - k)), color=c, lw=2)
        b.plot(NS, [renewal(N, k, rng=rng)[0] for N in NS], m, color=c, mec="w",
               ms=7, label=t)
    b.set_title("(b) Opinion with resetting chants", loc="left")
    b.set_ylabel("Fraction keeping initial opinion")
    log_axis(b, "Number of chants, N")
    b.legend(loc="center right", bbox_to_anchor=(1, 0.55))
    fig.tight_layout()
    fig.savefig(OUT / "figure1.png", dpi=200)


def figure2(rng):
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(12, 4.6))
    a.plot(NS, [conviction(1, 0, N=N, rng=rng) for N in NS], "o-", color=BLUE,
           label="Affirm (reset)")
    a.plot(NS, [conviction(0, 1, N=N, rng=rng) for N in NS], "s-", color=ORANGE,
           label="Hear only (gain)")
    a.axhline(conviction(0, 0, rng=rng), ls="--", color=GREY, label="No slogan")
    a.set_title("(a) Affirming versus hearing", loc="left")
    a.set_ylabel("Fraction keeping initial opinion")
    log_axis(a, "Number of exposures, N")

    x = np.arange(3)
    for off, args, col, lab in [(-0.18, (1, 0), BLUE, "Affirm"),
                                (0.18, (0, 1), ORANGE, "Hear only")]:
        v = [conviction(*args, timing=t, rng=rng) for t in ("early", "even", "late")]
        b.bar_label(b.bar(x + off, v, 0.33, color=col, label=lab), fmt="%.2f")
    b.set_xticks(x, ["First 10%", "Even", "Last 10%"])
    b.set(xlabel="When the exposures fall (N = 16)", ylim=(-0.03, 1.09))
    b.set_title("(b) Timing of exposures", loc="left")

    mus = np.arange(1, 9.01, 0.5)
    for crowd, m, col, lab in [(False, "o-", BLUE, "Fixed strength"),
                               (True, "s-", ORANGE, "Weakens as members leave")]:
        c.plot(mus, [conviction(1, 0, mu=mu, crowd=crowd, rng=rng) for mu in mus],
               m, color=col, label=lab)
    c.set(xlabel="Contrary pressure, μ", ylim=(-0.03, 1.09))
    c.set_title("(c) Rising contrary pressure (N = 16)", loc="left")
    for ax in (a, b, c):
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16))
    fig.tight_layout()
    fig.savefig(OUT / "figure2.png", dpi=200)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    rng = np.random.default_rng(SEED)
    figure1(rng)
    figure2(rng)
    print("Saved figure1.png and figure2.png in", OUT)
