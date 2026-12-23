'''Plot the actual benchmark output, not historical hard-coded numbers.'''
import json
import matplotlib.pyplot as plt
def plot_results(path="results_verified.json",output="results_verified.png"):
    with open(path) as f:d=json.load(f)
    labels=["Exact","Greedy"]+[f"QAOA p={r['p']}" for r in d["qaoa"]]
    costs=[d["exact"]["cost"],d["greedy"]["cost"]]+[r["best_cost"] for r in d["qaoa"]]
    fig,ax=plt.subplots(figsize=(8,4))
    for i,(l,c) in enumerate(zip(labels,costs)):
        if c is None:ax.text(i,0,"No feasible sample",rotation=90,ha="center")
        else:ax.bar(i,c)
    ax.set_xticks(range(len(labels)),labels);ax.set_ylabel("Best feasible cost (lower is better)")
    fig.tight_layout();fig.savefig(output,dpi=150);plt.close(fig)
