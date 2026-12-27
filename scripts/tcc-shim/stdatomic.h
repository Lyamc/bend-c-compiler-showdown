#ifndef TCC_COMPAT_STDATOMIC_H
#define TCC_COMPAT_STDATOMIC_H
#include <stdbool.h>
#include <stdint.h>
#define _Atomic volatile
enum { memory_order_relaxed, memory_order_consume, memory_order_acquire,
 memory_order_release, memory_order_acq_rel, memory_order_seq_cst };
typedef volatile unsigned int atomic_uint;

static inline uint32_t tcc_cas32(volatile void *p,uint32_t expected,uint32_t desired) {
 uint32_t old=expected;
 __asm__ __volatile__("lock; cmpxchgl %2,%1" : "+a"(old), "+m"(*(volatile uint32_t*)p) : "r"(desired) : "memory","cc");
 return old;
}
static inline uint64_t tcc_cas64(volatile void *p,uint64_t expected,uint64_t desired) {
 uint64_t old=expected;
 __asm__ __volatile__("lock; cmpxchgq %2,%1" : "+a"(old), "+m"(*(volatile uint64_t*)p) : "r"(desired) : "memory","cc");
 return old;
}
static inline uint32_t tcc_xchg32(volatile void *p,uint32_t v) {
 __asm__ __volatile__("xchgl %0,%1" : "+r"(v), "+m"(*(volatile uint32_t*)p) : : "memory");
 return v;
}
static inline uint64_t tcc_xchg64(volatile void *p,uint64_t v) {
 __asm__ __volatile__("xchgq %0,%1" : "+r"(v), "+m"(*(volatile uint64_t*)p) : : "memory");
 return v;
}
static inline uint32_t tcc_add32(volatile void *p,uint32_t v) {
 __asm__ __volatile__("lock; xaddl %0,%1" : "+r"(v), "+m"(*(volatile uint32_t*)p) : : "memory","cc");
 return v;
}
#define TCC_RAW_CAS(p,e,v) __extension__ ({ \
 __typeof__(*(p)) *tc_p=(p); \
 __typeof__(*(p)) tc_e=(e), tc_v=(v), tc_r; \
 if(sizeof(*tc_p)==4) tc_r=(__typeof__(*tc_p))tcc_cas32(tc_p,(uint32_t)tc_e,(uint32_t)tc_v); \
 else tc_r=(__typeof__(*tc_p))tcc_cas64(tc_p,(uint64_t)tc_e,(uint64_t)tc_v); \
 tc_r; })
#define TCC_XCHG(p,v) __extension__ ({ \
 __typeof__(*(p)) *tx_p=(p); \
 __typeof__(*(p)) tx_v=(v), tx_r; \
 if(sizeof(*tx_p)==4) tx_r=(__typeof__(*tx_p))tcc_xchg32(tx_p,(uint32_t)tx_v); \
 else tx_r=(__typeof__(*tx_p))tcc_xchg64(tx_p,(uint64_t)tx_v); \
 tx_r; })

/* Aligned 32-bit and 64-bit reads are atomic on x86-64. */
#define atomic_load_explicit(p,o) __extension__ ({ __typeof__(*(p)) tl_v=*(p); __asm__ __volatile__("" ::: "memory"); tl_v; })
#define atomic_store_explicit(p,v,o) TCC_XCHG(p,v)
#define atomic_fetch_add_explicit(p,v,o) tcc_add32((p),(uint32_t)(v))
#define atomic_fetch_sub_explicit(p,v,o) tcc_add32((p),0u-(uint32_t)(v))
#define TCC_BITOP(p,v,op) __extension__ ({ \
 __typeof__(*(p)) *tb_p=(p); uint32_t tb_v=(uint32_t)(v); \
 uint32_t tb_o=*(volatile uint32_t*)tb_p; \
 for(;;) { uint32_t tb_s=tcc_cas32(tb_p,tb_o,tb_o op tb_v); \
 if(tb_s==tb_o) break; tb_o=tb_s; } tb_o; })
#define atomic_fetch_and_explicit(p,v,o) TCC_BITOP(p,v,&)
#define atomic_fetch_or_explicit(p,v,o) TCC_BITOP(p,v,|)
#define atomic_fetch_xor_explicit(p,v,o) TCC_BITOP(p,v,^)
#define atomic_thread_fence(o) __asm__ __volatile__("mfence" ::: "memory")
#define __ATOMIC_ACQUIRE memory_order_acquire
#define __ATOMIC_RELEASE memory_order_release
#define __atomic_exchange_n(p,v,o) TCC_XCHG(p,v)
#define __atomic_store_n(p,v,o) TCC_XCHG(p,v)
#define TCC_CAS(p,e,v) __extension__ ({ \
 __typeof__(*(p)) *tcc_p=(p); __typeof__(*(e)) *tcc_e=(e); \
 __typeof__(*(p)) tcc_old=*(tcc_e); \
 __typeof__(*(p)) tcc_seen=TCC_RAW_CAS(tcc_p,tcc_old,(v)); \
 bool tcc_ok=(tcc_seen==tcc_old); if(!tcc_ok) *(tcc_e)=tcc_seen; tcc_ok; })
#define atomic_compare_exchange_weak_explicit(p,e,v,s,f) TCC_CAS(p,e,v)
#define atomic_compare_exchange_strong(p,e,v) TCC_CAS(p,e,v)
#define TCC_MINMAX(p,v,op) __extension__ ({ \
 __typeof__(*(p)) *tm_p=(p); uint32_t tm_v=(v); \
 uint32_t tm_o=*(volatile uint32_t*)tm_p, tm_n; \
 for(;;) { tm_n=(tm_v op tm_o)?tm_v:tm_o; \
 uint32_t tm_s=tcc_cas32(tm_p,tm_o,tm_n); \
 if(tm_s==tm_o) break; tm_o=tm_s; } tm_o; })
#define __c11_atomic_fetch_min(p,v,o) TCC_MINMAX(p,v,<)
#define __c11_atomic_fetch_max(p,v,o) TCC_MINMAX(p,v,>)

static inline int tcc_clz(unsigned int x) {
 int n=0;
 if(x==0) return 32;
 if(!(x & 0xffff0000u)){n+=16;x<<=16;}
 if(!(x & 0xff000000u)){n+=8;x<<=8;}
 if(!(x & 0xf0000000u)){n+=4;x<<=4;}
 if(!(x & 0xc0000000u)){n+=2;x<<=2;}
 if(!(x & 0x80000000u)){n+=1;}
 return n;
}
static inline int tcc_popcount(unsigned int x) {
 x=x-((x>>1)&0x55555555u);
 x=(x&0x33333333u)+((x>>2)&0x33333333u);
 x=(x+(x>>4))&0x0f0f0f0fu;
 return (int)((x*0x01010101u)>>24);
}
#define __builtin_clz(x) tcc_clz(x)
#define __builtin_popcount(x) tcc_popcount(x)
#endif
