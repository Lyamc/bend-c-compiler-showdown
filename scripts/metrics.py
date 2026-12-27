
from harness import *
import ctypes as C
from ctypes import wintypes as W
import struct, threading, tempfile

k=C.WinDLL('kernel32',use_last_error=True)
ps=C.WinDLL('psapi',use_last_error=True)
nt=C.WinDLL('ntdll')

class PMC(C.Structure):
 _fields_=[('cb',W.DWORD),('PageFaultCount',W.DWORD),
 ('PeakWorkingSetSize',C.c_size_t),('WorkingSetSize',C.c_size_t),
 ('QuotaPeakPagedPoolUsage',C.c_size_t),('QuotaPagedPoolUsage',C.c_size_t),
 ('QuotaPeakNonPagedPoolUsage',C.c_size_t),('QuotaNonPagedPoolUsage',C.c_size_t),
 ('PagefileUsage',C.c_size_t),('PeakPagefileUsage',C.c_size_t),
 ('PrivateUsage',C.c_size_t)]

class ACC(C.Structure):
 _fields_=[('TotalUserTime',C.c_longlong),('TotalKernelTime',C.c_longlong),
 ('ThisPeriodTotalUserTime',C.c_longlong),('ThisPeriodTotalKernelTime',C.c_longlong),
 ('TotalPageFaultCount',W.DWORD),('TotalProcesses',W.DWORD),
 ('ActiveProcesses',W.DWORD),('TotalTerminatedProcesses',W.DWORD)]

class BASIC(C.Structure):
 _fields_=[('PerProcessUserTimeLimit',C.c_longlong),('PerJobUserTimeLimit',C.c_longlong),
 ('LimitFlags',W.DWORD),('MinimumWorkingSetSize',C.c_size_t),('MaximumWorkingSetSize',C.c_size_t),
 ('ActiveProcessLimit',W.DWORD),('Affinity',C.c_size_t),('PriorityClass',W.DWORD),('SchedulingClass',W.DWORD)]

class IO(C.Structure):
 _fields_=[(n,C.c_ulonglong) for n in ['ReadOperationCount','WriteOperationCount','OtherOperationCount','ReadTransferCount','WriteTransferCount','OtherTransferCount']]

class EXT(C.Structure):
 _fields_=[('BasicLimitInformation',BASIC),('IoInfo',IO),('ProcessMemoryLimit',C.c_size_t),
 ('JobMemoryLimit',C.c_size_t),('PeakProcessMemoryUsed',C.c_size_t),('PeakJobMemoryUsed',C.c_size_t)]

def sig(f,res,*args):
 f.restype=res; f.argtypes=list(args); return f

sig(k.CreateJobObjectW,W.HANDLE,C.c_void_p,W.LPCWSTR)
sig(k.AssignProcessToJobObject,W.BOOL,W.HANDLE,W.HANDLE)
sig(k.QueryInformationJobObject,W.BOOL,W.HANDLE,C.c_int,C.c_void_p,W.DWORD,C.c_void_p)
sig(k.SetInformationJobObject,W.BOOL,W.HANDLE,C.c_int,C.c_void_p,W.DWORD)
sig(k.CloseHandle,W.BOOL,W.HANDLE)
sig(k.OpenProcess,W.HANDLE,W.DWORD,W.BOOL,W.DWORD)
sig(k.TerminateJobObject,W.BOOL,W.HANDLE,W.UINT)
sig(k.GetProcessTimes,W.BOOL,W.HANDLE,*([C.POINTER(W.FILETIME)]*4))
sig(ps.GetProcessMemoryInfo,W.BOOL,W.HANDLE,C.POINTER(PMC),W.DWORD)
sig(nt.NtResumeProcess,C.c_long,W.HANDLE)
sig(k.QueryFullProcessImageNameW,W.BOOL,W.HANDLE,W.DWORD,W.LPWSTR,C.POINTER(W.DWORD))

def ft(x): return ((x.dwHighDateTime<<32)|x.dwLowDateTime)/1e7

def proc_cpu(h):
 a,b,c,d=W.FILETIME(),W.FILETIME(),W.FILETIME(),W.FILETIME()
 if k.GetProcessTimes(h,C.byref(a),C.byref(b),C.byref(c),C.byref(d)):
  return ft(c)+ft(d)
 return 0

