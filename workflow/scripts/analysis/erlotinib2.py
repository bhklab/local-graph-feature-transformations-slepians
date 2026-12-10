from sklearn.linear_model import ElasticNetCV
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
from collections import defaultdict
from sleptools import *
import numpy as np 
from sklearn.model_selection import KFold
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error
from sklearn.decomposition import PCA
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import RandomForestRegressor
import umap

X = np.load("X.npy")
y = np.load("y.npy")
mu = np.load("mu_vec.npy")
xi = np.load("xi_vec.npy")
workflow = make_pipeline(StandardScaler(), PCA(n_components=134))

X_mu = (mu.T @ X.T).T
mapper = umap.UMAP()
scaler = StandardScaler()
# corr_res = defaultdict(list)
for type, F in zip(['mu','xi'],[mu,xi]):
    X_s = scaler.fit_transform(X)
    X_dr =  (F.T @ X_s.T).T
    emb = mapper.fit_transform(X_dr)
    plt.scatter(emb[:, 0], emb[:, 1])
    plt.title(f"{type}")
    plt.show()
    # umap.plot.points(mapper)
    # plt.show()
X_dr = workflow.fit_transform(X)
emb = mapper.fit_transform(X_dr)
plt.scatter(emb[:, 0], emb[:, 1])



    # for c in range(X_dr.shape[1]):
#         rho =np.corrcoef(X[:,c], y)[0,1]
#         corr_res['Index'].append(c)
#         corr_res['Type'].append(type)
#         corr_res['Corr'].append(rho)

# corr_res = pd.DataFrame(corr_res)
# sns.barplot(corr_res[corr_res['Type']=='mu'], x= 'Index',y='Corr',hue='Type')
# plt.show()

N = 134


transform_map = {'mu':mu,'xi':xi}
kf = KFold(n_splits=10)
regr = ElasticNetCV(cv=5, random_state=0,max_iter=5000)
workflow = make_pipeline(StandardScaler(), PCA(n_components=134))


results = defaultdict(list)
for i, (train_index, test_index) in enumerate(kf.split(X)):
    X_train, y_train = X[train_index,:], y[train_index]
    X_test, y_test = X[test_index,:],  y[test_index]
    for transform in ['mu','xi','pca']:
        if transform in ['mu','xi']:
            X_trn = scaler.fit_transform(X_train)
            F = transform_map[transform]
            X_trn = (F.T @ X_trn.T).T
            X_tst = scaler.transform(X_test)
            X_tst = (F.T @ X_tst.T).T
        else: 
            
            X_trn = workflow.fit_transform(X_train)
            X_tst = workflow.transform(X_test)
        
        regr.fit(X_trn,y_train)
        preds = regr.predict(X_tst)
        mae = mean_absolute_error(preds, y_test)
        corr = np.corrcoef(preds, y_test)[0,1]
        results['Fold'].append(i)
        results['Transform'].append(transform)
        results['MAE'].append(mae)
        results['Corr'].append(corr)

results = pd.DataFrame(results)
sns.boxplot(results, x= 'Transform',y='MAE')
plt.title("Slepian Transformations vs. PCA")
plt.ylabel("Mean Absolute Error")
plt.savefig(dirs.RESULTS / "MAE.png")
plt.close()


sns.boxplot(results, x= 'Transform',y='Corr')
plt.title("Slepian Transformations vs. PCA")
plt.ylabel("Pearson Correlation")
plt.savefig(dirs.RESULTS / "Pearson.png")
plt.close()

    
    