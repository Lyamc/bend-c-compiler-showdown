
from metrics import *
from tcccompat import *

rows=json.loads((ROOT/'full-results.json').read_text())
for r in rows:
 name=r['program']; label=r['config']; kind=label.split('-')[0]
 opt={'clang-O3':'-O3','clang-O0':'-O0','gcc-O3':'-O3','gcc-O0':'-O0','msvc-O2':'/O2','msvc-Od':'/Od','ftlc-O3':'-O3','ftlc-O0':'-O0','tcc-default':''}[label]
 d=ROOT/'artifacts'/(name+'-'+label)
 if d.exists(): shutil.rmtree(d)
 d.mkdir(parents=True)
 src=d/(name+'.c')
 shutil.copy2(ROOT/'measured'/(name+'-'+label)/(name+'.c'),src)
 exe=d/(name+'.exe')
 e=envfor(kind)
 extra=[]
 if kind in ('clang','gcc'): extra=['-save-temps=obj']
 if kind=='msvc': extra=['/fp:precise','/wd4068']
 if kind=='ftlc': extra=['--cache=off']
 cmd=command(kind,opt,src,exe,extra)
 res=run(cmd,env=e,timeout=90)
 files={p.name:p.stat().st_size for p in d.iterdir() if p.is_file() and p!=exe}
 if kind=='tcc':
  obj=d/(name+'.o')
  rr=run([TCC,'-std=c11','-I'+str(ROOT/'tcc-shim'),'-c',str(src),'-o',str(obj)],env=e,timeout=90)
  if rr['code']!=0: raise RuntimeError(rr['out']+rr['err'])
  if obj.exists(): files[obj.name]=obj.stat().st_size
 if kind=='ftlc':
  obj=d/(name+'.o')
  rr=run([FTL,'--cache=off','-std=c11',opt,'-D__ANDROID__=1','-c',str(src),'-o',str(obj)],env=e,timeout=90)
  if obj.exists(): files[obj.name]=obj.stat().st_size
 r['saved_artifacts']=files
 r['saved_artifacts_exit']=res['code']
 print(name,label,res['code'],files, (res['err'][:300] if res['code'] else ''),flush=True)

(ROOT/'full-results.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
cache=ROOT/'msvc-env.json'
if cache.exists(): cache.unlink()
