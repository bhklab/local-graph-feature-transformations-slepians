import networkx as nx
import numpy as np
import scipy as sp
import scipy.linalg as sla
import matplotlib.pyplot as plt
from damply import dirs
import argparse
import json


from  workflow.scripts.utilities.spectral_decomp import compute_eigenvectors, fix_sign, nxGFT
from  workflow.scripts.utilities.slepian_decomp import slepian_basis

def _fixed_layout(graph, seed=1):
    """
    Returns a mapping of each node to a fixed position
    """
    return nx.spring_layout(graph, seed=seed) 

def plot_slepian_results(graph, subgraph, bandwidth, num_vec_show):
    """
    Draws the vectors as node colors on the graph

    num_vec_show: Number of vectors from slepian vectors to show
    """
    if not (1 <= num_vec_show <= bandwidth):
        raise ValueError("Number of vectors shown must be less than or equal to bandwidth parameter")
    # Fix node poistions for consistency across all node panels
    layout = _fixed_layout(graph, seed=1)  # for consistent positions of the nodes
    
    # Compute a plot for each vector type
    for val in ["mu", "xi"]:
        # One row of axes, each axes is dedicated to a slepian vector on the graph
        fig, axes = plt.subplots(1, num_vec_show, figsize=(4 * num_vec_show, 4),squeeze=False, layout='constrained')
        
        # get the slepian basis, vectors is a matrix where cols are the slepian vectors
        vectors = slepian_basis(graph, subgraph, bandwidth, val)
        vectors = fix_sign(vectors)
        # columns represent the cols of the slepian matrix that we want
        columns = list(range(bandwidth))[:num_vec_show]
        # pair an axis with a column
        for axis, col_idx in zip(axes[0], columns):
            # pick the correct slepian vector from matrix using col_idx
            v = vectors[:,col_idx]
            # find the largest value in the slepian "signal"
            limit = np.abs(v).max()
            # when we draw the colors are on a scale white is 0 and then red is positive and blue is negative
            nx.draw(graph, layout, ax=axis, node_color=v, cmap="coolwarm", vmin=-limit, vmax=limit)
            axis.set_title(f"type: {val}, slepian vector {col_idx + 1}")

        plt.savefig(dirs.RESULTS / f"{val}_slepians.png")
        plt.close()

def plot_coeff(signal, graph, name, subgraph, bandwidth):

    mu = slepian_basis(graph, subgraph, bandwidth, slepian_type="mu")
    xi = slepian_basis(graph, subgraph, bandwidth, slepian_type="xi")
    lam, U = nxGFT(graph)
    signal = np.asarray(signal,dtype=float)
    n = U.shape[1]

    # dot/inner products
    U, mu, xi = fix_sign(U), fix_sign(mu), fix_sign(xi)

    u_c = U.T @ signal
    mu_c = mu.T @ signal
    xi_c = xi.T @ signal

    colors = {"u":"tab:red", "xi":"tab:blue","mu":"tab:orange"}
    fig,ax = plt.subplots(figsize=(8,4.5), layout="constrained")

    width = 0.30
    x = np.arange(n)
    ax.bar(x[:bandwidth] - width, u_c[:bandwidth], width, color="tab:red", label="eigenvector")
    ax.bar(x[:bandwidth] , mu_c, width, color="tab:orange", label="mu slepians")
    ax.bar(x[:bandwidth] + width, xi_c, width, color="tab:blue", label="xi slepian")
    ax.bar(x[bandwidth:] , u_c[bandwidth:], width, color="tab:red")

    ax.set_xlabel("index j")
    ax.set_ylabel("⟨signal, vector⟩")
    ax.set_title(f"Signal coefficients on {name} graph (bandwidth = {bandwidth})")
    ax.legend()

    plt.savefig(dirs.RESULTS / f"signal_coefficients.png")
    plt.close()

def plot_graph(graph,name):
    """
    Draws graph
    """

    # Fix node poistions for consistency across all node panels
    layout = _fixed_layout(graph, seed=1)  # for consistent positions of the nodes
    fig, ax = plt.subplots(figsize=(8,8), layout="constrained")
    nx.draw_networkx_edges(graph, layout, ax=ax, edge_color="lightgrey")
    nx.draw_networkx_nodes(graph, layout, ax=ax, node_color="orange", node_size=100)

    ax.set_title(f"{name} graph ")


    plt.savefig(dirs.RESULTS / f"{name}_graph_plot.png")
    plt.close(fig)

