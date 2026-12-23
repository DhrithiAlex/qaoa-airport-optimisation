# QAOA for airport hub selection

![Numerical result from the default laboratory configuration](assets/cover.png)

## Interactive numerical laboratory

**Airport intervention selection** — a local computational application with parameter controls, calculated metrics, numerical plots and JSON export. Results are derived from the documented model and are not experimental observations.

~~~bash
python -m pip install numpy scipy
python lab.py
~~~

Open http://127.0.0.1:8000. Run the independent reference tests with `python -m unittest discover -s tests -p test_lab.py -v`. Read [the derivation, benchmarks and model limitations](docs/MATHEMATICS.md). The server binds to loopback only.

## Original project and validation record

A 12-node **illustrative** weighted network, not verified airport operational data or a deployment recommendation. Choose exactly four hubs to maximize a defined synthetic reward: node score .8(1-OTD)+.5(passengers/max passengers), plus weights of edges with both endpoints selected. The node term rewards potential delay-improvement priority, not observed network efficiency.

The minimized cost is C(x)=-reward(x)+λ(Σx-4)². With symmetric Q, C=xᵀQx+16λ; off-diagonal entries count twice. The code chooses λ larger than the maximum one-bit reward increase, so no infeasible global minimizer can beat the optimum: removing one bit from an overfull state reduces the penalty by at least λ, larger than its lost reward, and adding a bit to an underfull state reduces penalty and does not decrease reward. Substitute x=(1-z)/2 for the Ising form, including the constant. Exhaustive tests check all 4,096 states.

Reproduce: `python -m pip install -e .`; then `qaoa-airport --depths 1 2 3 --output results_verified.json` and `python -m unittest discover -s tests -v`. The core QAOA engine is an exact NumPy statevector simulation with seeded classical optimizer restarts and finite multinomial readout. An optional Qiskit circuit builder is retained but its backend parity test requires Qiskit. Best feasible sample, feasible sample fraction, expected penalized cost, and absolute gap to exhaustive optimum are reported separately. No quantum advantage, true efficiency improvement or speedup is asserted. Historical plots and results derived from the prior inconsistent QUBO–Ising objective are superseded and should not be cited.
