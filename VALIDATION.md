# Numerical validation (23 December 2026)

3 core tests passed; Qiskit parity skipped (dependency unavailable). Exhaustive QUBO/Ising comparison passed on 4,096 states. All p=1/2/3 simulations completed, but COBYLA hit evaluation limits; sampled best feasible results are not optimizer convergence evidence.

Python 3.12; local dependencies: NumPy 2.3.5, SciPy 1.17.0; where used scikit-learn 1.8.0 and Matplotlib 3.10.8. Reproduce in a fresh environment:

```bash
pip install numpy==2.3.5 scipy==1.17.0 matplotlib==3.10.8
python -m pip install -e . --no-deps
python -m unittest discover -s tests -v
```

Validation is conditional on the mathematical model and test set; not hardware validation or independent peer review. Historical outputs from the old version are superseded.
