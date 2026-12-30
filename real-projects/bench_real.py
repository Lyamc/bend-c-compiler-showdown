import sys, os, csv, json, time, shutil, subprocess, statistics, ctypes, tempfile
from pathlib import Path
sys.path.insert(0, r'C:\Users\Lyam\AppData\Local\Temp\bend-project-benchmarks')
from metrics import measured

ROOT = Path(r'C:\Users\Lyam\AppData\Local\Temp\bend-real-projects-20261229')
for n in ['logs', 'tmp', 'runtime', 'generated', 'artifacts']:
    (ROOT / n).mkdir(parents=True, exist_ok=True)
tempfile.tempdir = str(ROOT / 'tmp')
ctypes.windll.kernel32.SetErrorMode(0x0001 | 0x0002 | 0x8000)

BEND  = r'C:\tools\bun\bin\bend.exe'
FTL   = r'C:\Users\Lyam\AppData\Local\Temp\bend-compiler-bench-unified\ftlc-0.5.4.exe'
CLANG = r'C:\tools\llvm\bin\clang.exe'

P = {
    'bend-sdf-ui': Path(r'C:\Build\bend\blib\bend-sdf-ui'),
    'bread': Path(r'C:\Build\bend\bread'),
    'bplay': Path(r'C:\Build\bend\bplay'),
    'bfin': Path(r'C:\Build\bend\bfin'),
    'bscada': Path(r'C:\Build\bend\bscada'),
    'bcbas': Path(r'C:\Build\bend\blib\bcbas'),
}
T = {
    'sdf-focus': ('bend-sdf-ui', 'examples/focus_clip.bend'),
    'sdf-depth3d': ('bend-sdf-ui', 'examples/depth3d.bend'),
    'bread-ui': ('bread', 'app/android_ui.bend'),
    'bplay-engine': ('bplay', 'core/engine_loop.bend'),
    'bfin-cli': ('bfin', 'clients/bfin_cli.bend'),
    'bfin-main': ('bfin', 'main.bend'),
    'bscada-check': ('bscada', 'bend/check.bend'),
    'bscada-serve': ('bscada', 'bend/serve.bend'),
    'bcbas-cli': ('bcbas', 'apps/cli.bend'),
    'bcbas-test': ('bcbas', 'apps/test.bend'),
}

BASE = {k.upper(): v for k, v in os.environ.items()}
BASE.update(BEND_NO_TELEMETRY='1', FTLC_CACHE='0', FTLC_CACHE_DIR=str(ROOT / 'ftlc-cache'),
            TEMP=str(ROOT / 'tmp'), TMP=str(ROOT / 'tmp'), TMPDIR=str(ROOT / 'tmp'), NO_COLOR='1')
for x in ['BENDRTS', 'FTLC_JOBS', 'FTLC_THREADS']:
    BASE.pop(x, None)

vc = r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat'
v = subprocess.run('cmd.exe /d /s /c ""' + vc + '" >nul && set"', capture_output=True, text=True, errors='replace', creationflags=subprocess.CREATE_NO_WINDOW)
MS = dict(BASE)
for line in v.stdout.splitlines():
    if '=' in line and not line.startswith('='):
        a, b = line.split('=', 1)
        if a.upper() in ('INCLUDE', 'LIB', 'LIBPATH', 'PATH', 'VCINSTALLDIR', 'WINDOWSSDKDIR', 'WINDOWSSDKVERSION', 'UNIVERSALCRTSDKDIR', 'UCRTVERSION', 'VCTOOLSINSTALLDIR'):
            MS[a.upper()] = b
MS['TEMP'] = MS['TMP'] = MS['TMPDIR'] = str(ROOT / 'tmp')
print('vcvars ok' if 'INCLUDE' in MS else 'VCVARS FAILED', flush=True)

WINLIBS = ['-lws2_32', '-luser32', '-lgdi32', '-lwinmm', '-lole32', '-lbcrypt', '-lcrypt32']
RESULTS = []
CSV = ROOT / ('results-' + (sys.argv[1] if len(sys.argv) > 1 else 'all') + '.csv')

