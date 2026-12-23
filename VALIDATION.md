# Numerical validation (23 December 2026)

3 core tests passed; Qiskit parity skipped (dependency unavailable). Exhaustive QUBO/Ising comparison passed on 4,096 states. All p=1/2/3 simulations completed, but COBYLA hit evaluation limits; sampled best feasible results are not optimizer convergence evidence.

Python 3.12; local dependencies: NumPy 2.3.5, SciPy 1.17.0; where used scikit-learn 1.8.0 and Matplotlib 3.10.8. Reproduce in a fresh environment:

```bash
pip install numpy==2.3.5 scipy==1.17.0 matplotlib==3.10.8
python -m pip install -e . --no-deps
python -m unittest discover -s tests -v
```

Validation is conditional on the mathematical model and test set; not hardware validation or independent peer review. Historical outputs from the old version are superseded.

## GitHub Actions backend verification

The complete second test run passed **4/4 tests, with no skips**, including Qiskit Statevector versus the NumPy QAOA implementation for the tested p=1 parameters (probability-vector absolute tolerance 1e-10), following a three-test core run with one optional skip. The runner installed Qiskit 2.6.3. [CI evidence](https://github.com/DhrithiAlex/qaoa-airport-optimisation/actions/runs/51354714302) (tested commit `a741717107e525ed0af76017aa30c2a88a5b3a97`). This validates the tested circuit/probability convention; it does not demonstrate quantum advantage, optimization convergence, or performance on an actual airport network.
