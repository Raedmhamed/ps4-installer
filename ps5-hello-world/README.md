# PS5 Hello World Payload — FW 14.23

Minimal userland payload for PS5 (target firmware **14.23**) that logs to kernel log and connects to a debug server.

## Structure

```
ps5-hello-world/
├── payload.c           # Main payload entry point
├── linker.ld           # Linker script
├── Makefile            # Build configuration
├── include/ps5/
│   ├── kernel.h        # Kernel syscall wrappers
│   └── userland.h      # Minimal libc stubs
└── debug_server.py     # Python debug listener (port 9021)
```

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

Listens on `0.0.0.0:9021`. Payload connects back to `127.0.0.1:9021` — run on same machine or adjust IP in `payload.c`.

## Payload Behavior

1. Initializes kernel, libc, network, pthread subsystems
2. Logs "Hello World from PS5 userland!" via `klog()`
3. Logs PID, TID, firmware version
4. Attempts TCP connection to `127.0.0.1:9021`
5. Sends connection confirmation over socket
6. Exits cleanly

## Kernel Log Output

View via:
- **UART/serial** — Hardware debug port
- **klog daemon** — If running on exploited console
- **Debug settings** — Devkit/testkit log viewer

## Integration with ps4-installer

Copy `payload.bin` to your installer's payload directory. The installer should:
1. Map payload at `0x400000` (per linker script)
2. Jump to `_start` (entry point in header)
3. Ensure kernel ROP chain sets up userland execution context

## Customizing

- **Change port** — Edit `9021` in `payload.c` and `debug_server.py`
- **Change target IP** — Modify `0x7F000001` (127.0.0.1) in `payload.c`
- **Add functionality** — Extend `_start()` in `payload.c`

## Notes

- Built for **x86_64 PS5 userland** (FreeBSD-derived)
- Position-independent (`-fPIC`) — loads at any address
- No stdlib — uses kernel syscalls directly
- Header at `0x400000` allows loaders to verify magic/version/entry

## License

Research/educational only. Use on your own hardware.