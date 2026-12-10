# Project state

> **ARCHIVED — arm64 path abandoned 2026-12-10.** See `docs/STRATEGY_32BIT.md`.
> Everything below describes the old arm64 golden-`.so` attempt. Kept as history only.

> Confirmed facts, hypotheses and unknowns are kept separate on purpose.
> Source: `JOURNAL.md` (2026-12-01) and `discoveries/009_*` from `fm-revive`.

## Targets

- **Our stock client:** `com.ea.gp.fifamobile` **v18.0.04** (versionCode 40211).
- **Reference mod ("bedo gaming"):** `FIFA_Mobile.apk` **v18.1.01** — boots to the game menu. Ground truth.

## Confirmed

- Bootstrap config fetch works against a local server. The INI **must** have a `[default]`
  section; `manifest_crc` and manifest lengths must be `0` or the client loops forever.
- `/g/game/batch` uses a protobuf-like wire format. `BatchResponse.field3` is a real
  checksum: `crc32(payload + BATCH_CHECKSUM_SECRET)` with secret `22ecd02d437fdc88`.
- The first non-empty reply needs a 14-byte trailer with `w2 = 1` (identity byte decoder).
- Bedo's `.so` differs from stock by exactly **66 bytes in 4 ranges** (golden patch).
  The only string change is the config host → `http://127.0.0.1:8080/config/`.
- The golden `.so` **alone does not** start an embedded server; that lives in
  `libneon_aux.so` + the Frida gadget + external `hook.js`.
- The hook was recovered and lives at `reference/hook_recovered.js`, with offsets
  mapped to our v18.0.04 lib.
- Best build: a **Frida-gadget APK** that loads the recovered hook. It fires
  `connect/auth`, `connect/token`, `system/session/create`, `user/load` and reaches
  `FrontEndNode`.

## Current blocker (confirmed)

With the gadget build, ~27 s in, `FrontEndNode` crashes with `SIGSEGV`
(`SEGV_MAPERR`, fault addr `0x18`):

- crash frame `pc 0x4ecb87c`: `ldp x9, x8, [x8,#0x18]`
- `x8` is the null return of a virtual call at `0x4ecb874`
- the stripped function returning null is `0x518f8d4`

A single null-guard does not help — it is a **chain** of null derefs; faking the
object only moves the crash to `0x0`. The real object must be supplied.

Key behavioural difference: our client performs `system/session/create` and
`user/load`; bedo's captured working flow does **none** of these — it goes
`settings → loginvideo → telemetry+settings → player_leveling/crafting/constants → menu`.

## Ranked next steps (hypotheses, not yet proven)

1. Make our client **skip session creation** like bedo's. Force the "already have a
   session / logged in" state.
2. **Decisive cheap test:** run bedo's APK against *our* server (our server owns
   `127.0.0.1:8080`, so its embedded server cannot bind). If bedo reaches the menu,
   the server is proven correct and the bug is purely in our client/hook.
3. If the base version is the cause, rebase onto bedo's v18.1.01 Java/resources.
4. Provide fully valid session/user objects with the exact schema instead of stubs.

## Dead ends — do not retry

- Non-zero `manifest_crc`/lengths → infinite manifest re-download loop.
- `mov w0,#1; ret` on `0x1206d10` → skips required side effects; force the return only.
- Empty `session/create` reply → same crash.
- Single null-guard at the crash site → just relocates the crash.
- Full `apktool d` resource decode of the 92 MB base → hangs; use the binary-AXML swap.
- `adb backup` / `run-as` to extract bedo's hook → blocked (no root, not debuggable).
- Chasing SafetyNet as *the* blocker → bedo also lacks the key yet reaches the menu.

## Also outstanding

Localized strings render blank while literal text renders fine. `manifest.db`
`db_EN_US` does contain the labels; runtime `locdb` is encrypted and the client also
fetches a custom-compressed `manifest.db.zip` we cannot yet regenerate. Bedo's hook
rewrites SQL `db_AR_SA → db_EN_US` and zeroes the SQLite key for a plaintext `loc.db`.
This is secondary — get the menu first.
