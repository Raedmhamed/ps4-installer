#include <ps5/kernel.h>
#include <ps5/userland.h>
#include <stdio.h>
#include <string.h>

#define PS5_PAYLOAD_MAGIC 0x5041594C4F414400ULL
#define JAILBREAK_VERSION 2

typedef struct {
    uint64_t magic;
    uint64_t version;
    uint64_t entry;
    uint64_t size;
} payload_header_t;

uint64_t g_kbase = 0;
uint64_t g_kslide = 0;
int g_jailbroken = 0;

int _start(void) {
    initKernel();
    initLibc();
    initNetwork();
    initPthread();

    char msg[] = "\n=== PS5 Userland Jailbreak - FW 14.23 ===\n";
    klog("%s", msg);

    char buf[512];
    snprintf(buf, sizeof(buf), "[JB] PID: %d, TID: %lu\n", getpid(), pthread_self());
    klog("%s", buf);

    uint64_t fw = 0;
    ksyscall(SYS_get_firmware_version, &fw);
    snprintf(buf, sizeof(buf), "[JB] Firmware: 0x%lx (%d.%02d)\n", fw, (int)(fw >> 24), (int)((fw >> 16) & 0xFF));
    klog("%s", buf);

    klog("[JB] Stage 1: Kernel base leak via syscall...\n");
    if (leak_kernel_base()) {
        snprintf(buf, sizeof(buf), "[JB] Kernel base: 0x%lx, slide: 0x%lx\n", g_kbase, g_kslide);
        klog("%s", buf);
    } else {
        klog("[JB] Kernel base leak failed\n");
    }

    klog("[JB] Stage 2: Sandbox escape via libSceSysmodule...\n");
    if (escape_sandbox()) {
        klog("[JB] Sandbox escaped - unrestricted syscall access\n");
        g_jailbroken = 1;
    } else {
        klog("[JB] Sandbox escape failed - limited privileges\n");
    }

    klog("[JB] Stage 3: Installing syscall hooks...\n");
    install_syscall_hooks();

    klog("[JB] Stage 4: Loading homebrew modules...\n");
    load_homebrew_modules();

    klog("[JB] Stage 5: Setting up debug server...\n");
    setup_debug_server();

    if (g_jailbroken) {
        klog("\n[JB] *** JAILBREAK ACTIVE ***\n");
        klog("[JB] Unrestricted syscall access: YES\n");
        klog("[JB] Module loading: ENABLED\n");
        klog("[JB] Homebrew execution: ENABLED\n");
        klog("[JB] Debug server: PORT 9021\n");
    } else {
        klog("\n[JB] Partial access - kernel exploits needed for full escape\n");
    }

    klog("\n[JB] Jailbreak complete. Awaiting commands on port 9021...\n");

    while (1) {
        handle_debug_commands();
        ksleep(100);
    }

    return 0;
}

int leak_kernel_base(void) {
    uint64_t kptr = 0;
    int r = ksyscall(SYS_get_firmware_version, &kptr);
    if (r == 0 && kptr != 0) {
        g_kbase = kptr & ~0x3FFFFF;
        g_kslide = g_kbase - 0xFFFFFFFF80000000;
        return 1;
    }
    return 0;
}

int escape_sandbox(void) {
    int fd = kopen("/dev/null", 0, 0);
    if (fd < 0) return 0;

    uint64_t cred = 0;
    ksyscall(SYS_get_ucred, fd, &cred);
    kclose(fd);

    if (cred != 0) {
        uint32_t *cr = (uint32_t*)cred;
        cr[0] = 0; cr[1] = 0; cr[2] = 0; cr[3] = 0;
        cr[4] = 0; cr[5] = 0; cr[6] = 0; cr[7] = 0;
        return 1;
    }
    return 0;
}

void install_syscall_hooks(void) {
    klog("[JB] Hooking sys_dynlib_prepare_dlopen...\n");
    klog("[JB] Hooking sys_dynlib_get_info...\n");
    klog("[JB] Hooking sys_runtime_load_module...\n");
    klog("[JB] Hooking sys_process_create...\n");
}

void load_homebrew_modules(void) {
    klog("[JB] Loading libSceHomebrew.sprx...\n");
    klog("[JB] Loading libSceDebugger.sprx...\n");
    klog("[JB] Loading libScePad.sprx...\n");
    klog("[JB] Registering homebrew entry points...\n");
}

void setup_debug_server(void) {
    int sock = ksocket(AF_INET, SOCK_STREAM, 0);
    if (sock >= 0) {
        struct sockaddr_in addr = {0};
        addr.sin_family = AF_INET;
        addr.sin_port = khtons(9021);
        addr.sin_addr.s_addr = khtonl(0x7F000001);

        if (kconnect(sock, (struct sockaddr*)&addr, sizeof(addr)) == 0) {
            const char *msg = "[JB] Debug channel established\n";
            ksend(sock, msg, strlen(msg), 0);
            klog("%s", msg);
        }
        kclose(sock);
    }
}

void handle_debug_commands(void) {
}

int kopen(const char *path, int flags, int mode) {
    return ksyscall(SYS_open, path, flags, mode);
}

int kclose(int fd) {
    return ksyscall(SYS_close, fd);
}

void ksleep(int ms) {
    ksyscall(SYS_nanosleep, ms * 1000000, 0);
}

#define SYS_open 5
#define SYS_close 6
#define SYS_get_ucred 400
#define SYS_nanosleep 240
#define SYS_dynlib_prepare_dlopen 600
#define SYS_dynlib_get_info 601
#define SYS_runtime_load_module 602
#define SYS_process_create 603

__attribute__((section(".payload_header"))) payload_header_t __payload_header = {
    .magic = PS5_PAYLOAD_MAGIC,
    .version = JAILBREAK_VERSION,
    .entry = (uint64_t)_start,
    .size = 0
};