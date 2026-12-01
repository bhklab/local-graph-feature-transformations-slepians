import networkx as nx
import numpy as np
import scipy as sp
import scipy.linalg as sla

def fix_sign(M): 
    """
    This 'fixes' the sign of a set of vectors [u], so that u vs -u does
    not give different signs when used for plotting. They are the same eigenvector
    so they should be plotted in the same way, i.e it disregards the sign that sla.eigh() picks
    """
    M = np.array(M, dtype=float, copy=True)
    idx = np.argmax(np.abs(M), axis=0)                 
    signs = np.sign(M[idx, np.arange(M.shape[1])])     
    signs[signs == 0] = 1                              
    return M * signs 

def adjacency_matrix(graph):
    """
    Builds adjacency matrix for a networkX graph
    Each row of A corresponds to an entry in nodelist
    A[i] is the connections for nodelist[i]
    """
    nodelist = list(graph.nodes())
    A = nx.to_numpy_array(graph, nodelist=nodelist, weight=None)
    return A,nodelist

def laplacian(A, normalize=True):
    """
    Builds the graph laplacian L from an adjacency matrix A
    normalize=False then L = D - A
    normalize=True then L_norm = D^{-1/2}LD^{-1/2}
    """
    # Find degree of each node
    d = A.sum(axis=0)
    # Create the degree matrix
    D = np.diag(d)
    L = D - A
    # To produce the normalized laplacian we need L = I - D^-1/2AD^-1/2
    if normalize:
        d = d**-0.5
        D = np.diag(d)
        L = D @ L @ D
    return L

def compute_eigenvectors(A):
    """
    Use adjacency matrix A to compute eigenvectors and eigenvalues
    lam: eigenvalues in ascending order
    U: holds eigenvectors as columns in order of lam
    """    
    # Build laplacian matrix
    L = laplacian(A, normalize=False)

    # Compute the graph fourier basis using eigendecomposition of the laplacian
    # Cols of U are the fourier basis and lam are the frequencies (asc order)
    lam, U = sla.eigh(L)
    lam = np.clip(lam, 0, None) # to avoid floating point error when we do sqrt later

    return lam, U

def nxGFT(graph):
    """
    Wrapper function that finds eigenvectors for NetworkX graphs, just for ease
    """
    # Create adjacency and selection matrices
    A,nodelist = adjacency_matrix(graph)
    
    # Get eigenvectors and eigenvalues
    eigenvalues, eigenvectors = compute_eigenvectors(A)
    # return eigenvalues (frequencies) and eigenvectors (fourier basis)
    return eigenvalues, eigenvectors


