
from metrics import *
inc=ROOT/'tcc-winapi'/'winapi-full-for-0.9.27'/'include'/'winapi'
tcc=str(ROOT/'tcc-full'/'tcc.exe')
shim=ROOT/'tcc-shim'

extra=r'''
#ifndef TCC_WIN_EXTRA
#define TCC_WIN_EXTRA
typedef struct _TCC_SRWLOCK { PVOID Ptr; } TCC_SRWLOCK;
typedef TCC_SRWLOCK SRWLOCK, *PSRWLOCK;
typedef struct _TCC_CV { PVOID Ptr; } TCC_CV;
typedef TCC_CV CONDITION_VARIABLE, *PCONDITION_VARIABLE;
#define SRWLOCK_INIT {0}
#define CONDITION_VARIABLE_INIT {0}
__declspec(dllimport) void __stdcall AcquireSRWLockExclusive(PSRWLOCK);
__declspec(dllimport) void __stdcall ReleaseSRWLockExclusive(PSRWLOCK);
__declspec(dllimport) BOOL __stdcall SleepConditionVariableSRW(PCONDITION_VARIABLE,PSRWLOCK,DWORD,ULONG);
__declspec(dllimport) void __stdcall WakeAllConditionVariable(PCONDITION_VARIABLE);
__declspec(dllimport) void __stdcall WakeConditionVariable(PCONDITION_VARIABLE);
#endif
'''
(shim/'bcrypt.h').write_text(r'''
typedef LONG NTSTATUS;
#define BCRYPT_USE_SYSTEM_PREFERRED_RNG 2
__declspec(dllimport) NTSTATUS __stdcall BCryptGenRandom(void*,unsigned char*,unsigned long,unsigned long);
''')

def tcc_source(name):
 s=(ROOT/(name+'.c')).read_text(encoding='utf8')
 s=s.replace('#include <bcrypt.h>','#include <bcrypt.h>\n'+extra,1)
 p=ROOT/(name+'-tcc.c'); p.write_text(s,encoding='utf8')
 return p

def tcc_cmd(name,exe):
 return [tcc,'-std=c11','-I'+str(shim),'-I'+str(inc),str(ROOT/(name+'-tcc.c')),
         '-Wl,--stack=268435456']+LIBS+['-o',str(exe)]

if __name__=='__main__':
 tcc_source('hello')
 report('tcc',run(tcc_cmd('hello',ROOT/'hello-tcc.exe'),env=BASE),5000)
 shutil.copy(ROOT/'bitonic-ftlc-O3.exe',ROOT/'ftlc-stack-test.exe')
 patch_stack(ROOT/'ftlc-stack-test.exe')
 report('ftlc patched stack',run([str(ROOT/'ftlc-stack-test.exe'),'+RTS','--gpu','off','--threads','8','-RTS'],env=BASE))
 shutil.copy(ROOT/'lexer-ftlc-O3.exe',ROOT/'ftlc-stack-test.exe')
 patch_stack(ROOT/'ftlc-stack-test.exe')
 report('ftlc lexer patched stack',run([str(ROOT/'ftlc-stack-test.exe'),'+RTS','--gpu','off','--threads','8','-RTS'],env=BASE))
