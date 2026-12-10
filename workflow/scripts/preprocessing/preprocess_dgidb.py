import sys
import pandas as pd
from damply import dirs
import yaml


with open(dirs.CONFIG / "preprocess.yaml") as file:
    config = yaml.safe_load(file)


drugs = [x.lower() for x in config['DRUGS']['names']]



data = pd.read_csv(dirs.RAWDATA / "DGIdb/interactions.tsv",sep="\t",skiprows=2)
data['drug_name']= data['drug_name'].str.lower()
for c in data.columns:
    print(c)
data = data[data['drug_name'].isin(drugs)]
data = data[data['interaction_types']!='other/unknown']
for drug in pd.unique(data['drug_name']):
    directory = dirs.PROCDATA / drug.capitalize() / "dgi"
    directory.mkdir(parents=True, exist_ok=True)
    _temp = data[data['drug_name']==drug]
    _temp = _temp[config['DGI-DB']['keep_cols']]
    _temp = _temp.drop_duplicates()
    # print(len(pd.unique(_temp['gene_name'])))
    _temp['drug_name'] = _temp['drug_name'].str.capitalize()
    _temp.to_csv(directory / "targets.csv")
    
    