def plot_signal(graph, signal, name):
    signal = np.asarray(signal, dtype=float)
    # Fix node poistions for consistency across all node panels
    layout = _fixed_layout(graph, seed=1)  # for consistent positions of the nodes
    fig, ax = plt.subplots(figsize=(8,8), layout="constrained")
    nx.draw_networkx_edges(graph, layout, ax=ax, edge_color="lightgrey")
    limit = np.abs(signal).max()
    nodes_color = nx.draw_networkx_nodes(graph, layout, ax=ax, node_color=signal, cmap="coolwarm", vmax=limit,vmin=-limit, node_size=60)
    
    ax.set_title(f"Signal on {name} graph ")

    fig.colorbar(nodes_color, ax=ax, shrink=0.5, label="signal value")
    plt.savefig(dirs.RESULTS / f"signal_on_{name}_graph.png")
    plt.close(fig)

def plot_random_signals(graph, name, num_sigs=1):
    rng = np.random.default_rng(seed=0)      
    for i in range(num_sigs):
        n = graph.number_of_nodes()
        signal = rng.normal(0, 1, size=n) 
        name += str(i)
        plot_signal(graph, signal, name)
    
    
    
def plot_GFT_results(graph, filename):
    """
    Draws the eigenvectors as node colors on the graph
    """

    edges = list(graph.edges())
    nodes = list(graph.nodes())
    indices = {}
    for i in range(len(nodes)):
        indices[nodes[i]] = i

    lam, U = nxGFT(graph)
    n = len(nodes)

    # Fix node poistions for consistency across all node panels
    layout = _fixed_layout(graph, seed=1)  # for consistent positions of the nodes

    # establish the eigenvector with the largest absolute value
    max_abs = np.abs(U).max()
    vlim = max_abs

    # Square plot
    ncols = int(np.ceil(np.sqrt(n)))
    nrows = int(np.ceil(n / ncols))
    # One panel per plot
    fig, axes = plt.subplots(nrows, ncols, figsize=(4 * ncols, 4*nrows), squeeze=False, layout="constrained")

    # Compute a plot for each vector type
    axes_flat = axes.ravel()
    for i in range(n):
        ax = axes_flat[i]
        v = U[:,i]
        # sla.eigh can give +ve or -ve version of the eigenvector, this standardizes it
        if v[np.argmax(np.abs(v))] < 0:
            v = -v
        nx.draw_networkx_edges(graph, layout, ax=ax, edge_color="lightgrey")
        nodes_color = nx.draw_networkx_nodes(graph, layout, ax=ax, node_color=v, cmap="coolwarm", vmin=-vlim, vmax=vlim, node_size=60)
        ax.set_title(f"Eigenvector u_{i+1} with eigenvalue: {lam[i]:.2f}")


    fig.colorbar(nodes_color, ax=axes.ravel().tolist(), shrink=0.5, label="eigenvector value")
    plt.savefig(dirs.RESULTS / filename)
    plt.close(fig)


# m, n = 5, 3
# G_lollipop = nx.lollipop_graph(m,n)
# plot_GFT_results(G_lollipop, "lollipop_eigenvectors")
# plot_graph(G_lollipop, "Lollipop")
# plot_random_signals(G_lollipop,"Lollipop")


m, n = 5, 3
G_lollipop = nx.lollipop_graph(m,n)
head_sub = G_lollipop.subgraph(range(m))
tail_sub = G_lollipop.subgraph(range(m, m+n))
plot_slepian_results(G_lollipop, head_sub, 4, 4)
sig = np.array([0, 0, 0, 0, 0, 1, 1, 1], dtype=float)
plot_coeff(sig, G_lollipop, "lollipop", head_sub, 4)

# TODO: Need to tweak the following so that we can run this script via command line

# def save_results(results, args):
#     saved_directory = dirs.RESULTS / args.experimentname
#     saved_directory.mkdir(parents=True,exist_ok=True)

#     with open(saved_directory/"experiment_configuration.json", "w") as f1:
#         json.dump(vars(args), f1, indent=2)

#     table = pd.DataFrame(results).drop(columns=["y_true", "y_prob"])
#     table.to_csv(saved_directory / "metrics.csv", index=False)
#     return table

# if __name__ == "__main__":
#     parser = argparse.ArgumentParser(description="Simulated study to see how effective slepian and gft basis work as features")
#     parser.add_argument("-experimentname", required=True)
#     parser.add_argument("-graphtype", default="erdos_renyi")
#     parser.add_argument("-numnodes", default=500, type=int)
#     parser.add_argument("-p", default=0.02, type=float)
#     parser.add_argument("-subgraphsize", default=50, type=int)
#     parser.add_argument("-bandwidths", nargs="+",default=[10, 20, 30], type=int)

#     args = parser.parse_args()
#     results = run_experiment(graph_type=args.graphtype,num_nodes=args.numnodes,p=args.p, subgraph_size=args.subgraphsize, bandwidths=args.bandwidths)
#     res= res = save_results(results, args)
#     print(res.to_string(index=False))