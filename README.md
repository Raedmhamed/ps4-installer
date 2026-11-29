# PS5 14.23 WebKitty Jailbreak Test

A WebKitty-style (ArabPixel) PS5 browser page that runs the four-stage FW **14.23** flow:
browser exploit execution → ELF loader bootstrapping → ELF loader on port **9021** → hidden **Debug Settings**.

Keeps the WebKitty shell: dark theme, PS logo start button, `DebugConsole` span-based colored logs, global error handlers, and success-rate tracking.

## Stages

1. **Browser exploit execution** — Canvas/bitmaprenderer UAF trigger (CVE-2026-43720 technique, confirmed on 14.23): alpha-getter context free → context alias spray → lineDash vector-buffer reclaim → bidirectional float32 R/W verification. Every observation is logged; the verdict reflects only what actually happened.
2. **ELF loader bootstrapping** — probes `127.0.0.1:9020` for a kernel binloader and attempts the HTTP `?uri=` push of [elfldr](https://github.com/ps5-payload-dev/elfldr). Retail 14.23 has no public kernel chain, so the chain-push path is reported as unavailable — not faked.
3. **ELF loader on :9021** — real fetch to `http://127.0.0.1:9021/` with a banner match against elfldr's `[elfldr.elf]` response (it answers a bare GET with `Access-Control-Allow-Origin: *`); retries while a bootstrap is pending.
4. **Hidden Debug Settings** — delivers the payload through elfldr's documented `?uri=` channel (`pipe=0`, so the response stays bounded) and reports elfldr's reply verbatim. The menu state is not observable from the browser and the log says exactly that.

## Payload slot

`index.html` → `DEBUG_SETTINGS_PAYLOAD_URI` points at `payloads/debug-settings.elf` in this repo.
Drop your 14.23 debug-settings ELF there, or point the constant at any URL (or `file:/` path) the console can reach.

## Standing behavior

- Single attempt per run, no auto-retry.
- Notification test runs inside the attempt and is logged (no separate section).
- Real logs in the WebKitty `DebugConsole`, localStorage persistence, copy / send buttons.
- No IP test section.
- Stage results are read back from real probes and elfldr responses — failures are reported as failures.

## Usage

1. Host the repo (GitHub Pages or any static host).
   - Serve over plain `http://` if your browser blocks loopback mixed-content from HTTPS — stages 2–4 talk to `127.0.0.1` over plain HTTP, and the log prints a hint when that happens.
2. Open the page in the PS5 browser.
3. Press the **PS** button. Watch the stage chips and the real logs.

## Credit

[WebKitty](https://github.com/ArabPixel/WebKitty) (ArabPixel) for the UI style · [ps5-payload-dev/elfldr](https://github.com/ps5-payload-dev/elfldr) for the 9021 loader protocol.

## License

MIT
