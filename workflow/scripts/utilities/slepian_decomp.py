import networkx as nx
import numpy as np
import scipy as sp
import scipy.linalg as sla

from  workflow.scripts.utilities.spectral_decomp import adjacency_matrix, laplacian, compute_eigenvectors

def selection_matrix(nodes, subgraph):
    """
    Given a graph and its subgraph, return the diagonal selection matrix S
    S_{ii} = 1 node i is in subgraph
    S_{ii} = 0 node i is not in subgraph    
    """
    
    S = np.zeros(len(nodes))
    subgraph_n = subgraph.nodes()
    # TODO: will subgraph labels always be a number
    S[list(subgraph_n)] = 1 # Assuming that the subgraph labels are numeric
    return np.diag(S)
    
def compute_slepian_vectors(A, S, bandwidth, type):
    """
    Using adjacency matrix A, and the selection matrix S compute mu and xi slepian vectors
    Bandwidth parameter gives frequency restriction
    Selection matrix S, gives the subgraph that we are restricted to
    Type parameter is either ("mu", "xi") 
    """
    # TODO: Confirm how k comes as an input, is it just a number
    k = bandwidth

    # Compute the fourier basis using eigendecomposition of the laplacian
    # Cols of U are the fourier basis and lam are the frequencies (asc order)
    lam, U = compute_eigenvectors(A)
    lam = np.clip(lam, 0, None) # to avoid floating point error when we do sqrt later
    W = np.eye(A.shape[0])[:,:k] # Identity matrix that keeps only the first k frequncies, will be used with U

    # Concentration matrix based on type parameter
    if type == "mu":
        C = W.T @ U.T @ S @ U @ W
    elif type == "xi":
        lambda_half = np.diag(np.sqrt(lam[:k]))
        C = lambda_half @ W.T @ U.T @ S @ U @ W @ lambda_half
    else:
        raise ValueError("Unknown slepian type, must be 'mu' or 'xi'")
    # Compute eigendecomposition of new matrix
    slepian_ev, slepian_evec = sla.eigh(C)
    # Eigenvectors solve the optimization problem for each vector type
    # mu: lowest eigenvalue -> lowest concentration on the subgraph
    # xi: lowest eigenvalue -> smoothest signal on the subgraph
    if type == "mu":
        slepian_ev = slepian_ev[::-1]
        slepian_evec = slepian_evec[:, ::-1]
        
    # Multiply with U @ W to move back into the node domain
    # So each slepian vector is defined per node and is bandlimited
    return (U @ W) @ slepian_evec


def slepian_basis(graph, subgraph, bandwidth, slepian_type):

    n = len(list(graph.nodes()))
    if not (1 <= bandwidth <= n):
        raise ValueError("bandwidth parameter must be in the interval [1, n] where n is number of nodes")
    

    A, nodelist = adjacency_matrix(graph)
    S = selection_matrix(nodelist, subgraph)

    slepian_b = compute_slepian_vectors(A, S, bandwidth, type=slepian_type)
    return slepian_b 
