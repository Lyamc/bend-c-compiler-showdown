
from metrics import *
import csv

rows=json.loads((ROOT/'full-results.json').read_text())
for r in rows:
 name=r['program']; label=r['config']
 kind=label.split('-')[0]
 d=ROOT/'measured'/(name+'-'+label)
 tmp=d/'tmp'
 for p in list(d.iterdir()):
  if p.is_file() and p.suffix!='.c': p.unlink()
 for p in list(tmp.iterdir()):
  if p.is_dir(): shutil.rmtree(p)
  else: p.unlink()
 e=envfor(kind)
 for key in ['TMP','TEMP','TMPDIR']: e[key]=str(tmp)
 m=measured(r['command'],e,d,timeout=90,scan=[d])
 exe=d/(name+'.exe')
 assets={str(Path(p).relative_to(d)):s for p,s in m['artifacts'].items() if Path(p)!=exe}
 r['assets']=assets
 r['intermediate_bytes']=sum(s for p,s in assets.items() if p!=name+'.c')
 r['build_assets']=sum(assets.values())
 r['asset_check_exit']=m['code']
 print(name,label,m['code'],r['generated_c'],r['intermediate_bytes'],r['build_assets'],assets,flush=True)

(ROOT/'full-results.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
cache=ROOT/'msvc-env.json'
if cache.exists(): cache.unlink()
