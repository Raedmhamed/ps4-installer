#ifndef PS5_KERNEL_H
#define PS5_KERNEL_H

#include <stdint.h>
#include <stddef.h>

#define SYS_get_firmware_version 0x1D8

typedef struct {
    uint64_t magic;
    uint64_t version;
    uint64_t entry;
    uint64_t size;
} payload_header_t;

int initKernel(void);
int initLibc(void);
int initNetwork(void);
int initPthread(void);

int klog(const char *fmt, ...);
int kprintf(const char *fmt, ...);

int ksocket(int domain, int type, int protocol);
int kconnect(int sockfd, const struct sockaddr *addr, socklen_t addrlen);
int ksend(int sockfd, const void *buf, size_t len, int flags);
int krecv(int sockfd, void *buf, size_t len, int flags);
int kclose(int fd);

uint16_t khtons(uint16_t hostshort);
uint32_t khtonl(uint32_t hostlong);

int ksyscall(int n, ...);

pid_t getpid(void);
pthread_t pthread_self(void);

#define AF_INET 2
#define SOCK_STREAM 1

struct sockaddr_in {
    uint8_t sin_len;
    uint8_t sin_family;
    uint16_t sin_port;
    uint32_t sin_addr;
    uint8_t sin_zero[8];
};

struct sockaddr {
    uint8_t sa_len;
    uint8_t sa_family;
    char sa_data[14];
};

typedef uint32_t socklen_t;
typedef uint32_t pid_t;
typedef uint64_t pthread_t;

#endif