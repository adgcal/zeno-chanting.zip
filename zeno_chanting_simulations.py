"""Simulations for "A Zeno-like effect in collective chanting".

Reproduces the numerical results quoted in Section 3 (quantum system, renewal
model, conviction model). All opinion-model parameters are illustrative.
Requires: numpy.   Run: python zeno_chanting_simulations.py
"""
import numpy as np

SEED = 1


def quantum(N, systems=20_000, rng=None):
    """Two-level system, Omega*T = pi, N ideal projective measurements.
    Returns (simulated, exact, short-time formula)."""
    p = np.cos(np.pi / (2 * N)) ** 2
    alive = np.ones(systems, bool)
    for _ in range(N):
        alive &= rng.random(systems) < p
    return alive.mean(), p ** N, max(0.0, 1 - (np.pi / (2 * N)) ** 2) ** N


def renewal(N, k, S1=0.2, people=100_000, rng=None):
    """Survival exp[-(s/tau)^k] since the last chant; each chant restarts it."""
    p = S1 ** (N ** -float(k))          # survival over one interval T/N
    alive = np.ones(people, bool)
    for _ in range(N):
        alive &= rng.random(people) < p
    return alive.mean(), p ** N


def conviction(affirm, hear, N=16, timing="even", mu=1.5, sigma=0.5, r=0.5,
               b=0.3, crowd=False, people=20_000, steps=1024, rng=None):
    """dx = -mu dt + sigma dW, x(0) = 1; opinion is lost for good at x <= 0.

    Exposures close N equal intervals of the whole period (timing="even"),
    of its first tenth ("early") or of its last tenth ("late"). Affirming: x += r max(1 - x, 0), so only lost conviction is restored.
    Hearing: x += b ln[(n+1)/n].
    crowd=True multiplies r by the fraction still holding the opinion.
    """
    dt = 1.0 / steps
    start, length = {"even": (0, 1), "early": (0, 0.1), "late": (0.9, 0.1)}[timing]
    when = {round(steps * (start + length * (i + 1) / N)): i + 1 for i in range(N)}
    x, alive = np.ones(people), np.ones(people, bool)
    for s in range(1, steps + 1):
        x += -mu * dt + sigma * np.sqrt(dt) * rng.standard_normal(people)
        alive &= x > 0
        n = when.get(s)
        if n and affirm:
            x += r * (alive.mean() if crowd else 1.0) * np.maximum(1 - x, 0)
        if n and hear:
            x += b * np.log((n + 1) / n)
    return alive.mean()


if __name__ == "__main__":
    rng = np.random.default_rng(SEED)
    print("Quantum: N, simulated, exact, short-time formula")
    for N in (1, 2, 4, 8, 16, 32, 64):
        print(N, *(f"{v:.3f}" for v in quantum(N, rng=rng)))
    print("\nRenewal model at N = 64: k, simulated, exact")
    for k in (2, 1, 0.5):
        print(k, *(f"{v:.3f}" for v in renewal(64, k, rng=rng)))
    print("\nConviction model, N = 16: percentage keeping the opinion")
    for name, kw in [
        ("affirm, spread", dict(affirm=1, hear=0)),
        ("hear, spread", dict(affirm=0, hear=1)),
        ("no slogan", dict(affirm=0, hear=0)),
        ("affirm, early", dict(affirm=1, hear=0, timing="early")),
        ("hear, early", dict(affirm=0, hear=1, timing="early")),
        ("affirm + hear, early", dict(affirm=1, hear=1, timing="early")),
        ("affirm + hear, spread", dict(affirm=1, hear=1)),
        ("weak affirm r=0.1", dict(affirm=1, hear=0, r=0.1)),
        ("strong hear b=0.5", dict(affirm=0, hear=1, b=0.5)),
        ("fixed reset, mu=5.0", dict(affirm=1, hear=0, mu=5.0)),
        ("fixed reset, mu=5.5", dict(affirm=1, hear=0, mu=5.5)),
        ("crowd reset, mu=5.0", dict(affirm=1, hear=0, mu=5.0, crowd=True)),
        ("crowd reset, mu=5.5", dict(affirm=1, hear=0, mu=5.5, crowd=True)),
    ]:
        print(f"{name:24s}{100 * conviction(rng=rng, **kw):7.2f}")
