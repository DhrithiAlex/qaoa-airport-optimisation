import argparse
import json
from pathlib import Path
from .classical_solvers import brute_force,greedy
from .data import AIRPORTS,K_HUBS,LAMBDA
from .qaoa import run_qaoa

def main():
    parser=argparse.ArgumentParser(description="Synthetic airport hub selection benchmark")
    parser.add_argument("--depths",type=int,nargs="+",default=[1,2,3])
    parser.add_argument("--shots",type=int,default=4096)
    parser.add_argument("--output",default="results_verified.json")
    args=parser.parse_args()
    b,bc,_=brute_force();g,gc,_=greedy()
    out=dict(airports=len(AIRPORTS),k=K_HUBS,penalty=LAMBDA,exact={"subset":b,"cost":bc},
             greedy={"subset":g,"cost":gc},qaoa=[])
    for p in args.depths:
        row=run_qaoa(p,shots=args.shots)
        row["best_feasible_gap"]=None if row["best_cost"] is None else max(0.,row["best_cost"]-bc)
        out["qaoa"].append(row)
    Path(args.output).write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps(out,indent=2))

if __name__=="__main__":main()
