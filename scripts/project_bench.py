import sys, os, csv, json, time, shutil, hashlib, subprocess, statistics, ctypes, tempfile
from pathlib import Path
sys.path.insert(0, r'C:\Users\Lyam\AppData\Local\Temp\bend-project-benchmarks')
from metrics import measured

ROOT = Path(r'C:\Users\Lyam\AppData\Local\Temp\bend-project-benchmarks-ftlc054')
ROOT.mkdir(exist_ok=True)
for n in ['logs', 'tmp', 'runtime', 'generated', 'artifacts']:
    (ROOT / n).mkdir(exist_ok=True)
tempfile.tempdir = str(ROOT / 'tmp')
ctypes.windll.kernel32.SetErrorMode(0x0001 | 0x0002 | 0x8000)

BEND  = r'C:\tools\bun\bin\bend.exe'
FTLC_VER = os.environ.get('BENCH_FTLC_VER', '0.5.4')
FTL   = os.environ.get('BENCH_FTLC') or r'C:\Users\Lyam\AppData\Local\Temp\bend-compiler-bench-unified\ftlc-0.5.4.exe'
CLANG = r'C:\tools\llvm\bin\clang.exe'
NDK   = r'C:\Users\Lyam\AppData\Local\Android\Sdk\ndk\27.2.12479018\toolchains\llvm\prebuilt\windows-x86_64\bin\clang.exe'

