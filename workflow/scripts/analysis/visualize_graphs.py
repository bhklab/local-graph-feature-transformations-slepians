from igraph import Graph
import sys
import time
import networkx as nx
from damply import dirs
import pickle
import scipy.linalg as sla
from matplotlib import pyplot as plt
import tqdm 
import pandas as pd
import igraph as ig
import seaborn as sns
from collections import defaultdict
import seaborn as sns

with open(dirs.PROCDATA / "STRING/all/weighted/ppi.pickle", "rb") as file:
    G = pickle.load(file)








cutoffs = [700,800,900,950,990]
# cutoff = 900
results= defaultdict(list)

for cutoff in (pbar:=tqdm.tqdm(cutoffs)):
    

    drops = [(e[0],e[1]) for e in G.edges(data= True) if e[2]['weight']<cutoff]
    pbar.set_description(f"{cutoff} drop collected")
    H = G.copy()
    H.remove_edges_from(drops)

    LCC_genes = max(nx.connected_components(H), key=len)
    H = H.subgraph(LCC_genes).copy()
    n, m = len(H.nodes), len(H.edges)

    for s, n in zip([n,m],['Nodes','Edges']):
        results['Cutoff'].append(cutoff)
        results['Size'].append(s)
        results['Set'].append(n)

    

results = pd.DataFrame(results)
results.to_csv(dirs.RESULTS / "graph_sizes.csv")
n = results[results['Set']=='Nodes']
sns.barplot(n, x= 'Cutoff',y='Size', color='blue')
plt.title("Node Size as a Function of Cutoff")
plt.savefig(dirs.RESULTS / "node_sizes.png")
plt.close()

m = results[results['Set']=='Edges']
sns.barplot(m, x= 'Cutoff',y='Size', color='orange')
plt.title("Node Size as a Function of Cutoff")
plt.savefig(dirs.RESULTS / "edge_sizes.png")
sys.exit()
# # sys.exit()

G.remove_edges_from(drops)

LCC_genes = max(nx.connected_components(G), key=len)
G = G.subgraph(LCC_genes).copy()
print(G)
sys.exit()
laps = [nx.laplacian_matrix(G,weight=None).toarray(), nx.normalized_laplacian_matrix(G,weight=None).toarray()]



for name, L in zip (['Laplacian', 'Normalized Laplacian'],laps):
    lam, _ = sla.eigh(L,driver='evd', check_finite=False, overwrite_a=True) 
    plt.plot(lam)
    plt.title(f"Eigenvalues of the {name} matrix")
    plt.xlabel("Index")
    plt.ylabel("Value")
    plt.savefig(dirs.RESULTS/ f"{name}_spectrum.png")
    plt.close()
    # plt.hist(degs, bins=50, color='skyblue', edgecolor='black')
# plt.show()
