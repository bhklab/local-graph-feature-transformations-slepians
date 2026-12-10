import pandas as pd
from damply import dirs
import yaml


with open(dirs.CONFIG / "download.yaml") as file:
    config = yaml.safe_load(file)


interactions = pd.read_csv(dirs.RAWDATA / 'HCDT/DRUG-GENE.tsv',sep="\t")
# for c in interactions.columns:
#     print(c)

interactions = interactions[interactions['DRUG_NAME'].isin(config['DRUGS']['names'])]

for drug in pd.unique(interactions['DRUG_NAME']):
    directory = dirs.PROCDATA / drug / "hcdt"
    directory.mkdir(parents=True, exist_ok=True)
    temp = interactions[interactions['DRUG_NAME']==drug]
    temp.to_csv(directory/"targets.csv")