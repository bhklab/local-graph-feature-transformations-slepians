from typing import Union, Dict, List
import networkx as nx
import numpy as np
import scipy as sp
import scipy.linalg as sla


class SlepianTransformer:
    def __init__(self
                  G: nx.Graph,
                  S: List[Union[int, str]],
                  bandwidth: Union[int, float]=0.95,
                  slep_type:str = 'mu',
                  normalize_laplacian:bool = False,
                  high_pass:bool = False
                  ) -> None:

    """
     Parameters
    ----------
            G : nx.Graph
                Undirected graph from which we will select the subgraph
            
            S: List[Union[int,str]]
                A list of nodes that belong to the subgraph from which we will compute the Slepians

            bandwidth: Union[int,float]
                select the bandwidth parameter for the Slepian

            slep_type: str
                The type of slepian being considered. can only be mu or xi

            normalize_laplacian:bool = False,
                bool toggle on if we use the normal or regular laplacian in computing our slepians

           ?? do we want this to allow for a middle bandpass?

           ?? do we wanna add pygsp functionality?

           ?? allow for the saving of files 
     
     """

    """
     
     init should save args to the class instance (self.Graph = G.copy(), etc.)
     
     also should compute and store:
        - laplacian matrix
        - adjacency matrix 
         
    and call 'compute_subgraph_attributes'

     """
    pass





    def fit(self):
        """
        construct the slepian eigenvalues and eigenvectors and store them to the class. 
        For convenience also store:
            Laplacian Eigenvalues and Eigenvectors.
            C, W, and S matrices for slepian constructions

        """
        pass

    def transform(self, 
                  X) ->np.array:
        """
            Assume X is a n x v matrix where
                n is the number of samples 
                f is set of features (i.e. number of nodes)
    
    
                Should return a n x p matrix
                where p is the Slepian dimension
            """
        pass
    

    def get_slepian_values(self):
        """
        return Slepian values. can only be done after fit.
        """
        pass


    def get_slepian_basis(self):
        """
        return Slepian vectors. can only be done after fit. 
        """

    def compute_quadratic_form(self,
                               X:np.array
                               )-> Union[float, np.array]:
        """
        For the chosen laplacian should compute x^TLx
        should work if X is just a column vector or
        if  X is a n x v matrix where n is the number of samples and v the number of elements. 

        """

    def compute_slepian_concentration(self,
                                      X:np.array
                                      )->Union[float, np.array]:
        """slepian numerator
        """
        pass 

    def compute_gft(self,
                   X):
        pass

    def filter_signal(
            self,
            X:np.array,
            bw:Union[int,float]
        )->None:

    def compute_subgraph_attributes(self):
        """
        compute store: 
            conductance and volume of the provided subgraph S
                these are built into networkx
        
        also compute and store the degree distribution of the subgraph S

        """
        pass


    
    def compute_graph_distribution(self):
        """
        compute conductance with networkx
        """
    def compute_low_pass(self,X):

        pass

    
     
# class GraphFourierTransformer:
#     def __init__(self,
#             G:nx.Graph,
#             normalize_laplacian:bool = True
#     ) -> None:
        
#         self.G = G.copy()
#         if self.normalize_laplacian:
#             self.L = nx.normalized_laplacian_matrix(G).toarray()
#         else:
#             self.L = nx.laplacian_matrix(G).toarray()


#         self.compute_fourier_basis()


#     def compute_fourier_basis(
#             self
#             )->None:
#         spectrum, basis = sla.eigh(L)

#         self.spectrum = spectrum
#         self.basis = basis


#     def transform_signal(
#             self,
#             x: np.array
#             ) ->np.array:

#         return self.basis @ x









