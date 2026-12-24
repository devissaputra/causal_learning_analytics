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
results={}; rng=np.random.default_rng(20261224)
with threadpool_limits(limits=1):
 for m,p in [('CCC','2014J')]:
  d=cohort(m,p); q,x,t=fit(d); w,o=weights(d,q); r={'n':len(d),'unexposed':int(sum(d.E==0)),'raw':rd(d,np.ones(len(d))),'ipw':rd(d,w),'ow':rd(d,o),'ess':float(w.sum()**2/(w@w))}; b=[]
  for j in range(1000):
   s=d.iloc[rng.integers(0,len(d),len(d))]; a,_,_=fit(s); b.append([rd(s,v) for v in weights(s,a)])
  r['ci']=np.quantile(b,[.025,.975],axis=0).tolist(); results[m+'/'+p]=r; print(m,p,r,flush=True)
  if m=='CCC':
   a,_,_=fit(d,cs=cats[:-1]); lo=max(q[d.E==0].min(),q[d.E==1].min()); hi=min(q[d.E==0].max(),q[d.E==1].max()); mask=(q>=lo)&(q<=hi); dd=d.copy(); nn=nums+[v+'_sq' for v in nums];
   for v in nums: dd[v+'_sq']=dd[v]**2
   qq,_,_=fit(dd,ns=nn); r['sensitivity']={'no_region':rd(d,weights(d,a)[0]),'quadratic_raw_scaled':rd(d,weights(d,qq)[0]),'common_support':rd(d[mask],w[mask])}; print(r['sensitivity'],flush=True)
   xx=x.toarray() if hasattr(x,'toarray') else x; names=t.get_feature_names_out(); vals=[]
   for ww in [np.ones(len(d)),w,o]:
    means=[]; var=[]
    for g in [0,1]:
     a=xx[d.E==g]; wg=ww[d.E==g]; mu=np.average(a,axis=0,weights=wg); means.append(mu); var.append(np.average((a-mu)**2,axis=0,weights=wg))
    den=np.sqrt((var[0]+var[1])/2); vals.append(abs(np.divide(means[1]-means[0],den,out=np.zeros_like(den),where=den>0)))
   ix=np.argsort(vals[0])[-12:]; fig,ax=plt.subplots(figsize=(8,5));
   for v,label in zip(vals,['Unweighted','IPW','Overlap']): ax.scatter(v[ix],range(len(ix)),label=label)
   ax.set_yticks(range(len(ix)),[names[i].split('__')[-1] for i in ix]); ax.axvline(.1,ls='--'); ax.set_xlabel('Absolute standardized mean difference'); ax.legend(); fig.tight_layout(); fig.savefig('v2_balance.png',dpi=300); plt.close(fig)
   fig,ax=plt.subplots(figsize=(7,3)); ax.scatter([r['raw'],r['ipw'],r['ow']],[2,1,0]); ci=np.array(r['ci']); ax.hlines([1,0],ci[0],ci[1]); ax.set_yticks([2,1,0],['Unweighted','IPW','Overlap']); ax.set_xlabel('Favorable outcome rate difference'); fig.tight_layout(); fig.savefig('v2_estimates.png',dpi=300); plt.close(fig)
  json.dump(results,open('v2_results.json','w'),indent=2)
