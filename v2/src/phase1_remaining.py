import os
import numpy as np,pandas as pd,glob,json
from zipfile import ZipFile
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
from sklearn.pipeline import make_pipeline
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
z=ZipFile(os.environ['OULAD_ZIP']); read=lambda n:pd.read_csv(z.open(n+'.csv'),na_values=['?']); k=['code_module','code_presentation','id_student']; base=read('studentInfo').merge(read('studentRegistration'),on=k,validate='one_to_one'); subs=read('studentAssessment').merge(read('assessments'),on='id_assessment'); cats=['age_band','highest_education','imd_band','disability','gender','region']; nums=['studied_credits','num_of_prev_attempts','date_registration']
def cohort(m,p,day=30):
 d=base[(base.code_module==m)&(base.code_presentation==p)&(base.date_registration<=day)&(base.date_unregistration.isna()|(base.date_unregistration>day))&((base.final_result!='Withdrawn')|(base.date_unregistration>day))].copy(); s=subs.merge(d[k+['date_registration']],on=k); s=s[(s.is_banked==0)&(s.date_submitted>=s.date_registration)&(s.date_submitted<=day)]; d=d.merge(s[k].drop_duplicates().assign(E=1),on=k,how='left'); d.E=d.E.fillna(0).astype(int); d['Y']=d.final_result.isin(['Pass','Distinction']).astype(int); c=d.dropna(subset=cats+nums); mask=np.ones(len(c),bool)
 for col in cats: mask &= c[col].map(c.groupby(col).E.nunique()).eq(2).to_numpy()
 return c[mask].reset_index(drop=True)
def fit(d,cs=cats,ns=nums,C=1):
 t=ColumnTransformer([('num',StandardScaler(),ns),('cat',OneHotEncoder(handle_unknown='ignore'),cs)]); x=t.fit_transform(d); p=LogisticRegression(C=C,max_iter=5000).fit(x,d.E).predict_proba(x)[:,1]; return p,x,t
def rd(d,w):
 e=d.E.to_numpy(); y=d.Y.to_numpy(); return float(np.average(y[e==1],weights=w[e==1])-np.average(y[e==0],weights=w[e==0]))
def weights(d,p): return np.where(d.E,1/p,1/(1-p)),np.where(d.E,1-p,p)

with threadpool_limits(limits=1):
 d=cohort('CCC','2014J'); q,x,t=fit(d); xx=x.toarray() if hasattr(x,'toarray') else x
 for name,a in [('standardized_squared',xx[:,:3]**2),('standardized_squared_rescaled',StandardScaler().fit_transform(xx[:,:3]**2))]:
  p=LogisticRegression(C=1,max_iter=5000).fit(np.column_stack([xx,a]),d.E).predict_proba(np.column_stack([xx,a]))[:,1]; print(name,rd(d,weights(d,p)[0]),flush=True)
 rng=np.random.default_rng(20261225); results=json.load(open('phase1_bootstrap.json'))
 for m,p in [('BBB','2013J'),('BBB','2014J')]:
  d=cohort(m,p); b=[]
  for j in range(1000):
   ss=d.iloc[rng.integers(0,len(d),len(d))]; a,_,_=fit(ss); b.append([rd(ss,v) for v in weights(ss,a)])
  results[m+'/'+p]=np.quantile(b,[.025,.975],axis=0).tolist(); print(m,p,results[m+'/'+p],flush=True)
  json.dump(results,open('phase1_bootstrap.json','w'),indent=2)
