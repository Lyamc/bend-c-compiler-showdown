#ifndef TCC_COMPAT_BCRYPT_H
#define TCC_COMPAT_BCRYPT_H
typedef LONG NTSTATUS;
#define BCRYPT_USE_SYSTEM_PREFERRED_RNG 2
__declspec(dllimport) NTSTATUS __stdcall BCryptGenRandom(void*,unsigned char*,unsigned long,unsigned long);

typedef struct _TCC_SRWLOCK { PVOID Ptr; } SRWLOCK, *PSRWLOCK;
typedef struct _TCC_CV { PVOID Ptr; } CONDITION_VARIABLE, *PCONDITION_VARIABLE;
#define SRWLOCK_INIT {0}
#define CONDITION_VARIABLE_INIT {0}
__declspec(dllimport) void __stdcall AcquireSRWLockExclusive(PSRWLOCK);
__declspec(dllimport) void __stdcall ReleaseSRWLockExclusive(PSRWLOCK);
__declspec(dllimport) BOOL __stdcall SleepConditionVariableSRW(PCONDITION_VARIABLE,PSRWLOCK,DWORD,ULONG);
__declspec(dllimport) void __stdcall WakeAllConditionVariable(PCONDITION_VARIABLE);
__declspec(dllimport) void __stdcall WakeConditionVariable(PCONDITION_VARIABLE);

typedef struct tcc_wsapollfd {
 SOCKET fd;
 SHORT events;
 SHORT revents;
} WSAPOLLFD;
__declspec(dllimport) int __stdcall WSAPoll(WSAPOLLFD*,ULONG,INT);
#ifndef POLLRDNORM
#define POLLRDNORM 0x0100
#endif
#ifndef POLLRDBAND
#define POLLRDBAND 0x0200
#endif
#ifndef POLLWRNORM
#define POLLWRNORM 0x0010
#endif
#ifndef POLLNVAL
#define POLLNVAL 0x0004
#endif
__declspec(dllimport) ULONGLONG __stdcall GetTickCount64(void);
__declspec(dllimport) BOOL __stdcall CancelIoEx(HANDLE,LPOVERLAPPED);
__declspec(dllimport) int __stdcall inet_pton(int,const char*,void*);
#include <stdlib.h>
static inline float tcc_strtof(const char *s,char **end) { return (float)strtod(s,end); }
#define strtof tcc_strtof
#endif
