import numpy as np
from scipy.optimize import minimize
from .qubo import Q_MAT,CONSTANT,qubo_to_ising,cost
from .data import K_HUBS
J_MAT,H_VEC,OFFSET=qubo_to_ising(Q_MAT)

def build_qaoa_circuit(J,h,p):
    '''Optional Qiskit circuit mirroring the exact NumPy convention.'''
    from qiskit import QuantumCircuit
    from qiskit.circuit import ParameterVector
    n=len(h);gamma=ParameterVector("gamma",p); beta=ParameterVector("beta",p)
    qc=QuantumCircuit(n);qc.h(range(n))
    for k in range(p):
        for i in range(n):
            for j in range(i+1,n):
                if J[i,j]!=0:qc.cx(i,j);qc.rz(2*gamma[k]*J[i,j],j);qc.cx(i,j)
            qc.rz(2*gamma[k]*h[i],i)
        for i in range(n):qc.rx(2*beta[k],i)
    return qc,gamma,beta

def bit_matrix(n):
    return ((np.arange(2**n)[:,None]>>np.arange(n))&1)

def energies(Q=Q_MAT,constant=CONSTANT):
    X=bit_matrix(len(Q));return np.einsum("bi,ij,bj->b",X,Q,X)+constant

def statevector(params,diagonal):
    params=np.asarray(params,dtype=float); dim=len(diagonal);n=int(np.log2(dim))
    if len(params)%2 or 2**n!=dim:raise ValueError("invalid statevector inputs")
    p=len(params)//2;psi=np.ones(dim,dtype=complex)/np.sqrt(dim)
    for gamma,beta in zip(params[:p],params[p:]):
        psi*=np.exp(-1j*gamma*diagonal)
        for i in range(n):
            b=1<<i
            a=psi.reshape(-1,2,b)
            lo=a[:,0,:].copy();hi=a[:,1,:].copy()
            a[:,0,:]=np.cos(beta)*lo-1j*np.sin(beta)*hi
            a[:,1,:]=np.cos(beta)*hi-1j*np.sin(beta)*lo
    return psi

def qubo_cost(bitstring):
    # Standard printed bitstring is most significant bit first (Qiskit convention).
    return cost([int(i) for i in bitstring[::-1]])

def run_qaoa(p=1,shots=4096,seed=42,restarts=3,maxiter=100):
    if p<1 or shots<1 or restarts<1:raise ValueError("positive p, shots, restarts required")
    rng=np.random.default_rng(seed);E=energies();X=bit_matrix(len(Q_MAT))
    # Scale the cost for conditioning only; physical angles are returned below.
    scale=max(1.,np.max(np.abs(E)))
    def objective(t):return float(np.abs(statevector(t,E/scale))**2@E)
    rs=[minimize(objective,rng.uniform(0,np.pi,2*p),method="COBYLA",options={"maxiter":maxiter}) for _ in range(restarts)]
    opt=min(rs,key=lambda r:r.fun)
    prob=np.abs(statevector(opt.x,E/scale))**2;prob/=prob.sum()
    counts=rng.multinomial(shots,prob);feasible=X.sum(axis=1)==K_HUBS
    valid=np.where(feasible&(counts>0))[0]
    best=None if not len(valid) else int(valid[np.argmin(E[valid])])
    pars=opt.x.copy();pars[:p]/=scale
    return dict(p=p,seed=seed,shots=shots,expected_cost=float(prob@E),feasible_probability=float(prob[feasible].sum()),
                feasible_shots=int(counts[feasible].sum()),best_subset=None if best is None else np.flatnonzero(X[best]).tolist(),
                best_cost=None if best is None else float(E[best]),parameters=pars.tolist(),optimizer_success=bool(opt.success),
                evaluations=int(sum(r.nfev for r in rs)))
