# FM23 Revive v2

A fresh, human-readable continuation of the **FIFA Mobile 23 local-server revival**.

Curated from `akashwastakenfr/fm-revive` (kept as the historical record). This repo
contains no APKs, native libraries, databases, game assets, or secrets — only docs,
small analysis scripts, and the recovered Frida hook as text.

## How we work

| Where | What happens |
| --- | --- |
| **This PC (Tiny10)** | Research in the browser, run the small local Python server, drive **BareNox** (portable NoxPlayer) with its bundled `adb`, read logcat. **No builds, no repacking, no decompiling here.** |
| **GitHub** | All heavy work in GitHub Actions: jadx/Ghidra-style analysis, patching, APK repack/sign, artifacts. See `docs/GITHUB_BUILD.md`. |

## Ground rules

- Personal preservation and study only.
- Never redistribute the client, extracted assets, or copyrighted content.
- No access to EA systems/accounts, no cheating in live games.
- Secrets never enter this repo. The GitHub token is stored outside the repo on this PC.

## Current direction

**Fresh 32-bit path.** The arm64 golden-`.so` work is archived history. See
`docs/STRATEGY_32BIT.md` — new target is stock `armeabi-v7a` v18.1.01 in BareNox.

## Current state (archived arm64 history)

A recovered Frida hook plus a gadget-based build gets our v18.0.04 client through
auth and into `FrontEndNode`, where it crashes on a **chain of null dereferences**
during session creation. The reference "bedo" mod reaches the game menu. Full
details and ranked next steps: `docs/STATE.md`.

## Map

- `docs/STATE.md` — confirmed facts, current blocker, ranked next steps, dead ends
- `docs/PROTOCOL.md` — config fetch, `/g/game/batch` wire format, checksums, manifest
- `docs/BINARY_MAP.md` — curated native offsets
- `docs/TESTING.md` — lightweight emulator and the local test loop
- `docs/GITHUB_BUILD.md` — build pipeline design
- `scripts/` — seed analysis/patch scripts from the old repo (text only)
- `reference/hook_recovered.js` — recovered hook, offsets for v18.0.04
