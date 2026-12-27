
#ifndef TCC_COMPAT_STDATOMIC_H
#define TCC_COMPAT_STDATOMIC_H
#define _Atomic volatile
enum { memory_order_relaxed, memory_order_consume, memory_order_acquire,
 memory_order_release, memory_order_acq_rel, memory_order_seq_cst };
typedef volatile unsigned int atomic_uint;
#define atomic_load_explicit(p,o) __sync_val_compare_and_swap((p),0,0)
#define atomic_store_explicit(p,v,o) __sync_lock_test_and_set((p),(v))
#define atomic_fetch_add_explicit(p,v,o) __sync_fetch_and_add((p),(v))
#define atomic_fetch_sub_explicit(p,v,o) __sync_fetch_and_sub((p),(v))
#define atomic_fetch_and_explicit(p,v,o) __sync_fetch_and_and((p),(v))
#define atomic_fetch_or_explicit(p,v,o) __sync_fetch_and_or((p),(v))
#define atomic_fetch_xor_explicit(p,v,o) __sync_fetch_and_xor((p),(v))
#define atomic_thread_fence(o) __sync_synchronize()
#define __ATOMIC_ACQUIRE memory_order_acquire
#define __ATOMIC_RELEASE memory_order_release
#define __atomic_exchange_n(p,v,o) __sync_lock_test_and_set((p),(v))
#define __atomic_store_n(p,v,o) __sync_lock_test_and_set((p),(v))
#endif
