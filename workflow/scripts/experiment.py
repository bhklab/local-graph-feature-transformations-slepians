import argparse
import json
import pandas as pd
from damply import dirs

import networkx as nx
import numpy as np
import scipy as sp
import scipy.linalg as sla
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, roc_auc_score, balanced_accuracy_score
from sklearn.base import clone
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt 


from preprocessing.data_generation import generate_data
from utilities.slepian_decomp import slepian_basis
from utilities.spectral_decomp import compute_eigenvectors, nxGFT

def run_experiment(graph_type, num_nodes, p, subgraph_size, bandwidths,seed=42, sigma=0.3):
    # generate an ER graph along with the signals of the three classes
    # S, T are the subgraphs
    # X, y are the signals with the assosciated labels
    graph, S, T, X, y = generate_data(graph_type, {"num_nodes": num_nodes, "p": p, "seed": seed}, subgraph_size=subgraph_size, seed=seed, sigma=sigma)

    # Now we do feature construction, starting with the slepian bases 
    # We have different slepian basis based on our bandwidth and the type of parameter we are optimizing for
    slepian_bases = {}
    for bandwidth in bandwidths:
        for t in ["mu", "xi"]:
            basis = basis = slepian_basis(graph, subgraph=graph.subgraph(S), bandwidth=bandwidth, slepian_type=t)
            slepian_bases[f"Slepian,bandwidth:{bandwidth},type={t}"] = basis

    # The gft basis does not require any parameters so we have one basis
    gft_basis = {}
    lam, U = nxGFT(graph)
    gft_basis[f"gft"] = U
    # project our data (the signals) onto the different bases, this is the feature engineering
    all_features = {"raw_signal":X}
    for key,value in slepian_bases.items():
        all_features[key] = X @ value
    for bandwidth in bandwidths:
        gft_bandlimited = U[:, :bandwidth]
        all_features[f"gft,{bandwidth}"] = X @ gft_bandlimited

    # We will be testing the feature engineering on two models: Random forest and logistic regression
    # TODO: Should we add a scaler for log reg, that's what I have learned
    models = {"random_forest":RandomForestClassifier(n_estimators=300, random_state=0), "log_reg":make_pipeline(StandardScaler(),LogisticRegression(l1_ratio=1, solver="saga", C=1.0, max_iter=5000))}

    # Train test split: we will use indices because our data is split across different feature engineering  
    # TODO: should we add stratify here 
    train_indices, test_indices = train_test_split(np.arange(len(y)), test_size=0.3, random_state=1)
    # TODO: Should we add cross validation 

    res = []
    for feature_name,feature_value in all_features.items():
        for model_name, first_model in models.items():
            model = clone(first_model) 
            curr_x = feature_value[train_indices]
            curr_y = y[train_indices]
            model.fit(curr_x,curr_y)
            test_x = feature_value[test_indices]
            predicted = model.predict(test_x)
            probability = model.predict_proba(test_x)
            y_true = y[test_indices]
            run_name = f"Feature: {feature_name}, Model name: {model_name}"
            result = {"run_name": run_name, "feature": feature_name, "model": model_name, "accuracy": accuracy_score(y_true, predicted), "roc_auc": roc_auc_score(y_true, probability[:, 1]),"balanced_accuracy": balanced_accuracy_score(y_true, predicted), "y_true":y_true, "y_prob":probability}
            res.append(result)
    return res

def sweep_sigma(args, sigmas):
    tables = []
    for sigma in sigmas:
        results = run_experiment(graph_type=args.graphtype, num_nodes=args.numnodes, p=args.p,
                                 subgraph_size=args.subgraphsize, bandwidths=args.bandwidths, sigma=sigma)
        table = pd.DataFrame(results).drop(columns=["y_true", "y_prob"])
        table["sigma"] = sigma
        tables.append(table)
    return pd.concat(tables, ignore_index=True)


def plot_accuracy_vs_sigma(table, path, model="log_reg", metric="accuracy"):
    subset = table[table["model"] == model]
    fig, ax = plt.subplots(figsize=(8, 5), layout="constrained")
    for feature, group in subset.groupby("feature"):
        group = group.sort_values("sigma")
        ax.plot(group["sigma"], group[metric], marker="o", label=feature)
    ax.axhline(0.5, color="grey", linestyle="--", label="chance")
    ax.set_xlabel("σ (mean shift on subgraph S)")
    ax.set_ylabel(metric)
    ax.set_title(f"{model}: {metric} vs σ")
    ax.legend(fontsize=8, bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)

def save_results(results, args):
    saved_directory = dirs.RESULTS / args.experimentname
    saved_directory.mkdir(parents=True,exist_ok=True)

    with open(saved_directory/"experiment_configuration.json", "w") as f1:
        json.dump(vars(args), f1, indent=2)

    table = pd.DataFrame(results).drop(columns=["y_true", "y_prob"])
    table.to_csv(saved_directory / "metrics.csv", index=False)
    return table


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulated study to see how effective slepian and gft basis work as features")
    parser.add_argument("-experimentname", required=True)
    parser.add_argument("-graphtype", default="erdos_renyi")
    parser.add_argument("-numnodes", default=500, type=int)
    parser.add_argument("-sigmas", nargs="+", type=float, default=[0.03, 0.05, 0.1, 0.2, 0.3])
    parser.add_argument("-p", default=0.02, type=float)
    parser.add_argument("-subgraphsize", default=50, type=int)
    
    parser.add_argument("-bandwidths", nargs="+",default=[30, 40, 50], type=int)

    args = parser.parse_args()
    table = sweep_sigma(args, args.sigmas)

    out = dirs.RESULTS / args.experimentname
    out.mkdir(parents=True, exist_ok=True)
    table.to_csv(out / "metrics_vs_sigma.csv", index=False)
    plot_accuracy_vs_sigma(table, out / "random_forest_accuracy_vs_sigma.png",model="random_forest")

    # results = run_experiment(graph_type=args.graphtype,num_nodes=args.numnodes,p=args.p, subgraph_size=args.subgraphsize, bandwidths=args.bandwidths)
    # res= res = save_results(results, args)
    # print(res.to_string(index=False))