
from harness import *

SHIM = r'''
#include <intrin.h>
#include <stdint.h>
#include <stdatomic.h>
#define __has_attribute(x) 0
#define __attribute__(x)
#define __builtin_clz(x) compat_clz(x)
#define __builtin_popcount(x) __popcnt(x)
#define __ATOMIC_ACQUIRE memory_order_acquire
#define __ATOMIC_RELEASE memory_order_release
#define __atomic_exchange_n(p,v,o) InterlockedExchange((volatile long*)(p),(long)(v))
#define __atomic_store_n(p,v,o) InterlockedExchange((volatile long*)(p),(long)(v))
static __inline unsigned compat_clz(unsigned x) {
 unsigned long i;
 return _BitScanReverse(&i,x) ? 31u-i : 32u;
}
'''

def adapt(name):
 s=(ROOT/(name+'.c')).read_text(encoding='utf8')
 ctors=[c for c in re.findall(r'static void __attribute__\(\(constructor\)\) (\w+)\(void\) \{',s) if c!='cuda_load_use']  # cuda_load_use is inside #ifdef BEND_CUDA in current generated C
 s=s.replace('__attribute__((noinline))','__declspec(noinline)')
 s=s.replace('static u64    ALC[CUBE_T][3 * NCLS_ALL] __attribute__((aligned(128)));',
             'static __declspec(align(128)) u64    ALC[CUBE_T][3 * NCLS_ALL];')
 s=s.replace('#include <bcrypt.h>','#include <bcrypt.h>\n'+SHIM,1)
 s=s.replace('Term keep[RING_LEN];','Term *keep = (Term*)_alloca(sizeof(Term) * (size_t)RING_LEN);')
 main='int main(int argc, char** argv) {'
 assert s.count(main)==1
 s=s.replace(main,main+'\n'+''.join('  '+c+'();\n' for c in ctors))
 p=ROOT/(name+'-msvc.c')
 p.write_text(s,encoding='utf8')
 return p

if __name__=='__main__':
 name=sys.argv[1] if len(sys.argv)>1 else 'hello'
 p=adapt(name)
 exe=ROOT/(name+'-msvc.exe')
 r=run(command('msvc','/O2',p,exe,['/fp:precise','/wd4068']),timeout=90,env=MS)
 (ROOT/(name+'-msvc-compat.log')).write_text(r['out']+r['err'],encoding='utf8')
 print('compile',r['code'],round(r['time'],3))
 errs=(r['out']+r['err']).splitlines()
 for l in errs[:45]: print(l.replace(str(ROOT)+'\\',''))
 if r['code']==0:
  report('run',run([str(exe)],timeout=10,env=MS))