P = {
    'bend-sdf-ui': Path(r'C:\Build\bend\blib\bend-sdf-ui'),
    'bread': Path(r'C:\Build\bend\bread'),
    'bplay': Path(r'C:\Build\bend\bplay'),
    'bfin': Path(r'C:\Build\bend\bfin'),
    'bac-simulate': Path(r'C:\Build\bend\bac-simulate'),
    'std': Path(r'C:\Users\Lyam\AppData\Local\Temp\bend-compiler-bench-unified'),
}
T = {
    'sdf-focus': ('bend-sdf-ui', 'examples/focus_clip.bend'),
    'sdf-native': ('bend-sdf-ui', 'examples/native_app.bend'),
    'bread-ui': ('bread', 'app/android_ui.bend'),
    'bplay-engine': ('bplay', 'core/engine_loop.bend'),
    'bfin-cli': ('bfin', 'clients/bfin_cli.bend'),
    'bfin-main': ('bfin', 'main.bend'),
    'bac-check': ('bac-simulate', 'bend/check.bend'),
    'bac-serve': ('bac-simulate', 'bend/serve.bend'),
    'bitonic': ('std', 'bitonic.bend'),
    'mandelbrot': ('std', 'mandelbrot.bend'),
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

WINLIBS = ['-lws2_32', '-luser32', '-lgdi32', '-lwinmm', '-lole32', '-lbcrypt', '-lcrypt32']
ANDLIBS = ['-landroid', '-lm', '-ldl', '-llog', '-lEGL', '-lGLESv3']
RESULTS = []

def save():
    fields = ['target', 'project', 'phase', 'compiler', 'optimization', 'status', 'runs', 'median_seconds', 'peak_working_set_mib', 'size_bytes', 'exit_code', 'verified', 'note', 'out', 'err']
    with (ROOT / ('results-' + FTLC_VER + '.csv')).open('w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(RESULTS)

def bench(target, phase, compiler, opt, make, output=None, timeout=90, env=None, cwd=None, verify=None, reps=3, note=''):
    label = f'{target}-{phase}-{compiler}-{opt}'.replace(' ', '')
    runs = []
    for i in range(reps):
        d = ROOT / 'artifacts' / label
        d.mkdir(parents=True, exist_ok=True)
        if output and Path(output).exists() and phase != 'android-patch':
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
        run = dict(status=status, code=code, seconds=total,
                   peak_working_set_mib=max((r['max_process_peak_ws'] for r in parts), default=0) / 1048576,
                   size_bytes=size, verified=verified, stdout=out[:400], stderr=err[:400])
        runs.append(run)
        if status != 'ok' or total > 8:
            break
    med = lambda k: statistics.median(r[k] for r in runs)
    res = dict(target=target, project=T[target][0], phase=phase, compiler=(compiler + '-' + FTLC_VER) if compiler == 'ftlc' else compiler, optimization=opt,
               status=runs[-1]['status'], runs=len(runs), median_seconds=round(med('seconds'), 4),
               peak_working_set_mib=round(med('peak_working_set_mib'), 1),
               size_bytes=runs[-1]['size_bytes'], exit_code=runs[-1]['code'],
               verified=runs[-1]['verified'], note=note, out=(runs[-1]['stdout'] or '').strip()[:200].replace(chr(10),' | '), err=(runs[-1]['stderr'] or '').strip()[:200].replace(chr(10),' | '))
    RESULTS.append(res); save()
    print(f'{label:38s} | {res["status"]:7s} | {res["median_seconds"]:7.3f}s | {res["peak_working_set_mib"]:7.1f} MiB | sz={res["size_bytes"]} | ver={res["verified"]}', flush=True)
    if res['status'] != 'ok':
        print('  ERR:', (runs[-1]['stderr'] or runs[-1]['stdout']).strip()[:300], flush=True)
    return res

def src(target, android=False):
    return ROOT / 'generated' / (target + ('-android' if android else '') + '.c')

def generate(target, android=False, reps=1):
    proj, entry = T[target]; out = src(target, android)
    cmd = [BEND, entry] + (['--target', 'android'] if android else []) + ['-o', out]
    r = bench(target, 'generate-android' if android else 'generate', 'bend', '', lambda d, e, i: cmd, out, timeout=180, cwd=P[proj], reps=reps)
    return r['status'] == 'ok'

def binary(target, compiler, opt):
    d = ROOT / 'artifacts' / f'{target}-compile-{compiler}-{opt}'
    d.mkdir(parents=True, exist_ok=True)
    if compiler == 'ndk':
        name = {'sdf-native': 'libsdf_native.so', 'bread-ui': 'libbreadui.so', 'bplay-engine': 'libbplay_engine.so'}[target]
        return d / name
    return d / (target + '.exe')

def compile_(target, compiler, opt, timeout=90, reps=3):
    out = binary(target, compiler, opt)
    c = src(target, compiler == 'ndk')
    if target == 'bplay-engine' and compiler != 'ndk':
        c = ROOT / 'generated' / 'bplay-smoke.c'
    if compiler == 'ftlc':
        cmd = [FTL, '--cache=off', opt, c, '-o', out]; env = BASE
    elif compiler == 'clang':
        cmd = [CLANG, '--target=x86_64-pc-windows-msvc', '-std=c11', opt]
        libs = list(WINLIBS)
        if target == 'bread-ui':
            def make_bread(d, e, i):
                return [
                    [CLANG, '--target=x86_64-pc-windows-msvc', '-std=c11', opt, '-Dmain=bread_ui_main', '-c', c, '-o', d / 'bread_ui.o'],
                    [CLANG, '--target=x86_64-pc-windows-msvc', '-std=c11', opt, '-c', P['bread'] / 'windows' / 'bread_win_host.c', '-o', d / 'bread_host.o'],
                    [CLANG, '--target=x86_64-pc-windows-msvc', opt, d / 'bread_ui.o', d / 'bread_host.o', '-Wl,/STACK:268435456', '-o', out] + WINLIBS + ['-lshell32'],
                ]
            return bench(target, 'compile', compiler, opt, make_bread, out, timeout=timeout, env=MS, reps=reps)
        else:
            cmd += [c]
        if target == 'sdf-native': libs += ['-lopengl32']
        cmd += ['-Wl,/STACK:268435456', '-o', out] + libs
        env = MS
    else:
        env = BASE
        cmd = [NDK, '--target=aarch64-linux-android28', '-shared', '-fPIC', opt]
        if target == 'sdf-native':
            cmd += ['-Dmain=sdf_main', c, '-o', out] + ANDLIBS
        elif target == 'bread-ui':
            cmd += ['-Wl,-z,max-page-size=16384', '-Dmain=bread_ui_main', '-o', out, c, P['bread'] / 'android' / 'app' / 'src' / 'main' / 'cpp' / 'bread_ui_host.c'] + ANDLIBS
        elif target == 'bplay-engine':
            root = P['bplay']; smb = root / 'vendor' / 'native' / 'libsmb2'
            common = [NDK, '--target=aarch64-linux-android28', '-march=armv8-a', '-fPIC', '-std=c11', '-w', '-DBPLAY_HAVE_TLS',
                      '-I' + str(root / 'vendor' / 'native' / 'mpv' / 'include'), '-I' + str(smb / 'include'), '-I' + str(root / 'core' / 'effs')]
            def make(d, e, i):
                steps = [[*common, '-Dmain=bend_engine_main', opt, '-g0', '-c', c, '-o', d / 'engine_main.o']]
                names = ['stream_smb','stream_fd','stream_ftp','stream_dav','stream_tokens','net_sys','io_buf','mpv_host','host_abi','bplay_jni','mpv_jni','tls_jni','bend_store','engine_jni','engine_ipc']
                for n in names:
                    steps.append([*common, opt, '-c', root / 'core' / 'effs' / (n + '.c'), '-o', d / (n + '.o')])
                steps.append([*common, '-shared', '-o', out, *[d / (n + '.o') for n in names], d / 'engine_main.o', smb / 'lib' / 'libsmb2.a',
                              '-L' + str(root / '_tmp' / 'aar_libmpv' / 'jni' / 'arm64-v8a'), '-lmpv', '-llog', '-lm', '-ldl', '-pthread'])
                return steps
            return bench(target, 'compile', compiler, opt, make, out, timeout=timeout, env=env, reps=reps)
    return bench(target, 'compile', compiler, opt, lambda d, e, i: cmd, out, timeout=timeout, env=env, reps=reps)

def execute(target, compiler, opt):
    exe = binary(target, compiler, opt)
    def make(d, e, i):
        rt = ROOT / 'runtime' / f'{target}-{compiler}-{opt}-{i}'
        if rt.exists(): shutil.rmtree(rt)
        rt.mkdir(parents=True)
        if target == 'sdf-focus':
            (rt / 'out').mkdir(parents=True, exist_ok=True)
        if target == 'bplay-engine':
            cf = rt / 'commands.txt'
            cf.write_text('\n'.join(['ping','shares.list','history.list','playlist.list','browse\tfile:///media/a.mkv','__quit']), encoding='utf8')
            data = rt / 'data'; data.mkdir()
            e['BPLAY_SMOKE_CMDS'] = str(cf); e['BPLAY_DATA'] = str(data)
        return [exe]
    def verify(code, out, err):
        if target == 'sdf-focus': return code == 0 and 'FOCUS+CLIP+SCROLL PASS' in out
        if target == 'bfin-cli': return code == 2 and 'usage: bfin_cli <host:port> <user> <pw>' in out + err
        if target == 'bac-check': return code == 0 and out.splitlines() == ['JSON OK', 'STATION OK']
        if target == 'bplay-engine':
            replies = [l for l in out.splitlines() if l.startswith('REPLY ')]
            return code == 0 and len(replies) == 6 and '"ok":true' in replies[0]
        return code == 0
    rt = ROOT / 'runtime' / f'{target}-{compiler}-{opt}'
    rt.mkdir(exist_ok=True)
    def make2(d, e, i):
        (rt / 'out').mkdir(parents=True, exist_ok=True)
        return make(d, e, i)
    return bench(target, 'execute', compiler, opt, make2, timeout=15, cwd=rt, verify=verify, reps=3)

# 1. Sanity checks: bitonic, mandelbrot, sdf-focus, bfin-cli, bac-check
for t in ['bitonic', 'mandelbrot', 'sdf-focus', 'bfin-cli', 'bac-check']:
    if generate(t):
        for comp in ['ftlc', 'clang']:
            r = compile_(t, comp, '-O3', timeout=90)
            if r['status'] == 'ok':
                execute(t, comp, '-O3')

# 2. bread-ui Windows -O1 & Android NDK -O1
if generate('bread-ui'):
    compile_('bread-ui', 'clang', '-O1', timeout=120, reps=1)
if generate('bread-ui', True):
    c = src('bread-ui', True)
    bench('bread-ui', 'android-patch', 'powershell', '', lambda d, e, i: ['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', P['bread'] / 'tools' / 'patch_bend_android_c.ps1', '-Path', c], c, timeout=60, reps=1)
    compile_('bread-ui', 'ndk', '-O1', timeout=120, reps=1)

# 3. bplay-engine (FTLC -O0/-O1, Clang -O0/-O1, NDK -O0/-O1)
if generate('bplay-engine'):
    combined = ROOT / 'generated' / 'bplay-smoke.c'
    combined.write_bytes(src('bplay-engine').read_bytes() + b'\n' + (P['bplay'] / 'tools' / 'native_smoke' / 'engine_stub.c').read_bytes())
    for comp, opt in ([('ftlc', '-O0'), ('ftlc', '-O1')] + ([('ftlc', '-O2'), ('ftlc', '-O3')] if FTLC_VER == '0.5.4' else []) + [('clang', '-O0'), ('clang', '-O1')]):
        r = compile_('bplay-engine', comp, opt, timeout=90, reps=1 if opt == '-O1' and comp == 'clang' else 3)
        if r['status'] == 'ok':
            execute('bplay-engine', comp, opt)
if generate('bplay-engine', True):
    compile_('bplay-engine', 'ndk', '-O0', timeout=120, reps=1)
    compile_('bplay-engine', 'ndk', '-O1', timeout=120, reps=1)

# 4. bac-serve (FTLC -O0, Clang -O0, Clang -O1)
if generate('bac-serve'):
    compile_('bac-serve', 'ftlc', '-O0', timeout=90, reps=3)
    execute('bac-serve', 'ftlc', '-O0')
    compile_('bac-serve', 'clang', '-O0', timeout=90, reps=1)
    execute('bac-serve', 'clang', '-O0')
    compile_('bac-serve', 'clang', '-O1', timeout=90, reps=1)

# 5. bfin-main (FTLC -O0, Clang -O0)
if generate('bfin-main'):
    compile_('bfin-main', 'ftlc', '-O0', timeout=90, reps=1)
    execute('bfin-main', 'ftlc', '-O0')
    compile_('bfin-main', 'clang', '-O0', timeout=90, reps=1)
    execute('bfin-main', 'clang', '-O0')

print('ALL DONE', flush=True)
