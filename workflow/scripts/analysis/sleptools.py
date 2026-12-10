import scipy.linalg as sla
import numpy as np 
import networkx as nx
import time 


def normalized_laplacian(A, normalize=True):
    # find degree of each nodes
    d = A.sum(axis=0)
    D = np.diag(d)
    L = D - A
    # for normalized laplacian we need 
    # L = I - D^-1/2AD^-1/2
    if normalize:
        d = d**-0.5
        D = np.diag(d)
        L = D @ L @ D

    return L

def compute_slepian_vectors(A, S, bandwith, type,high_pass):
    # TODO: Check if this is true
    k = bandwith
    L = normalized_laplacian(A, normalize=True)

    # Fourier basis: the "frequencies"
    print("doing laplacian")
    s = time.time()
    lam, U = sla.eigh(L,driver='evd', check_finite=False, overwrite_a=True)
    e = time.time()
    print(f"Laplacian took {e-s} seconds")
    lam = np.clip(lam, 0, None) # to avoid floating point error
    if high_pass:
        W = np.eye(A.shape[0])[:,:k] # keeping the first k frequencoes
    else:
        W = np.eye(A.shape[0])[:,:k] # keeping the first k frequencoes
    # Concentration matrix based on type parameter
    print("building slepians")
    if type == "mu":
        C = W.T @ U.T @ S @ U @ W
    elif type == "xi":
        lambda_half = np.diag(np.sqrt(lam[:k]))
        C = lambda_half @ W.T @ U.T @ S @ U @ W @ lambda_half
    print("doing slepians")
    s = time.time()
    slepian_ev, slepian_evec = sla.eigh(C,driver='evd', check_finite=False, overwrite_a=True)
    e= time.time()
    print(f"Doing slepians took {e-s}")
    return slepian_ev, (U @ W) @ slepian_evec

def nxGraphSlepians(graph, subgraph, bandwidth, type="mu",high_pass=False):

    # convert the graph into adjacenecy matrix and find 
    # adjacency A and degree matrix D using slepNormalize equivalent in Python

    nodes = list(graph.nodes())
    A = nx.to_numpy_array(graph, nodelist=nodes, weight=None) # since eveyrthing else is sparse
    S = np.zeros(len(nodes))
    subgraph_n = subgraph.nodes()
    # TODO: will subgraph labels always be a number
    S[list(subgraph_n)] = 1 # Assuming that the subgraph labels are numeric, thats why this function is for networkx graphs
    S = np.diag(S)
    
    sv, vectors = compute_slepian_vectors(A, S, bandwidth, type,high_pass)
    return sv, vectors


