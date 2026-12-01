#include <ps5/kernel.h>
#include <ps5/userland.h>
#include <stdio.h>
#include <string.h>

#define PS5_PAYLOAD_MAGIC 0x5041594C4F414400ULL

typedef struct {
    uint64_t magic;
    uint64_t version;
    uint64_t entry;
    uint64_t size;
} payload_header_t;

int _start(void) {
    initKernel();
    initLibc();
    initNetwork();
    initPthread();

    char msg[] = "Hello World from PS5 userland!\n";
    klog("%s", msg);

    char buf[256];
    snprintf(buf, sizeof(buf), "[PAYLOAD] PID: %d, TID: %lu\n", getpid(), pthread_self());
    klog("%s", buf);

    uint64_t fw = 0;
    ksyscall(SYS_get_firmware_version, &fw);
    snprintf(buf, sizeof(buf), "[PAYLOAD] Firmware: 0x%lx\n", fw);
    klog("%s", buf);

    int sock = ksocket(AF_INET, SOCK_STREAM, 0);
    if (sock >= 0) {
        struct sockaddr_in addr = {0};
        addr.sin_family = AF_INET;
        addr.sin_port = khtons(9021);
        addr.sin_addr.s_addr = khtonl(0x7F000001);

        if (kconnect(sock, (struct sockaddr*)&addr, sizeof(addr)) == 0) {
            const char *netmsg = "[PAYLOAD] Connected to debug server on 127.0.0.1:9021\n";
            ksend(sock, netmsg, strlen(netmsg), 0);
            klog("%s", netmsg);
        }
        kclose(sock);
    }

    char done[] = "[PAYLOAD] Hello world complete. Exiting cleanly.\n";
    klog("%s", done);

    return 0;
}

__attribute__((section(".payload_header"))) payload_header_t __payload_header = {
    .magic = PS5_PAYLOAD_MAGIC,
    .version = 1,
    .entry = (uint64_t)_start,
    .size = 0
};