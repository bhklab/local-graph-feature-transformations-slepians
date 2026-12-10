import numpy as np 
from typing import Union, List
import networkx



class SlepianTransformer:
    # allow for substructures 
    def __init__(self,
                  G: nx.Graph,
                  S: List[Union[int, str]],
                  bandwidth: Union[int, float],
                  type:str = 'mu',
                  high_pass:bool = False
                  ):


    
        #TO DO





    def fit(self):


    def transform(self,
                  X:np.array):
        """
        Assume X is a n x f matrix where
            n is the number of samples 
            f is set of features (i.e. number of nodes)


            Should return a n x p matrix
            where p is the Slepian dimension
        """
        pass

