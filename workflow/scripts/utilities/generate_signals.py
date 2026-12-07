import networkx as nx
import numpy as np
import scipy as sp
import scipy.linalg as sla
from scipy.stats import multivariate_normal


from  utilities.spectral_decomp import adjacency_matrix, laplacian, compute_eigenvectors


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
            mask[i] = 1
    signal = r.normal(0.0,1.0,size=n)
    return signal * mask


def generate_gmrf_signals(graph, subgraph,r, per_class_num=100, sigma=0.2):
    """
    generates two classes of signals using gmrf

    class1: x ~ N(0,(L+e)^-1)
    class2: x ~ N(mu,(L+e)^-1)
            mu_i = sigma > 0 if i is in subgraph 
    """
    subgraph = graph.subgraph(subgraph).copy()
    node_list = list(graph.nodes())

    mu = np.zeros(len(node_list))

    # in the case where the subgraph nodes are not indices is something like a name
    index = {v: i for i, v in enumerate(node_list)}
    for v in subgraph.nodes():
        mu[index[v]] = sigma

    adj_m, node_list= adjacency_matrix(graph)
    l = laplacian(adj_m,normalize=False)

    # TODO: add noise to laplacian and invert
    eps = 0.1 * np.eye(len(node_list))
    cov = np.linalg.inv(l + eps)
    sig1 = multivariate_normal(mean=np.zeros(len(node_list)), cov=cov, allow_singular=True).rvs(size=per_class_num, random_state=r)
    sig2 = multivariate_normal(mean=mu, cov=cov, allow_singular=True).rvs(size=per_class_num, random_state=r)
    X = np.vstack([sig1, sig2])
    y = np.repeat([0, 1], per_class_num)

    return X,y