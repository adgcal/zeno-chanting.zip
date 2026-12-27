# A Zeno-like effect in collective chanting: simulation code

Code for the paper "A Zeno-like effect in collective chanting: can repeated
affirmation hold public opinion in place?" by Anjan Kr Dasgupta.

| File | What it does |
|---|---|
| `zeno_chanting_simulations.py` | Quantum, renewal and conviction models; prints the results quoted in Section 3 |
| `make_figures.py` | Redraws Figures 1 and 2 into `figures/` |
| `quantum_zeno.py` | Earlier stand-alone demonstration of the quantum Zeno effect; its plot is not in the paper |

## Running

    pip install -r requirements.txt
    python zeno_chanting_simulations.py
    python make_figures.py

## Notes

- The opinion-model code and the figure code were rewritten from the Methods
  section of the paper. They are not the scripts that produced the published
  figures, so values differ slightly through random sampling.
- The random seed is fixed (`SEED = 1`). The most seed-sensitive result is the
  crowd-dependent collapse at mu = 5.5: about 7-11% over six seeds, against
  11% in the paper.
- All opinion-model parameters are illustrative. None is fitted to data.
- Figure 3 is a diagram of the proposed experiment and involves no simulation.
