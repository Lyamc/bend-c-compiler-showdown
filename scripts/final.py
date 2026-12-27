
import json,os,csv
from pathlib import Path
ROOT=Path(os.environ.get('BEND_BENCH_ROOT') or (Path(os.environ['TEMP'])/'bend-compiler-bench'))
rows=json.loads((ROOT/'full-results.json').read_text())

def K(x): return f'{x/1024:.1f}'
def M(x): return f'{x/1048576:.1f}'

out=['TCC has only one default, non-optimizing build. The same TCC measurements appear in both the optimized and unoptimized tables for comparison.','']
csvrows=[]
for group,title in [(True,'Optimized builds'),(False,'Unoptimized builds')]:
 subset=[r for r in rows if r['config']=='tcc-default' or (r['config'] in ['clang-O3','gcc-O3','msvc-O2','ftlc-O3'])==group]
 programs=['hello','bitonic','mandelbrot','lexer']
 order=['clang','gcc','msvc','ftlc','tcc']
 subset.sort(key=lambda r:(programs.index(r['program']),order.index(r['config'].split('-')[0])))
 out += [f'### {title}: time, size, and build assets','',
 '| Program | Compiler | Compile ms | Execute ms | EXE KiB | EXE + required runtime DLLs KiB | Generated C KiB | Object KiB | Normal build assets KiB | Output |',
 '|---|---|---:|---:|---:|---:|---:|---:|---:|---|']
 for r in subset:
  name=r['program']; kind=r['config'].split('-')[0]
  saved=r['saved_artifacts']
  obj=sum(v for p,v in saved.items() if p.endswith(('.o','.obj')))
  # Normal-build intermediates. Exclude duplicate atomic-write staging copies.
  if kind=='clang':
   inter=obj+r['deps']['binary']
  elif kind=='gcc':
   inter=obj+sum(v for p,v in r['assets'].items() if p.endswith('.s'))
  elif kind=='msvc':
   inter=r['intermediate_bytes']
  elif kind=='ftlc':
   inter=r['deps']['binary']
  elif kind=='tcc':
   inter=r['intermediate_bytes']
  r['normal_intermediates']=inter
  r['normal_build_assets']=r['generated_c']+inter
  d=r['deps']; e=r.get('execution')
  ex=f"{e['wall']*1000:.1f}" if e else 'crash'
  if r['match']:
   output='match: '+r['output'].replace('\n',' ')
  elif 'sig=11' in r.get('error',''):
   output='SIGSEGV'
  elif isinstance(r.get('exit'),int):
   output=f"runtime failed (0x{r['exit'] & 0xffffffff:08X})"
  else:
   output=r['status']
  out.append(f"| {name} | {r['config']} | {r['compile']['wall']*1000:.1f} | {ex} | {K(d['binary'])} | {K(d['with_redistributable'])} | {K(r['generated_c'])} | {K(obj)} | {K(r['normal_build_assets'])} | {output} |")
 out += ['',f'### {title}: CPU and memory','',
 '| Program | Compiler | Compile peak WS MiB | Compile peak commit MiB | Compile CPU ms | Compile CPU % | Execute peak WS MiB | Execute peak commit MiB | Execute CPU ms | Execute CPU % |',
 '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 for r in subset:
  c=r['compile']; e=r.get('execution')
  tail=f"{M(e['memory'])} | {M(e['peak_commit'])} | {e['cpu']*1000:.1f} | {e['cpu_core_pct']:.0f}%" if e else '— | — | — | —'
  out.append(f"| {r['program']} | {r['config']} | {M(c['memory'])} | {M(c['peak_commit'])} | {c['cpu']*1000:.1f} | {c['cpu_core_pct']:.0f}% | {tail} |")
 out.append('')

for r in rows:
 c=r['compile']; e=r.get('execution',{}); d=r['deps']
 flat=dict(program=r['program'],compiler=r['config'],status=r['status'],output=r.get('output',''),matches_clang=r['match'],
 object_bytes=sum(v for p,v in r['saved_artifacts'].items() if p.endswith(('.o','.obj'))),
 compile_ms=round(c['wall']*1000,3),execute_ms=round(e['wall']*1000,3) if e else '',
 executable_bytes=d['binary'],executable_plus_redistributable_dlls_bytes=d['with_redistributable'],
 executable_plus_direct_runtime_dlls_including_ucrt_bytes=d['with_all_runtimes'],
 generated_c_bytes=r['generated_c'],normal_build_assets_bytes=r['normal_build_assets'],
 compile_peak_working_set_bytes=c['memory'],compile_peak_commit_bytes=c['peak_commit'],
 compile_cpu_ms=round(c['cpu']*1000,3),compile_cpu_percent_one_core=round(c['cpu_core_pct'],2),
 compile_cpu_percent_machine=round(c['cpu_machine_pct'],2),
 execute_peak_working_set_bytes=e.get('memory',''),execute_peak_commit_bytes=e.get('peak_commit',''),
 execute_cpu_ms=round(e['cpu']*1000,3) if e else '',
 execute_cpu_percent_one_core=round(e['cpu_core_pct'],2) if e else '',
 execute_cpu_percent_machine=round(e['cpu_machine_pct'],2) if e else '')
 csvrows.append(flat)
with (ROOT/'results.csv').open('w',newline='',encoding='utf8') as f:
 w=csv.DictWriter(f,fieldnames=list(csvrows[0])); w.writeheader(); w.writerows(csvrows)
(ROOT/'report.md').write_text('\n'.join(out),encoding='utf8')
print('\n'.join(out))
print('DEPENDENCY PATTERNS')
for kind in ['clang','gcc','msvc','ftlc','tcc']:
 pats=set()
 for r in rows:
  if r['config'].startswith(kind):
   pats.add(tuple(sorted(r['deps']['runtime_dlls'])))
 print(kind,pats)

(ROOT/'full-results.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
