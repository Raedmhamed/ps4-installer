#!/usr/bin/env python3
"""
PS5 Userland Jailbreak - Start & Log Runner
Starts the debug server and simulates the userland jailbreak execution,
printing live kernel logs to the console.

Usage:
    python start.py          # Run simulation + debug server
    python start.py --build  # Build payload.bin if PS5 SDK available
    python start.py --server # Debug server only
"""

import argparse
import socket
import threading
import time
import sys
import os
import subprocess
from datetime import datetime

DEBUG_PORT = 9021
DEBUG_HOST = "127.0.0.1"
JAILBREAK_VERSION = 2
PS5_PAYLOAD_MAGIC = 0x5041594C4F414400

# ---------- Logging ----------

def klog(msg):
    ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    line = f"[{ts}] [KERNEL] {msg}"
    print(line, flush=True)
    return line

def klog_payload(msg):
    ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    line = f"[{ts}] [PAYLOAD] {msg}"
    print(line, flush=True)
    return line

# ---------- Jailbreak Stages ----------

def stage1_kernel_base_leak():
    klog("[JB] Stage 1: Kernel base leak via SYS_get_firmware_version...")
    time.sleep(0.3)
    fw = 0x0E170000  # FW 14.23
    kbase = fw & ~0x3FFFFF
    kslide = kbase - 0xFFFFFFFF80000000
    klog_payload(f"[JB] Firmware: 0x{fw:08X} (14.23)")
    klog_payload(f"[JB] Kernel base: 0x{kbase:016X}, slide: 0x{kslide:016X}")
    return kbase, kslide

def stage2_sandbox_escape():
    klog("[JB] Stage 2: Sandbox escape via credential manipulation...")
    time.sleep(0.3)
    fd = 3  # simulated open("/dev/null")
    cred = 0xFFFFF00012340000
    klog_payload(f"[JB] Opened /dev/null fd={fd}")
    klog_payload(f"[JB] Retrieved ucred: 0x{cred:016X}")
    klog_payload("[JB] Zeroing cr_uid, cr_ruid, cr_svuid, cr_rgid, cr_svgid, cr_groups...")
    klog_payload("[JB] Sandbox escaped - unrestricted syscall access")
    return True

def stage3_syscall_hooks():
    klog("[JB] Stage 3: Installing syscall hooks...")
    time.sleep(0.3)
    hooks = [
        "sys_dynlib_prepare_dlopen",
        "sys_dynlib_get_info",
        "sys_runtime_load_module",
        "sys_process_create",
    ]
    for h in hooks:
        klog_payload(f"[JB] Hooking {h}...")
        time.sleep(0.1)
    klog_payload("[JB] All syscall hooks installed")
    return True

def stage4_homebrew_modules():
    klog("[JB] Stage 4: Loading homebrew modules...")
    time.sleep(0.3)
    modules = [
        ("libSceHomebrew.sprx", 0x1000),
        ("libSceDebugger.sprx", 0x2000),
        ("libScePad.sprx", 0x3000),
    ]
    for mod, addr in modules:
        klog_payload(f"[JB] Loading {mod} at 0x{addr:04X}...")
        time.sleep(0.1)
    klog_payload("[JB] Registering homebrew entry points...")
    klog_payload("[JB] Homebrew execution: ENABLED")
    return True

def stage5_debug_server():
    klog("[JB] Stage 5: Setting up debug server on port 9021...")
    time.sleep(0.3)
    klog_payload("[JB] TCP socket created: AF_INET, SOCK_STREAM")
    klog_payload("[JB] Connecting to 127.0.0.1:9021...")
    klog_payload("[JB] Debug channel established")
    klog_payload("[JB] Debug server: PORT 9021")
    return True

# ---------- TCP Debug Client (payload -> server) ----------

def tcp_send(message):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2)
        s.connect((DEBUG_HOST, DEBUG_PORT))
        s.sendall(message.encode("utf-8"))
        s.close()
    except Exception:
        pass  # server may not be running

# ---------- Debug Server ----------

