"""
Quantum Zeno ("watched pot") effect for a driven two-level atom.

The atom starts in |0>. A drive with Rabi frequency Omega rotates it toward |1>.
Over total time T with Omega*T = pi, an unwatched atom ends fully in |1>.
We interrupt the evolution with N equally spaced projective measurements
and see how the probability of finding it still in |0> grows with N.

Requires: numpy, matplotlib
"""
import numpy as np
import matplotlib.pyplot as plt

# ---------- physics ----------
OMEGA = np.pi          # Rabi frequency (hbar = 1), chosen so Omega*T = pi
T = 1.0                # total time
SX = np.array([[0, 1], [1, 0]], dtype=complex)   # Pauli X
H = 0.5 * OMEGA * SX                              # drive Hamiltonian

def U(dt):
    """Exact time-evolution operator exp(-i H dt) for H = (Omega/2) sigma_x."""
    th = 0.5 * OMEGA * dt
    return np.cos(th) * np.eye(2) - 1j * np.sin(th) * SX

KET0 = np.array([1, 0], dtype=complex)
P0 = np.outer(KET0, KET0.conj())                  # projector onto |0>


def ensemble_curve(N, steps=400):
    """Survival probability P(t) when N measurements are made in [0, T].

    Between measurements the state evolves unitarily; at each measurement
    the surviving amplitude is projected back onto |0> (wavefunction collapse).
    Returns times and the probability that every measurement so far found |0>.
    """
    tau = T / N
    times = np.linspace(0, T, steps + 1)
    probs = []
    for t in times:
        k = min(int(t / tau + 1e-9), N)          # measurements already done
        psi = KET0.copy()
        for _ in range(k):                        # k evolve-then-project cycles
            psi = P0 @ (U(tau) @ psi)             # unnormalised: norm^2 = survival
        psi = U(t - k * tau) @ psi                # evolve the remaining time
        probs.append(abs(psi[0]) ** 2)
    return times, np.array(probs)


def monte_carlo(N, atoms=1000, rng=None):
    """Simulate individual atoms with random (Born-rule) measurement outcomes."""
    rng = rng or np.random.default_rng()
    alive = np.ones(atoms, dtype=bool)            # still found in |0>
    frac = [1.0]
    for _ in range(N):
        psi = U(T / N) @ KET0                     # fresh |0> after each collapse
        p_stay = abs(psi[0]) ** 2
        alive &= rng.random(atoms) < p_stay       # collapse each atom randomly
        frac.append(alive.mean())
    return np.linspace(0, T, N + 1), np.array(frac)


def theory(N):
    """Closed form: P_survive = cos^(2N)(pi / 2N)."""
    return np.cos(np.pi / (2 * N)) ** (2 * N)


# ---------- run ----------
if __name__ == "__main__":
    print(f"{'N':>5} {'theory':>8} {'Monte Carlo':>12}")
    rng = np.random.default_rng(42)
    for N in [1, 2, 5, 10, 20, 50, 100]:
        _, mc = monte_carlo(N, rng=rng)
        print(f"{N:>5} {theory(N):>8.3f} {mc[-1]:>12.3f}")

    fig, ax = plt.subplots(figsize=(8, 5))
    t_free, p_free = ensemble_curve(1)            # N=1 measures only at t=T
    ax.plot(t_free, p_free, ":", color="gray", lw=2, label="Unwatched (free Rabi flop)")
    for N, c in [(3, "#f47230"), (10, "#00b894"), (50, "#257de0")]:
        t, p = ensemble_curve(N)
        ax.plot(t, p, color=c, lw=2, label=f"Watched N = {N}")
        tm, pm = monte_carlo(N, rng=rng)
        ax.plot(tm, pm, "o", color=c, ms=4, alpha=0.6)

    ax.set_xlabel("Time  t / T")
    ax.set_ylabel("P(atom still in |0>)")
    ax.set_title("Quantum Zeno effect: a watched atom doesn't flip\n"
                 "(lines = exact, dots = 1000 simulated atoms)")
    ax.set_ylim(0, 1.05)
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("quantum_zeno.png", dpi=150)
    print("Saved plot to quantum_zeno.png")
