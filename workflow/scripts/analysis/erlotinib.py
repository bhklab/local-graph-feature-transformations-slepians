from sklearn.linear_model import ElasticNetCV
from collections import Counter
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
from sleptools import *
import numpy as np 
from sklearn.model_selection import KFold
import umap




targets = pd.read_csv(dirs.PROCDATA /"Erlotinib"/"adb"/"targets.csv",index_col=0)


aliases = pd.read_csv(dirs.PROCDATA /"STRING"/"aliases.txt",sep="\t",index_col=0)
alias_subset = aliases[aliases['alias'].isin(targets['Synonyms'])]

unique = pd.unique(alias_subset['#string_protein_id'])
tgt = unique[0]

resp= pd.read_csv(dirs.PROCDATA / "responses.csv")
resp = resp[resp['Drug']=='Erlotinib']

expr = pd.read_csv(dirs.PROCDATA / "gcsi_expression.csv")


with open(dirs.PROCDATA / "STRING/all/weighted/ppi.pickle", "rb") as file:
    G = pickle.load(file)



cutoff = 900
drops = [(e[0],e[1]) for e in G.edges(data= True) if e[2]['weight']<cutoff]

G.remove_edges_from(drops)

LCC_genes = max(nx.connected_components(G), key=len)

cc_aliases = aliases[aliases['#string_protein_id'].isin(LCC_genes)]

mapped_genes = []
duped_genes =[]
keep_genes = []
gene_to_ensp, ensp_to_gene = {},{}

for gene in (pbar:=tqdm.tqdm(expr.columns[1:])):
    pbar.set_description(f"On {gene}")
    temp = cc_aliases[cc_aliases['alias']==gene]
    if temp.shape[0]==0:
        continue
    elif len(pd.unique(temp['#string_protein_id']))>1:
            duped_genes.append(gene)
            
    else:
        mapped_genes.append(gene)
        keep_genes.append(temp['#string_protein_id'].values[0])
        gene_to_ensp[gene] = temp['#string_protein_id'].values[0]
        ensp_to_gene[temp['#string_protein_id'].values[0]]= gene


# Order the

G = G.subgraph(keep_genes).copy()

LCC_genes = max(nx.connected_components(G), key=len)
G = G.subgraph(LCC_genes).copy()


K=1
khop = nx.single_source_shortest_path_length(G, tgt, cutoff=K).keys()
# subgraph = nx.
# G_t = G.subgraph(khop).copy()
# node_colors = [
#     "red" if node == tgt else "lightblue" for node in G_t.nodes()
# ]
# pos = nx.spring_layout(G_t, k=1.5,seed=42)
# nx.draw(
#     G_t,
#     pos,
#     with_labels=False,
#     node_color=node_colors,
#     node_size=50,
#     font_weight="bold",
# )
# plt.savefig(dirs.RESULTS / "erlotinib_subgraph.png")
# plt.close()
# degrees = [d for _, d in G_t.degree()]
# degree_counts = Counter(degrees)
# x, y = zip(*sorted(degree_counts.items()))


# # Plot
# plt.figure(figsize=(8, 5))
# plt.bar(x, y, width=0.8, color="steelblue", edgecolor="black")
# plt.xlabel("Degree (k)")
# plt.ylabel("Number of Nodes")
# plt.title("Degree Distribution")
# plt.grid(axis="y", linestyle="--", alpha=0.7)
# plt.title("Erlotinib Neighbours Degree Distro")
# plt.savefig(dirs.RESULTS / "erlotinib_distro.png")
# plt.close()

order = [ensp_to_gene[p] for p in G.nodes()]
expr_cols = ['Cell Line'] + order


expr = expr[expr_cols]

full = resp[['Cell Line','AAC']].merge(expr,on="Cell Line")


rename_map = {n:i for i,n in enumerate(G.nodes)}
idx_to_node = {i:n for i,n in enumerate(G.nodes)}

nx.relabel_nodes(G, rename_map, copy=False)

X = full[order].values
y = full['AAC'].values
np.save("X.npy", X)
np.save("y.npy", y)





S = [rename_map[s] for s in khop]
subgraph = G.subgraph(S).copy()

bw = int(np.floor(0.1*len(G.nodes)))


for type in ['mu','xi']:
    sv, ev = nxGraphSlepians(G, subgraph, bw, type=type, high_pass=True)
    plt.plot(sv)
    plt.title(f"{type} Slepian Values")
    plt.savefig(dirs.RESULTS / f"erlotinib_{type}.png")
    plt.close()

    plt.figure(figsize=(8, 4))
    plt.semilogy(sv)
    plt.xlabel("Slepian Component")
    plt.ylabel("Slepian Value(log scale)")
    plt.title(f"{type}-Slepian Values")
    plt.savefig(dirs.RESULTS / f"erlotinib_{type}_semilog.png")
    plt.close()
    np.save(f"{type}_vec.npy",ev)
    np.save(f"{type}_val.npy",sv)
    


    





