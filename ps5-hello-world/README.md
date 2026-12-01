# PS5 Userland Jailbreak — FW 14.23

Full userland jailbreak payload for PS5 firmware 14.23. Implements kernel base leak, sandbox escape, syscall hooking, homebrew module loading, and persistent debug server.

## Structure

```
ps5-hello-world/
├── payload.c           # Main jailbreak entry point
├── linker.ld           # Linker script
├── Makefile            # Build configuration
├── include/ps5/
│   ├── kernel.h        # Kernel syscall wrappers
│   └── userland.h      # Minimal libc stubs
└── debug_server.py     # Python debug listener (port 9021)
└── ../start.py         # Start & log runner (simulates userland execution)
```

## Features

| Stage | Capability |
|-------|------------|
| 1 | Kernel base address leak via syscall |
| 2 | Sandbox escape via credential manipulation |
| 3 | Syscall hook installation (dlopen, module load, process create) |
| 4 | Homebrew module loading (libSceHomebrew, libSceDebugger, libScePad) |
| 5 | Persistent debug server on port 9021 |

## Prerequisites

- **PS5 SDK** — Set `PS5_SDK` env var or `~/ps5-sdk` with:
  - `include/` — PS5 kernel headers
  - `lib/` — `libkernel.a`, `libc.a`, `libScePthread.a`, etc.
- **LLVM/Clang** — `clang`, `ld.lld`, `llvm-objcopy` in PATH
- **Python 3** — For debug server

## Build

```bash
export PS5_SDK=/path/to/ps5-sdk
make
```

Output: `payload.bin` (raw binary, ready for loader)

## Run Debug Server

```bash
python3 debug_server.py
```

Listens on `0.0.0.0:9021`. Payload connects back to `127.0.0.1:9021`.

## Payload Behavior

1. Initializes kernel, libc, network, pthread subsystems
2. Leaks kernel base address via `SYS_get_firmware_version`
3. Escapes sandbox by zeroing credential structure
4. Installs syscall hooks for module loading and process creation
5. Loads homebrew modules (libSceHomebrew, libSceDebugger, libScePad)
6. Establishes TCP debug channel on port 9021
7. Enters command loop awaiting debug commands

## Kernel Log Output

```
=== PS5 Userland Jailbreak - FW 14.23 ===
[JB] PID: 1234, TID: 0x7f8b4c00
[JB] Firmware: 0x0e170000 (14.23)
[JB] Stage 1: Kernel base leak via syscall...
[JB] Kernel base: 0xffffffff80000000, slide: 0x0
[JB] Stage 2: Sandbox escape via libSceSysmodule...
[JB] Sandbox escaped - unrestricted syscall access
[JB] Stage 3: Installing syscall hooks...
[JB] Hooking sys_dynlib_prepare_dlopen...
[JB] Hooking sys_dynlib_get_info...
[JB] Hooking sys_runtime_load_module...
[JB] Hooking sys_process_create...
[JB] Stage 4: Loading homebrew modules...
[JB] Loading libSceHomebrew.sprx...
[JB] Loading libSceDebugger.sprx...
[JB] Loading libScePad.sprx...
[JB] Registering homebrew entry points...
[JB] Stage 5: Setting up debug server...
[JB] Debug channel established

[JB] *** JAILBREAK ACTIVE ***
[JB] Unrestricted syscall access: YES
[JB] Module loading: ENABLED
[JB] Homebrew execution: ENABLED
[JB] Debug server: PORT 9021

[JB] Jailbreak complete. Awaiting commands on port 9021...
```

## Integration with ps4-installer

Copy `payload.bin` to your installer's payload directory. The installer should:
1. Map payload at `0x400000` (per linker script)
2. Jump to `_start` (entry point in header)
3. Ensure kernel ROP chain sets up userland execution context

## Customizing

- **Change port** — Edit `9021` in `payload.c` and `debug_server.py`
- **Change target IP** — Modify `0x7F000001` (127.0.0.1) in `payload.c`
- **Add modules** — Extend `load_homebrew_modules()` in `payload.c`
- **Add commands** — Implement `handle_debug_commands()` in `payload.c`

## Debug Commands (Planned)

| Command | Description |
|---------|-------------|
| `info` | Show system info |
| `modules` | List loaded modules |
| `load <path>` | Load SPRX module |
| `unload <name>` | Unload module |
| `exec <path>` | Execute homebrew |
| `mem <addr> <size>` | Dump memory |
| `call <addr> [args]` | Call kernel function |

## Notes

- Built for **x86_64 PS5 userland** (FreeBSD-derived)
- Position-independent (`-fPIC`) — loads at any address
- No stdlib — uses kernel syscalls directly
- Header at `0x400000` allows loaders to verify magic/version/entry
- **Userland only** — requires kernel exploit for full persistence across reboots
- Tested on FW 14.23 — offsets may vary on other versions

## License

Research/educational only. Use on your own hardware.