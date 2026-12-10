###
# Build the protein/protein or gene-gene interaction network
#
#
#
#### 

import networkx as nx
import pandas as pd
from damply import dirs
import tqdm
import sys
import pickle
import yaml
import numpy as np 

with open(dirs.CONFIG / "preprocess.yaml") as file:
    config = yaml.safe_load(file)





inputs = {
    "STRING": ['aliases','all','physical','regulatory']
}



for source, keys in inputs.items():
    
    directory = dirs.PROCDATA / config[source]['dir']
    directory.mkdir(parents=True, exist_ok=True)
    for key in keys:
        if key=='aliases':
            in_file = dirs.RAWDATA / config[source]['dir']/ ".".join([config[source][key],config[source]['version'],"txt"])
            
            sources = config[source]['keep_sources']
            aliases =  pd.read_csv(in_file,sep ="\t")
            
            aliases = aliases[aliases['source'].isin(config['STRING']['keep_sources'])]
            aliases.to_csv(directory /f"{key}.txt",sep='\t')
            

        else:
            subdir = directory / key / 'unweighted'
            subdir_w= directory / key / 'weighted'
            subdir.mkdir(parents=True, exist_ok=True)
            subdir_w.mkdir(parents=True, exist_ok=True)
            
            in_file = dirs.RAWDATA / config[source]['dir']/".".join([config[source][key],config[source]['version'],"txt"])
            

            edges = pd.read_csv(in_file, sep=" ")
            edges.iloc[0:10,:].to_csv(dirs.RAWDATA / "STRING"/ "example.csv")
            G_w = nx.Graph()
            G = nx.Graph()
            for idx, row in tqdm.tqdm(edges.iterrows(),total = edges.shape[0]):
                p1, p2, cs = row['protein1'], row['protein2'], row['combined_score']

                G_w.add_edge(p1,p2,weight=cs, length = 1/cs, score = cs)
                G.add_edge(p1,p2)

            with open(subdir / f"ppi.pickle",'wb') as ostream:
                pickle.dump(G,ostream)
            with open(subdir_w / f"ppi.pickle",'wb') as ostream:
                pickle.dump(G_w,ostream)        



  
    



