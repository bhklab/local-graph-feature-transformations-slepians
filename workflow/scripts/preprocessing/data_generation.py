import networkx as nx
import numpy as np
import scipy as sp
import scipy.linalg as sla

from utilities.generate_graphs import generate_graph
from utilities.generate_signals import generate_concentrated_subgraph
from utilities.generate_signals import generate_concentrated_disjoint_subgraph
from utilities.generate_signals import generate_zero_subgraph
from utilities.generate_signals import generate_gmrf_signals


def random_connected_subgraph(G, size, rng, exclude=()):
    """
    Generate a subgraph of size {size} and exclude nodes in {exclude}
    """
    nodes = []
    exclude = set(exclude)
    for v in G.nodes():
        if v not in exclude:
            nodes.append(v)
    start_idx = rng.integers(len(nodes))
    curr_node = nodes[start_idx]
    subgraph = {curr_node}
    neighbours = set()
    for n in G.neighbors(curr_node):
        if n not in exclude:
            neighbours.add(n)
    
    while len(subgraph) < size:
        options = sorted(neighbours)
        picked = options[rng.integers(len(options))]
        subgraph.add(picked)
        neighbours.remove(picked)
        temp_neighbours = G.neighbors(picked)
        for n in temp_neighbours:
            if n not in exclude and n not in subgraph:
                neighbours.add(n)
    return sorted(subgraph)


def generate_data(graph_type, graph_params, subgraph_size=50, per_class_num=100, seed=1, sigma=0.3):
    graph = generate_graph(graph_type, True, **graph_params)

    # pick a main subgraph S and secondary subgraph T
    rng = np.random.default_rng(seed)
    S = random_connected_subgraph(graph, subgraph_size, rng)
    T = random_connected_subgraph(graph, subgraph_size, rng, S)
    # once we generate graph we need a 100 signals of each type on this graph 

    # classA = []
    # classB = []
    # classC = []

    # for _ in range(per_class_num):
    #     sigA = generate_concentrated_subgraph(graph, graph.subgraph(S), rng)
    #     sigB = generate_zero_subgraph(graph, graph.subgraph(S), rng)
    #     sigC = generate_concentrated_disjoint_subgraph(graph, graph.subgraph(S), graph.subgraph(T), rng)
    #     classA.append(sigA)
    #     classB.append(sigB)
    #     classC.append(sigC)

    # X = np.vstack([classA,classB,classC])
    # y = np.repeat([0, 1, 2], per_class_num)
    X,y = generate_gmrf_signals(graph,S, rng, per_class_num, sigma=sigma)
    return graph, S, T, X, y
    