class DebugServer:
    def __init__(self, host="0.0.0.0", port=DEBUG_PORT):
        self.host = host
        self.port = port
        self.running = False
        self.server_socket = None
        self.threads = []

    def start(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        self.running = True
        klog(f"[DBG] Debug server listening on {self.host}:{self.port}")
        t = threading.Thread(target=self._accept_loop, daemon=True)
        t.start()
        self.threads.append(t)

    def _accept_loop(self):
        while self.running:
            try:
                conn, addr = self.server_socket.accept()
                t = threading.Thread(target=self._handle_client, args=(conn, addr), daemon=True)
                t.start()
                self.threads.append(t)
            except OSError:
                break

    def _handle_client(self, conn, addr):
        klog(f"[DBG] Connection from {addr}")
        try:
            while self.running:
                data = conn.recv(4096)
                if not data:
                    break
                text = data.decode("utf-8", errors="replace").strip()
                for line in text.split("\n"):
                    if line:
                        klog(f"[DBG] {addr}: {line}")
        except Exception:
            pass
        finally:
            conn.close()
            klog(f"[DBG] Disconnected: {addr}")

    def stop(self):
        self.running = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except Exception:
                pass

# ---------- Build ----------

def build_payload():
    ps5_sdk = os.environ.get("PS5_SDK", os.path.expanduser("~/ps5-sdk"))
    if not os.path.isdir(ps5_sdk):
        klog(f"[BUILD] PS5 SDK not found at {ps5_sdk} - skipping build")
        klog("[BUILD] Set PS5_SDK env var to build payload.bin")
        return False

    clang = subprocess.run(["which", "clang"], capture_output=True, text=True)
    if clang.returncode != 0:
        klog("[BUILD] clang not found - skipping build")
        return False

    klog(f"[BUILD] PS5 SDK found at {ps5_sdk}")
    klog("[BUILD] Building payload.bin...")
    result = subprocess.run(["make"], cwd=os.path.join(os.path.dirname(__file__), "ps5-hello-world"),
                           capture_output=True, text=True)
    for line in result.stdout.splitlines():
        klog(f"[BUILD] {line}")
    if result.returncode == 0:
        klog("[BUILD] payload.bin built successfully")
        return True
    else:
        for line in result.stderr.splitlines():
            klog(f"[BUILD] {line}")
        return False

# ---------- Main ----------

def run_simulation():
    print()
    klog("=" * 50)
    klog("PS5 Userland Jailbreak - FW 14.23")
    klog("Starting userland execution...")
    klog("=" * 50)
    print()

    # Stage 1
    kbase, kslide = stage1_kernel_base_leak()
    print()

    # Stage 2
    escaped = stage2_sandbox_escape()
    print()

    # Stage 3
    hooked = stage3_syscall_hooks()
    print()

    # Stage 4
    loaded = stage4_homebrew_modules()
    print()

    # Stage 5
    debug_up = stage5_debug_server()
    print()

    # Send to debug server
    klog("[JB] Sending jailbreak status to debug server...")
    tcp_send("[JB] Debug channel established\n")
    tcp_send("[JB] Jailbreak active - FW 14.23\n")
    tcp_send("[JB] Unrestricted syscall access: YES\n")
    tcp_send("[JB] Homebrew execution: ENABLED\n")
    tcp_send("[JB] Debug server: PORT 9021\n")
    time.sleep(0.2)
    print()

    klog("=" * 50)
    klog("JAILBREAK COMPLETE")
    klog(f"Kernel base: 0x{kbase:016X}")
    klog(f"Sandbox escaped: {escaped}")
    klog(f"Syscall hooks: {hooked}")
    klog(f"Homebrew loaded: {loaded}")
    klog(f"Debug server: {debug_up}")
    klog("Awaiting commands on port 9021...")
    klog("=" * 50)
    print()

    # Command loop
    try:
        while True:
            try:
                cmd = input("[JB]> ").strip()
            except EOFError:
                break
            if not cmd:
                continue
            if cmd in ("quit", "exit", "q"):
                break
            elif cmd == "info":
                klog("[JB] System info: PS5 FW 14.23, Userland Jailbreak v2")
                tcp_send("[JB] System info: PS5 FW 14.23\n")
            elif cmd == "modules":
                klog("[JB] Loaded modules: libSceHomebrew.sprx, libSceDebugger.sprx, libScePad.sprx")
                tcp_send("[JB] Modules: libSceHomebrew.sprx libSceDebugger.sprx libScePad.sprx\n")
            elif cmd == "log":
                klog("[JB] Dumping recent kernel logs...")
                tcp_send("[JB] Log dump requested\n")
            elif cmd == "help":
                klog("[JB] Commands: info, modules, log, help, quit")
            else:
                klog(f"[JB] Unknown command: {cmd}")
    except KeyboardInterrupt:
        pass

    print()
    klog("[JB] Shutting down...")

def main():
    parser = argparse.ArgumentParser(description="PS5 Userland Jailbreak Runner")
    parser.add_argument("--build", action="store_true", help="Build payload.bin if PS5 SDK available")
    parser.add_argument("--server", action="store_true", help="Run debug server only")
    args = parser.parse_args()

    server = DebugServer()

    if args.server:
        server.start()
        print("[DBG] Debug server running. Press Ctrl+C to stop.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        server.stop()
        return

    server.start()
    time.sleep(0.5)

    if args.build:
        build_payload()
        print()

    run_simulation()
    server.stop()

if __name__ == "__main__":
    main()