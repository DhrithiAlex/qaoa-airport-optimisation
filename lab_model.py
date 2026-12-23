import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/"src"))
import numpy as np
def number(label,default,lo,hi,step=None,integer=False):
    return dict(label=label,default=default,min=lo,max=hi,step=step,integer=integer)
def choice(label,default,choices):return dict(label=label,default=default,choices=choices)
def series(name,x,y):return dict(name=name,x=np.asarray(x,float).tolist(),y=np.asarray(y,float).tolist())
def result(metrics,xlabel,ylabel,curves,note):return dict(metrics=metrics,plot=dict(xlabel=xlabel,ylabel=ylabel,series=curves),note=note)

from qaoa_airport.qaoa import run_qaoa,energies,bit_matrix,statevector
from qaoa_airport.classical_solvers import brute_force,greedy
from qaoa_airport.data import K_HUBS
TITLE="Airport intervention selection"
DESCRIPTION="Compare QAOA sampling with exact and greedy selection on a fixed, illustrative 12-node weighted instance."
PARAMS={"depth":number("QAOA layers",1,1,3,1,True),"shots":number("Sample shots",4096,100,30000,100,True),"seed":number("Random seed",42,0,99999,1,True)}
def run(depth,shots,seed):
    r=run_qaoa(depth,shots,seed,restarts=2,maxiter=70);exact=brute_force();g=greedy()
    E=energies();X=bit_matrix(int(np.log2(len(E))));p=np.abs(statevector(r["parameters"],E))**2
    mask=X.sum(axis=1)==K_HUBS;order=np.argsort(E[mask]);x=E[mask][order];cdf=np.cumsum(p[mask][order])
    return result({"Exact feasible cost":float(exact[1]),"Greedy feasible cost":float(g[1]),"Best sampled feasible cost":r["best_cost"],"Feasible probability":r["feasible_probability"],"Best sampled indices":str(r["best_subset"]),"Exact indices":str(exact[0])},"Feasible subset cost","Cumulative (unconditional) probability",[series("QAOA feasible distribution",x,cdf)],"Negative reward plus cardinality penalty; four nodes selected. Lower is better. Synthetic instance and classical statevector simulation, not real airport scheduling or quantum advantage.")
def verify():
    E=energies();X=bit_matrix(int(np.log2(len(E))));assert abs(min(E[X.sum(axis=1)==K_HUBS])-brute_force()[1])<1e-10
    p=np.abs(statevector([.14,.42],E))**2;assert abs(p.sum()-1)<1e-10
    r=run(1,4096,42)["metrics"];assert r["Best sampled feasible cost"] is None or r["Best sampled feasible cost"]>=r["Exact feasible cost"]-1e-9
