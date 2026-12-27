
from metrics import *
from compat import adapt
from tcccompat import adapt_tcc
import psutil

configs=[
 ('clang-O3','clang','-O3'),
 ('gcc-O3','gcc','-O3'),
 ('msvc-O2','msvc','/O2'),
 ('ftlc-O3','ftlc','-O3'),
 ('tcc-default','tcc',''),
 ('clang-O0','clang','-O0'),
 ('gcc-O0','gcc','-O0'),
 ('msvc-Od','msvc','/Od'),
 ('ftlc-O0','ftlc','-O0'),
]
programs=['hello','bitonic','mandelbrot','lexer']
WORK=ROOT/'measured'
WORK.mkdir(exist_ok=True)

def norm(s): return s.replace('\r\n','\n').strip()

def is_ucrt(n):
 n=n.lower()
 return n.startswith('api-ms-win-crt-') or n in ('ucrtbase.dll','ucrtbased.dll')

def is_runtime(n):
 n=n.lower()
 return is_ucrt(n) or n.startswith(('libwinpthread','libgcc','libstdc++','vcruntime','msvcp','msvcr','concrt','vccorlib','libomp','libclang')) or n=='msvcrt.dll'

def locate(n,e,exe):
 dirs=[str(exe.parent),r'C:\msys64\ucrt64\bin']+e.get('PATH','').split(';')+[os.path.join(os.environ.get('SystemRoot',r'C:\Windows'),'System32')]
 for d in dirs:
  p=Path(d)/n
  try:
   if p.is_file(): return p
  except OSError: pass
 return None

def dependencies(exe,e):
 info=pe(exe)
 runtime={}
 system=[]
 seen=set()
 queue=list(info['imports'])
 sysdir=Path(os.environ.get('SystemRoot',r'C:\Windows'))/'System32'
 while queue:
  n=queue.pop(0); low=n.lower()
  if low in seen: continue
  seen.add(low)
  if is_runtime(low):
   if is_ucrt(low):
    p=sysdir/'ucrtbase.dll'
    key='ucrtbase.dll'
    category='ucrt'
   else:
    p=locate(n,e,exe); key=low
    category='system-crt' if low=='msvcrt.dll' else 'redistributable'
   if key not in runtime:
    runtime[key]=dict(path=str(p) if p else None,size=p.stat().st_size if p and p.exists() else 0,category=category)
    if p and p.exists() and category!='ucrt':
     try: queue.extend(pe(p)['imports'])
     except Exception: pass
  else:
   system.append(n)
 size=exe.stat().st_size
 redist=sum(v['size'] for v in runtime.values() if v['category']=='redistributable')
 allrt=sum(v['size'] for v in runtime.values())
 return dict(**info,runtime_dlls=runtime,system_dlls=system,binary=size,
             with_redistributable=size+redist,with_all_runtimes=size+allrt)

def loaded(exe,e):
 args=[str(exe),'+RTS','--gpu','off','--threads','8','-RTS']
 p=subprocess.Popen(args,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=e,cwd=str(exe.parent))
 found={}
 try:
  pp=psutil.Process(p.pid)
  start=time.perf_counter()
  while p.poll() is None and time.perf_counter()-start<15:
   try:
    for m in pp.memory_maps():
     if m.path.lower().endswith('.dll'):
      found[Path(m.path).name.lower()]=m.path
   except (psutil.Error,OSError): pass
   time.sleep(.002)
 finally:
  if p.poll() is None: p.kill()
  p.wait()
 return found

def summarize(rs):
 keys=['wall','cpu','cpu_core_pct','cpu_machine_pct','peak_ws','max_process_peak_ws','peak_commit']
 d={key:statistics.median(r[key] for r in rs) for key in keys}
 d['memory']=statistics.median(max(r['peak_ws'],r['max_process_peak_ws']) for r in rs)
 d['processes']=max(r['processes'] for r in rs)
 d['observed']=min(r['observed'] for r in rs)
 d['process_names']=sorted(set(n for r in rs for n in r['process_names']))
 return d

results=[]
def save():
 (ROOT/'full-results.json').write_text(json.dumps(results,indent=2),encoding='utf8')

for name in programs:
 for label,kind,opt in configs:
  d=WORK/(name+'-'+label)
  if d.exists(): shutil.rmtree(d)
  d.mkdir()
  tmp=d/'tmp'; tmp.mkdir()
  src=d/(name+'.c')
  original=adapt(name) if kind=='msvc' else adapt_tcc(name) if kind=='tcc' else ROOT/(name+'.c')
  shutil.copy2(original,src)
  exe=d/(name+'.exe')
  extra=['/fp:precise','/wd4068'] if kind=='msvc' else []
  if kind=='ftlc': extra=['--cache=off']
  cmd=command(kind,opt,src,exe,extra)
  e=envfor(kind)
  for key in ['TMP','TEMP','TMPDIR']: e[key]=str(tmp)
  row=dict(program=name,config=label,command=cmd)
  compiles=[]; assets={}; failed=False
  for i in range(2):
   for p in d.iterdir():
    if p.is_file() and p!=src: p.unlink()
   for p in tmp.iterdir():
    if p.is_dir(): shutil.rmtree(p)
    else: p.unlink()
   r=measured(cmd,e,d,timeout=90,scan=[d])
   compiles.append(r)
   for p,size in r['artifacts'].items():
    pp=Path(p)
    if pp!=exe:
     rel=str(pp.relative_to(d))
     assets[rel]=max(assets.get(rel,0),size)
   if r['code']!=0:
    failed=True
    row.update(status='compile failed',error=r['out']+r['err'])
    break
  row['compile']=summarize(compiles)
  row['compile_samples']=[{k:v for k,v in r.items() if k!='artifacts'} for r in compiles]
  row['assets']=assets
  row['generated_c']=src.stat().st_size
  row['intermediate_bytes']=sum(v for p,v in assets.items() if p!=src.name)
  row['build_assets']=sum(assets.values())
  if not failed:
   row['deps']=dependencies(exe,e)
   row['retained']={str(p.relative_to(d)):p.stat().st_size for p in d.rglob('*') if p.is_file() and p!=exe}
   args=[str(exe),'+RTS','--gpu','off','--threads','8','-RTS']
   runs=[]
   for i in range(4):
    r=measured(args,e,d,timeout=15)
    if i==0: row['output']=norm(r['out'])
    if r['code']!=0:
     row.update(status='runtime failed',error=(r['out']+'\n'+r['err']).strip(),exit=r['code'],failed_run={k:v for k,v in r.items() if k!='artifacts'})
     failed=True
     break
    if norm(r['out'])!=row['output']:
     row.update(status='inconsistent output'); failed=True; break
    if i>0: runs.append(r)
   if not failed:
    row.update(status='ok',execution=summarize(runs),execution_samples=[{k:v for k,v in r.items() if k!='artifacts'} for r in runs])
   if name=='mandelbrot' and label.endswith(('O3','O2','default')):
    row['loaded_dlls']=loaded(exe,e)
  base=next((x for x in results if x['program']==name and x['config']=='clang-O3'),row)
  row['match']=row['status']=='ok' and row.get('output')==base.get('output')
  results.append(row); save()
  print(name,label,row['status'],'match',row['match'],flush=True)

cache=ROOT/'msvc-env.json'
if cache.exists(): cache.unlink()
print('DONE',flush=True)