def measured(cmd,env,cwd,timeout=90,scan=None):
 job=k.CreateJobObjectW(None,None)
 if not job: raise C.WinError(C.get_last_error())
 handles={}
 peaks={}
 commits={}
 cpus={}
 names={}
 peak_sum=0
 samples=0
 artifacts={}
 def scanfiles():
  if scan:
   for base in scan:
    for p in Path(base).rglob('*'):
     try:
      if p.is_file():
       key=str(p)
       artifacts[key]=max(artifacts.get(key,0),p.stat().st_size)
     except OSError: pass

 def add(pid):
  if pid in handles: return
  h=k.OpenProcess(0x1000|0x0010|0x0400,False,pid)
  if not h: h=k.OpenProcess(0x1000,False,pid)
  if h:
   handles[pid]=h
   buf=C.create_unicode_buffer(1024); n=W.DWORD(1024)
   if k.QueryFullProcessImageNameW(h,0,buf,C.byref(n)):
    names[pid]=Path(buf.value).name

 def sample():
  nonlocal peak_sum,samples
  # Query job process IDs.
  count=256
  class IDS(C.Structure):
   _fields_=[('assigned',W.DWORD),('listed',W.DWORD),('ids',C.c_size_t*256)]
  ids=IDS()
  if k.QueryInformationJobObject(job,3,C.byref(ids),C.sizeof(ids),None):
   active=list(ids.ids[:ids.listed])
  else: active=[]
  for pid in active: add(pid)
  total=0
  for pid,h in handles.items():
   m=PMC(); m.cb=C.sizeof(m)
   if ps.GetProcessMemoryInfo(h,C.byref(m),m.cb):
    peaks[pid]=max(peaks.get(pid,0),m.PeakWorkingSetSize)
    commits[pid]=max(commits.get(pid,0),m.PeakPagefileUsage)
    if pid in active: total+=m.WorkingSetSize
  peak_sum=max(peak_sum,total)
  samples+=1

 outf=tempfile.TemporaryFile()
 errf=tempfile.TemporaryFile()
 try:
  t=time.perf_counter()
  p=subprocess.Popen(cmd,stdout=outf,stderr=errf,env=env,cwd=str(cwd),creationflags=0x00000004)
  root=int(p._handle)
  if not k.AssignProcessToJobObject(job,root):
   p.kill(); raise C.WinError(C.get_last_error())
  add(p.pid)
  status=nt.NtResumeProcess(root)
  if status!=0:
   p.kill(); raise RuntimeError('resume failed')
  timed=False
  last_scan=0
  while True:
   sample()
   now=time.perf_counter()
   if scan and now-last_scan>0.005:
    scanfiles(); last_scan=now
   a=ACC()
   k.QueryInformationJobObject(job,1,C.byref(a),C.sizeof(a),None)
   if p.poll() is not None and a.ActiveProcesses==0: break
   if now-t>timeout:
    timed=True
    k.TerminateJobObject(job,1)
    p.wait()
    break
   time.sleep(0.001)
  wall=time.perf_counter()-t
  sample()
  scanfiles()
  a=ACC()
  k.QueryInformationJobObject(job,1,C.byref(a),C.sizeof(a),None)
  ex=EXT()
  k.QueryInformationJobObject(job,9,C.byref(ex),C.sizeof(ex),None)
  cpu=(a.TotalUserTime+a.TotalKernelTime)/1e7
  outf.seek(0); errf.seek(0)
  out=outf.read().decode('utf8','replace'); err=errf.read().decode('utf8','replace')
  return dict(code='timeout' if timed else p.returncode,wall=wall,cpu=cpu,
   cpu_core_pct=100*cpu/wall if wall else 0,
   cpu_machine_pct=100*cpu/wall/(os.cpu_count() or 1) if wall else 0,
   peak_ws=peak_sum,max_process_peak_ws=max(peaks.values(),default=0),
   peak_commit=ex.PeakJobMemoryUsed,
   processes=a.TotalProcesses,observed=len(handles),
   process_names=list(names.values()),out=out,err=err,artifacts=artifacts)
 finally:
  for h in handles.values(): k.CloseHandle(h)
  k.CloseHandle(job)
  outf.close(); errf.close()

def pe(path):
 b=Path(path).read_bytes()
 off=struct.unpack_from('<I',b,0x3c)[0]
 nsec=struct.unpack_from('<H',b,off+6)[0]
 optsize=struct.unpack_from('<H',b,off+20)[0]
 opt=off+24
 magic=struct.unpack_from('<H',b,opt)[0]
 dd=opt+(112 if magic==0x20b else 96)
 sections=[]
 for i in range(nsec):
  s=opt+optsize+i*40
  vs,va,rs,rp=struct.unpack_from('<IIII',b,s+8)
  sections.append((va,max(vs,rs),rp))
 def rva(x):
  for va,size,rp in sections:
   if va<=x<va+size: return rp+x-va
  return x
 def cstr(x):
  o=rva(x); return b[o:b.index(b'\0',o)].decode('ascii','replace')
 imports=[]
 irva,isize=struct.unpack_from('<II',b,dd+8)
 if irva:
  o=rva(irva)
  while True:
   vals=struct.unpack_from('<IIIII',b,o)
   if not any(vals): break
   imports.append(cstr(vals[3])); o+=20
 delay=[]
 drva,dsize=struct.unpack_from('<II',b,dd+13*8)
 if drva:
  o=rva(drva)
  while True:
   vals=struct.unpack_from('<IIIIIIII',b,o)
   if not any(vals): break
   delay.append(cstr(vals[1])); o+=32
 stack=struct.unpack_from('<Q',b,opt+72)[0] if magic==0x20b else struct.unpack_from('<I',b,opt+72)[0]
 return dict(imports=imports,delay=delay,stack=stack)

def patch_stack(path,size=268435456):
 p=Path(path); b=bytearray(p.read_bytes())
 off=struct.unpack_from('<I',b,0x3c)[0]
 assert struct.unpack_from('<H',b,off+24)[0]==0x20b
 struct.pack_into('<Q',b,off+24+72,size)
 p.write_bytes(b)
