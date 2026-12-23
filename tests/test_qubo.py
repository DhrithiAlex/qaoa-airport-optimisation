import unittest
import numpy as np
from scipy.linalg import expm
from qaoa_airport.data import K_HUBS,LAMBDA
from qaoa_airport.qubo import Q_MAT,CONSTANT,qubo_to_ising,reward
from qaoa_airport.classical_solvers import brute_force,greedy
from qaoa_airport.qaoa import bit_matrix,energies,statevector,run_qaoa,qubo_cost

class TestQubo(unittest.TestCase):
    def test_all_bitstrings(self):
        X=bit_matrix(len(Q_MAT));Z=1-2*X
        E=energies();J,h,o=qubo_to_ising(Q_MAT)
        np.testing.assert_allclose(E,np.einsum("bi,ij,bj->b",Z,J,Z)+Z@h+o,atol=1e-10)
        np.testing.assert_allclose(E,[-reward(x)+LAMBDA*(x.sum()-K_HUBS)**2 for x in X],atol=1e-10)
        self.assertTrue(np.all(X[np.isclose(E,E.min())].sum(axis=1)==K_HUBS))
        self.assertAlmostEqual(brute_force()[1],E.min(),places=9)
        self.assertGreaterEqual(greedy()[1]+1e-9,E.min())
        for i in (0,1,7,4095):self.assertAlmostEqual(qubo_cost(format(i,"012b")),E[i],places=9)
    def test_statevector(self):
        E=np.array([0.,1.,2.,3.]);g=.4;b=.23
        X=np.array([[0,1],[1,0]]);I=np.eye(2)
        expected=expm(-1j*b*(np.kron(X,I)+np.kron(I,X)))@(np.exp(-1j*g*E)/2)
        np.testing.assert_allclose(statevector([g,b],E), expected,atol=1e-12)
    def test_qaoa(self):
        row=run_qaoa(p=1,shots=1000,seed=2,restarts=1,maxiter=20)
        self.assertTrue(0<=row["feasible_probability"]<=1)
        if row["best_subset"] is not None:
            self.assertEqual(len(row["best_subset"]),K_HUBS)
            self.assertGreaterEqual(row["best_cost"]+1e-8,brute_force()[1])
    def test_optional_qiskit(self):
        try:from qiskit.quantum_info import Statevector
        except ImportError:self.skipTest("Qiskit not installed")
        from qaoa_airport.qaoa import build_qaoa_circuit
        J,h,o=qubo_to_ising(Q_MAT)
        qc,g,b=build_qaoa_circuit(J,h,1)
        psi=Statevector.from_instruction(qc.assign_parameters({g[0]:.07,b[0]:.12})).data
        np.testing.assert_allclose(abs(psi)**2,abs(statevector([.07,.12],energies()))**2,atol=1e-10)
