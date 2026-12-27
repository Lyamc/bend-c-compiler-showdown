
import os, sys, subprocess, time, json, re, statistics, ctypes, shutil
from pathlib import Path

ROOT = Path(os.environ.get('BEND_BENCH_ROOT') or (Path(os.environ['TEMP']) / 'bend-compiler-bench'))
os.chdir(ROOT)
ctypes.windll.kernel32.SetErrorMode(0x0001 | 0x0002 | 0x8000)

def run(cmd, timeout=60, env=None):
    t = time.perf_counter()
    try:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
        try:
            out, err = p.communicate(timeout=timeout)
            code = p.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            out, err = p.communicate()
            code = 'timeout'
    except Exception as e:
        return dict(code='error', time=time.perf_counter()-t, out='', err=str(e))
    return dict(code=code,time=time.perf_counter()-t,out=out.decode('utf8','replace'),err=err.decode('utf8','replace'))

def msvc_env():
    cache=ROOT/'msvc-env.json'
    vc=r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat'
    p=subprocess.run('cmd.exe /d /s /c ""'+vc+'" >nul && set"',capture_output=True,text=True,errors='replace')
    env={}
    for line in p.stdout.splitlines():
        if '=' in line and not line.startswith('='):
            k,v=line.split('=',1); env[k.upper()]=v
    if 'INCLUDE' not in env:
        raise RuntimeError('vcvars failed: '+p.stdout+p.stderr)
    return env

BASE=dict((k.upper(),v) for k,v in os.environ.items())
BASE['BEND_NO_TELEMETRY']='1'
BASE.pop('BENDRTS',None)
MS=msvc_env()
MS['BEND_NO_TELEMETRY']='1'
MS.pop('BENDRTS',None)

CLANG=shutil.which('clang')
GCC=r'C:\msys64\ucrt64\bin\gcc.exe'
TCC=os.environ.get('BEND_TCC') or (str(ROOT/'TCC'/'tcc.exe') if (ROOT/'TCC'/'tcc.exe').is_file() else r'C:\tools\tcc\tcc.exe')
CL=r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe'
FTL=str(ROOT/'ftlc.exe')
LIBS=['-lws2_32','-luser32','-lgdi32','-lwinmm','-lbcrypt']

def envfor(kind):
    e=dict(MS if kind in ('clang','msvc') else BASE)
    if kind=='gcc':
        e['PATH']=r'C:\msys64\ucrt64\bin;'+e.get('PATH','')
    e['FTLC_CACHE_DIR']=str(ROOT/'ftlc-cache')
    return e

def command(kind,opt,src,exe,extra=[]):
    src=str(src); exe=str(exe)
    if kind=='clang':
        return [CLANG,'-std=c11',opt,src,'-Wl,/STACK:268435456']+extra+['-o',exe]
    if kind=='gcc':
        return [GCC,'-std=c11',opt,src,'-Wl,--stack,268435456']+LIBS+extra+['-o',exe]
    if kind=='tcc':
        shim=str(ROOT/'tcc-shim')
        return [TCC,'-std=c11','-I'+shim,'-L'+shim,src,'-Wl,--stack=268435456']+LIBS+extra+['-o',exe]
    if kind=='msvc':
        return [CL,'/nologo','/std:c11','/experimental:c11atomics',opt,'/TC',src,
                '/Fo'+str(Path(exe).with_suffix('.obj')),'/Fe'+exe]+extra+[
                '/link','/STACK:268435456','ws2_32.lib','user32.lib','gdi32.lib','winmm.lib','bcrypt.lib']
    if kind=='ftlc':
        return [FTL,'-std=c11',opt,'-D__ANDROID__=1',src]+extra+['-o',exe]
    raise ValueError(kind)

def report(label,r,limit=3500):
    print('###',label,'exit=',r['code'],'time=%.3f'%r['time'],flush=True)
    text=(r['out']+'\n'+r['err']).strip()
    if text:
        print(text[:limit],flush=True)
        if len(text)>limit: print('...[truncated %d chars]...'%(len(text)-limit),flush=True)

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'probe'
    if mode=='prepare':
        specs={
          'hello':(r'C:\Build\bend-wincheck\demos\io_hello_world\main.bend',None,None),
          'parsum':(r'C:\Build\bend-wincheck\demos\pure_par_sum\main.bend','sum!(16n, 0n)','sum!(22n, 0n)'),
          'bitonic':(r'C:\Build\bend-wincheck\bench\runtime\tree-bitonic\main.bend','bsort!(23n,','bsort!(16n,'),
          'mandelbrot':(r'C:\Build\bend-wincheck\bench\runtime\mandelbrot\main.bend','rend!(18n, its())','rend!(12n, its())'),
          'lexer':(r'C:\Build\bend-wincheck\bench\runtime\lexer\main.bend','batch!(size.big(), 0)','batch!(17n, 0)'),
        }
        bend=shutil.which('bend.exe') or shutil.which('bend')
        for name,(path,a,b) in specs.items():
            text=Path(path).read_text(encoding='utf8')
            if a:
                assert a in text,(name,a)
                text=text.replace(a,b)
            (ROOT/(name+'.bend')).write_text(text,encoding='utf8')
            r=run([bend,str(ROOT/(name+'.bend')),'-o',str(ROOT/(name+'.c'))],env=BASE)
            report('generate '+name,r)
    elif mode=='probe':
        name=sys.argv[2] if len(sys.argv)>2 else 'hello'
        kinds=sys.argv[3].split(',') if len(sys.argv)>3 else ['clang','gcc','tcc','msvc','ftlc']
        for kind in kinds:
            opt={'clang':'-O3','gcc':'-O3','tcc':'','msvc':'/O2','ftlc':'-O3'}[kind]
            exe=ROOT/(name+'-'+kind+'.exe')
            if exe.exists(): exe.unlink()
            cmd=command(kind,opt,ROOT/(name+'.c'),exe)
            print('CMD',subprocess.list2cmdline(cmd),flush=True)
            r=run(cmd,timeout=90,env=envfor(kind))
            (ROOT/(name+'-'+kind+'.log')).write_text(r['out']+r['err'],encoding='utf8')
            report(kind+' compile',r)
            if r['code']==0:
                report(kind+' run',run([str(exe)],timeout=10,env=envfor(kind)))
