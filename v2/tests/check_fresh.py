import json, pathlib, sys, math
root=pathlib.Path(__file__).resolve().parents[1]; run=pathlib.Path(sys.argv[1]); a=json.loads((root/'results/v2_results.json').read_text())['CCC/2014J']; b=json.loads((run/'v2_results.json').read_text())['CCC/2014J']
def compare(a,b):
 if isinstance(a,dict):
  for k,v in a.items(): compare(v,b[k])
 elif isinstance(a,list):
  assert len(a)==len(b)
  for x,y in zip(a,b): compare(x,y)
 else: assert math.isclose(a,b,rel_tol=1e-8,abs_tol=1e-9),(a,b)
compare(a,b); compare(json.loads((root/'results/phase1_bootstrap.json').read_text()),json.loads((run/'phase1_bootstrap.json').read_text())); print('Fresh primary and all four bootstrap intervals match archived outputs')
