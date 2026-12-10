# Strategy reset — 32-bit first (2026-12-10)

Decision: abandon the arm64 "golden `.so`" patch path. Start fresh on the
**armeabi-v7a** build and run it in BareNox's 32-bit Nox, which has confirmed
ARMv7 translation (`abilist=x86,armeabi-v7a,armeabi`, `libhoudini.so` present).

## Why

- BareNox's default core is 32-bit x86. Its ARM translation covers armeabi-v7a only.
- The arm64 golden patch and its offset map are tied to `libFIFAMobileNeon.so.original`
  arm64 build. None of those offsets apply to the 32-bit lib.
- Fresh analysis on 32-bit avoids inheriting the old project's dead ends.

## Ground rules

- Target: stock FIFA Mobile 23, **v18.1.01** (matches the working bedo reference),
  `armeabi-v7a` split. No pre-patched native library.
- Everything arm64 in `docs/BINARY_MAP.md` and `docs/PROTOCOL.md` is **historical
  reference only**. New offsets must be discovered from the 32-bit `.so`.
- The recovered hook `reference/hook_recovered.js` is arm64-offset based. Treat as
  behaviour documentation, not runnable code on 32-bit.
- Heavy work (decompile, disassemble, patch, repack, sign) stays in GitHub Actions.
  Local PC: research + local server + emulator/adb/logcat only.

## Plan

1. Acquire stock v18.1.01 XAPK/APKM; extract `armeabi-v7a` split + base + OBB/assets.
   Store binaries in a private asset repo, not in this repo.
2. Add a GitHub Actions job: jadx decompile of base + `llvm-objdump` of the 32-bit
   `libFIFAMobileNeon.so`; publish text dumps as artifacts.
3. Re-derive bootstrap config fetch and `/g/game/batch` wire format from scratch.
   The old 10-key INI and CRC32 secret are hypotheses to re-verify, not facts.
4. Build a minimal local server from the new findings.
5. Boot stock 32-bit APK in BareNox with the local server; capture requests/logcat.
6. Only then patch anything, one change at a time, with evidence logged.

## Immediate next step

Find a reliable source for the stock v18.1.01 armeabi-v7a APK/XAPK and wire the
Actions analysis job to it. Do not build locally.
