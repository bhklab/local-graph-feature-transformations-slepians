import networkx as nx
import numpy as np
import scipy as sp
import scipy.linalg as sla

def generate_random_er_graph(num_nodes=500, p=0.20, seed=None):
    return nx.erdos_renyi_graph(num_nodes, p, seed=seed)

def generate_random_ab_graph(num_nodes=500, m=3, seed=None):
    return nx.barabasi_albert_graph(num_nodes, m, seed=seed)

def generate_barbell_graph(num_nodes=500, path_length=10):
    return nx.barbell_graph(num_nodes, path_length)

def generate_lollipop_graph(num_nodes=500, tail=10):
    return nx.lollipop_graph(num_nodes, tail)

GRAPH_TYPES = {"erdos_renyi":generate_random_er_graph, "albert_barabasi":generate_random_ab_graph, "lollipop":generate_lollipop_graph, "barbell":generate_barbell_graph}

def generate_graph(graph_type,connected=True,**params):
    if graph_type not in GRAPH_TYPES.keys():
        raise ValueError("Graph type not supported")
    else:
        graph = GRAPH_TYPES[graph_type](**params)
        if connected and not nx.is_connected(graph):
            raise ValueError("Graph is not connected, try different seed or parameter set")
        return graph