def save():
    fields = ['target', 'project', 'phase', 'compiler', 'optimization', 'status', 'runs', 'median_seconds', 'min_seconds', 'max_seconds', 'peak_working_set_mib', 'size_bytes', 'exit_code', 'verified', 'note', 'out', 'err', 'samples']
    with CSV.open('w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(RESULTS)
    (ROOT / 'results.json').write_text(json.dumps(RESULTS, indent=1), encoding='utf8')

def bench(target, phase, compiler, opt, make, output=None, timeout=90, env=None, cwd=None, verify=None, reps=3, note='', slow=8):
    label = f'{target}-{phase}-{compiler}-{opt}'.replace(' ', '')
    runs = []
    for i in range(reps):
        d = ROOT / 'artifacts' / label
        d.mkdir(parents=True, exist_ok=True)
        if output and Path(output).exists():
            Path(output).unlink()
        e = dict(env or BASE)
        spec = make(d, e, i)
        steps = spec if isinstance(spec, list) and spec and isinstance(spec[0], list) else [spec]
        total = 0; parts = []; status = 'ok'
        for cmd in steps:
            cmd = [str(x) for x in cmd]
            rem = timeout - total
            if rem <= 0:
                status = 'timeout'; break
            r = measured(cmd, e, cwd or d, timeout=rem)
            total += r['wall']; parts.append(r)
            if r['code'] == 'timeout': status = 'timeout'; break
            if r['code'] != 0: status = 'failed'; break
        out = ''.join(r['out'] for r in parts)
        err = ''.join(r['err'] for r in parts)
        code = parts[-1]['code'] if parts else 'error'
        verified = None
        if verify and status != 'timeout':
            verified = bool(verify(code, out, err))
            status = 'ok' if verified else 'failed'
        size = Path(output).stat().st_size if output and Path(output).exists() and status == 'ok' else None
        runs.append(dict(status=status, code=code, seconds=total,
                   peak_working_set_mib=max((r['max_process_peak_ws'] for r in parts), default=0) / 1048576,
                   size_bytes=size, verified=verified, stdout=out, stderr=err))
        if status != 'ok' or total > slow:
            break
    okruns = [r for r in runs if r['status'] == 'ok'] or runs
    med = lambda k: statistics.median(r[k] for r in okruns)
    last = runs[-1]
    res = dict(target=target, project=T[target][0], phase=phase, compiler=compiler, optimization=opt,
               status=last['status'], runs=len(runs), median_seconds=round(med('seconds'), 4),
               min_seconds=round(min(r['seconds'] for r in okruns), 4), max_seconds=round(max(r['seconds'] for r in okruns), 4),
               peak_working_set_mib=round(med('peak_working_set_mib'), 1),
               size_bytes=last['size_bytes'], exit_code=last['code'],
               verified=last['verified'], note=note,
               out=(last['stdout'] or '').strip()[:300].replace(chr(10),' | '), err=(last['stderr'] or '').strip()[:600].replace(chr(10),' | '),
               samples=[round(r['seconds'], 4) for r in runs])
    RESULTS.append(res); save()
    print(f'{label:40s} | {res["status"]:7s} | {res["median_seconds"]:8.3f}s | {res["peak_working_set_mib"]:8.1f} MiB | sz={res["size_bytes"]} | ver={res["verified"]} | n={res["runs"]}', flush=True)
    if res['status'] != 'ok':
        print('  ERR:', ((last['stderr'] or '') + ' ' + (last['stdout'] or '')).strip()[:500].replace(chr(10), ' | '), flush=True)
    return res

def src(target):
    return ROOT / 'generated' / (target + '.c')

def generate(target):
    proj, entry = T[target]; out = src(target)
    r = bench(target, 'generate', 'bend', '', lambda d, e, i: [BEND, entry, '-o', out], out, timeout=240, cwd=P[proj], reps=1)
    return r['status'] == 'ok'

def binary(target, compiler, opt):
    d = ROOT / 'artifacts' / f'{target}-compile-{compiler}-{opt}'
    d.mkdir(parents=True, exist_ok=True)
    return d / (target + '.exe')

def compile_(target, compiler, opt, timeout=120, reps=3):
    out = binary(target, compiler, opt)
    c = src(target)
    if target == 'bplay-engine':
        c = ROOT / 'generated' / 'bplay-smoke.c'
    if target == 'bread-ui':
        if compiler == 'ftlc':
            cmd = [FTL, '--cache=off', opt, '-Dmain=bread_ui_main', c, P['bread'] / 'windows' / 'bread_win_host.c', '-o', out]
            return bench(target, 'compile', compiler, opt, lambda d, e, i: cmd, out, timeout=timeout, env=BASE, reps=reps)
        def make_bread(d, e, i):
            return [
                [CLANG, '--target=x86_64-pc-windows-msvc', '-std=c11', opt, '-Dmain=bread_ui_main', '-c', c, '-o', d / 'bread_ui.o'],
                [CLANG, '--target=x86_64-pc-windows-msvc', '-std=c11', opt, '-c', P['bread'] / 'windows' / 'bread_win_host.c', '-o', d / 'bread_host.o'],
                [CLANG, '--target=x86_64-pc-windows-msvc', opt, d / 'bread_ui.o', d / 'bread_host.o', '-Wl,/STACK:268435456', '-o', out] + WINLIBS + ['-lshell32'],
            ]
        return bench(target, 'compile', compiler, opt, make_bread, out, timeout=timeout, env=MS, reps=reps)
    if compiler == 'ftlc':
        cmd = [FTL, '--cache=off', opt, c, '-o', out]; env = BASE
    else:
        cmd = [CLANG, '--target=x86_64-pc-windows-msvc', '-std=c11', opt, c, '-Wl,/STACK:268435456', '-o', out] + WINLIBS
        env = MS
    return bench(target, 'compile', compiler, opt, lambda d, e, i: cmd, out, timeout=timeout, env=env, reps=reps)

def execute(target, compiler, opt, args=None, cwd=None, verify=None, timeout=30, env=None, reps=3, note=''):
    exe = binary(target, compiler, opt)
    def make(d, e, i):
        rt = ROOT / 'runtime' / f'{target}-{compiler}-{opt}'
        if rt.exists(): shutil.rmtree(rt)
        rt.mkdir(parents=True)
        (rt / 'out').mkdir(parents=True, exist_ok=True)
        if target == 'bplay-engine':
            cf = rt / 'commands.txt'
            cf.write_text('\n'.join(['ping','shares.list','history.list','playlist.list','browse\tfile:///media/a.mkv','__quit']), encoding='utf8')
            data = rt / 'data'; data.mkdir()
            e['BPLAY_SMOKE_CMDS'] = str(cf); e['BPLAY_DATA'] = str(data)
        if env:
            e.update(env)
        return [exe] + list(args or [])
    return bench(target, 'execute', compiler, opt, make, timeout=timeout, cwd=cwd or (ROOT / 'runtime' / f'{target}-{compiler}-{opt}'), verify=verify, reps=reps, note=note, env=None, slow=1e9)

def v_sdf(code, out, err): return code == 0 and 'FOCUS+CLIP+SCROLL PASS' in out
def v_depth(code, out, err): return code == 0 and 'DEPTH3D PASS' in out
def v_bfin(code, out, err): return code == 2 and 'usage: bfin_cli <host:port> <user> <pw>' in out + err
def v_check(code, out, err): return code == 0 and out.splitlines() == ['JSON OK', 'STATION OK']
def v_bplay(code, out, err):
    replies = [l for l in out.splitlines() if l.startswith('REPLY ')]
    return code == 0 and len(replies) == 6 and '"ok":true' in replies[0]

which = sys.argv[1] if len(sys.argv) > 1 else 'all'

if which in ('all', 'small'):
    for t, ver in [('sdf-focus', v_sdf), ('sdf-depth3d', v_depth), ('bfin-cli', v_bfin), ('bscada-check', v_check)]:
        if generate(t):
            for comp in ['ftlc', 'clang']:
                r = compile_(t, comp, '-O3')
                if r['status'] == 'ok':
                    execute(t, comp, '-O3', verify=ver)

if which in ('all', 'bcbas'):
    if generate('bcbas-cli'):
        for comp in ['ftlc', 'clang']:
            compile_( 'bcbas-cli', comp, '-O3')
    if generate('bcbas-test'):
        for comp in ['ftlc', 'clang']:
            compile_('bcbas-test', comp, '-O3')

if which in ('all', 'bplay'):
    if generate('bplay-engine'):
        combined = ROOT / 'generated' / 'bplay-smoke.c'
        combined.write_bytes(src('bplay-engine').read_bytes() + b'\n' + (P['bplay'] / 'tools' / 'native_smoke' / 'engine_stub.c').read_bytes())
        for comp, opt in [('ftlc', '-O0'), ('clang', '-O0'), ('ftlc', '-O1'), ('clang', '-O1')]:
            r = compile_('bplay-engine', comp, opt, timeout=120)
            if r['status'] == 'ok':
                execute('bplay-engine', comp, opt, verify=v_bplay)

if which in ('all', 'bread'):
    if generate('bread-ui'):
        for comp in ['ftlc', 'clang']:
            compile_('bread-ui', comp, '-O1')

if which in ('all', 'serve'):
    if generate('bscada-serve'):
        for comp in ['ftlc', 'clang']:
            compile_('bscada-serve', comp, '-O0')

if which in ('all', 'bfinmain'):
    if generate('bfin-main'):
        for comp in ['ftlc', 'clang']:
            compile_('bfin-main', comp, '-O0', timeout=120, reps=1)

print('DONE', which, flush=True)
