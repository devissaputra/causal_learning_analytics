import hashlib, os, json, pathlib, math
p=pathlib.Path(__file__).resolve().parents[1]
with open(os.environ['OULAD_ZIP'],'rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()=='f2ed1902616c1fe8d2824d872c0b7d2d72be435bf0124d077044fe4be2c6d3e4'
r=json.loads((p/'results/v2_results.json').read_text())['CCC/2014J']
assert r['n']==1820 and r['unexposed']==196
for k,v in {'raw':.3743,'ipw':.3861,'ow':.3261}.items(): assert round(r[k],4)==v
for name,ci in json.loads((p/'results/phase1_bootstrap.json').read_text()).items(): assert len(ci)==2 and all(0<ci[0][i]<ci[1][i]<1 for i in range(2))
print('Dataset hash and archived aggregate checks passed; not a fresh model run.')
