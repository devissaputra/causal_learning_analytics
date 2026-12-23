import sys, hashlib, zipfile
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from pathlib import Path

archive, name, output = sys.argv[1:4]
assert hashlib.sha256(Path(archive).read_bytes()).hexdigest() == 'f2ed1902616c1fe8d2824d872c0b7d2d72be435bf0124d077044fe4be2c6d3e4'
z=zipfile.ZipFile(archive)
def read(n): return pd.read_csv(z.open(n+'.csv'),na_values=['?',' '])
k=['code_module','code_presentation','id_student']
d=read('studentInfo').merge(read('studentRegistration'),on=k,validate='one_to_one')
a=read('studentAssessment').merge(read('assessments'),on='id_assessment').merge(d[k+['date_registration']],on=k)
a=a[(a.is_banked==0)&(a.date_submitted>=a.date_registration)&(a.date_submitted<=30)]
d=d.merge(a[k].drop_duplicates().assign(e=1),on=k,how='left')
d.e=d.e.fillna(0)
d['y']=d.final_result.isin(['Pass','Distinction']).astype(int)
d=d[(d.date_registration<=30)&(d.date_unregistration.isna()|(d.date_unregistration>30))&((d.final_result!='Withdrawn')|d.date_unregistration.notna())]
num=['studied_credits','num_of_prev_attempts','date_registration']
cat=['age_band','highest_education','imd_band','disability','gender','region']
m,p=name.split()[:2]
g=d[(d.code_module==m)&(d.code_presentation==p)].copy()
if name.endswith('missing category'): g.imd_band=g.imd_band.fillna('Missing')
if name.endswith('zero only'):
 b=a[(a.code_module==m)&(a.code_presentation==p)]
 flags=b.assign(zero=b.weight.eq(0),positive=b.weight.gt(0)).groupby(k)[['zero','positive']].max().reset_index()
 g=g.merge(flags,on=k,how='left')
 g[['zero','positive']]=g[['zero','positive']].fillna(False)
 g=g[~g.positive].copy()
 g.e=g.zero.astype(int)
g=g.dropna(subset=num+cat).copy()
while len(g):
 keep=np.ones(len(g),bool)
 for c in cat: keep &= g[c].isin(g.groupby(c).e.nunique().loc[lambda x:x==2].index)
 if keep.all(): break
 g=g.loc[keep]
assert min(g.e.sum(),len(g)-g.e.sum())>=30
X=pd.get_dummies(g[cat],dtype=float).to_numpy()
N=g[num].to_numpy()
e=g.e.to_numpy().astype(bool)
y=g.y.to_numpy()
rng=np.random.default_rng(20261223)
vals=[]
for i in range(1000):
 ix=rng.integers(0,len(g),len(g))
 t=e[ix]; yy=y[ix]
 assert t.any() and not t.all()
 xx=np.column_stack([StandardScaler().fit_transform(N[ix]),X[ix]])
 q=LogisticRegression(max_iter=2000).fit(xx,t).predict_proba(xx)[:,1]
 w=np.where(t,1/q,1/(1-q)); o=np.where(t,1-q,q)
 vals.append([np.average(yy[t],weights=v[t])-np.average(yy[~t],weights=v[~t]) for v in [w,o]])
assert np.isfinite(vals).all()
ci=np.quantile(vals,[.025,.975],axis=0)
pd.DataFrame(vals,columns=['ipw','overlap']).to_csv(output+'.draws.csv',index=False)
pd.DataFrame([dict(cohort=name,n=len(g),valid=len(vals),ipw_low=ci[0,0],ipw_high=ci[1,0],overlap_low=ci[0,1],overlap_high=ci[1,1])]).to_csv(output,index=False)
