
typedef LONG NTSTATUS;
#define BCRYPT_USE_SYSTEM_PREFERRED_RNG 2
__declspec(dllimport) NTSTATUS __stdcall BCryptGenRandom(void*,unsigned char*,unsigned long,unsigned long);

#define TCC_POLL
typedef struct tcc_wsapollfd {
 SOCKET fd;
 SHORT events;
 SHORT revents;
} WSAPOLLFD;
__declspec(dllimport) int __stdcall WSAPoll(WSAPOLLFD*,ULONG,INT);
