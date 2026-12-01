import networkx as nx
import numpy as np
import scipy as sp
import scipy.linalg as sla

def generate_random_signal(graph, r):
    """
    Generate a random signal for a given graph
    r: this is the random number generator which is set before with a seed for reproducible runs
    """
    n = len(list(graph.nodes()))
    return r.normal(0.0,1.0,size=n)

def generate_concentrated_subgraph(graph, subgraph, r):
    """
    Generate a signal for a given graph that is concentrated on a subgraph
    r: this is the random number generator which is set before with a seed for reproducible runs
    """
    nodes = list(graph.nodes())
    n= len(nodes)
    subgraph_nodes = set(subgraph.nodes())

    mask = np.array([0]*n)
    for i in range(len(nodes)):
        if nodes[i] in subgraph_nodes:
            mask[i] = 1
    signal = r.normal(0.0,1.0,size=n)
    return signal * mask
        

def generate_zero_subgraph(graph, subgraph, r):
    nodes = list(graph.nodes())
    n= len(nodes)
    subgraph_nodes = set(subgraph.nodes())

    mask = np.array([1]*n)
    for i in range(len(nodes)):
        if nodes[i] in subgraph_nodes:
            mask[i] = 0
    signal = r.normal(0.0,1.0,size=n)
    return signal * mask

def generate_concentrated_disjoint_subgraph(graph, subgraph1, subgraph2, r):
    """
    Create a signal concentrated on subgraph2 that is not subgraph1
    """
    nodes = list(graph.nodes())
    n= len(nodes)
    subgraph1_nodes = set(subgraph1.nodes())
    subgraph2_nodes = set(subgraph2.nodes())

    mask = np.array([False]*n)
    for i in range(len(nodes)):
        if nodes[i] in subgraph2_nodes and nodes[i] not in subgraph1_nodes:
            mask[i] = True
    signal = r.normal(0.0,1.0,size=n)
    return signal * mask
