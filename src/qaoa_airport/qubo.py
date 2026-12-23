import numpy as np
from .data import AIRPORTS, ROUTES, K_HUBS, LAMBDA

def linear_rewards():
    pmax=max(a["pax_M"] for a in AIRPORTS.values())
    return np.array([.8*(1-a["otd"])+.5*a["pax_M"]/pmax for a in AIRPORTS.values()])

def reward(x):
    x=np.asarray(x)
    return float(linear_rewards()@x+sum(w*x[i]*x[j] for (i,j),w in ROUTES.items() if i<j))

def build_qubo():
    # C(x)=-reward(x)+lambda*(sum(x)-k)^2=x^T Q x+constant.
    # Symmetric Q: off-diagonal entries contribute twice.
    n=len(AIRPORTS);Q=np.full((n,n),LAMBDA)
    np.fill_diagonal(Q,-linear_rewards()+LAMBDA*(1-2*K_HUBS))
    for (i,j),w in ROUTES.items():
        if i<j:Q[i,j]-=w/2;Q[j,i]-=w/2
    return Q

Q_MAT=build_qubo()
CONSTANT=LAMBDA*K_HUBS**2

def cost(x):
    x=np.asarray(x,dtype=float)
    return float(x@Q_MAT@x+CONSTANT)

def qubo_to_ising(Q,constant=CONSTANT):
    # x=(1-z)/2, z=+1 for bit 0, -1 for bit 1.
    Q=np.asarray(Q,dtype=float)
    if Q.ndim!=2 or Q.shape[0]!=Q.shape[1] or not np.allclose(Q,Q.T):
        raise ValueError("Q must be symmetric and square")
    n=Q.shape[0];J=np.triu(Q/2,1)
    h=-Q.sum(axis=1)/2
    offset=float(constant+np.trace(Q)/2+np.triu(Q,1).sum()/2)
    return J,h,offset
