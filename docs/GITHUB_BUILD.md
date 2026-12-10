# Building on GitHub (heavy work off the PC)

The Tiny10 machine only does research, a small local server, and emulator/adb testing.
Everything CPU/IO-heavy runs in GitHub Actions.

## Rules

- No APK, `.so`, DB, or game asset is committed to this repo. GitHub files stay tiny.
- The GitHub PAT on this PC is **not** an Actions secret by default. If private assets
  are needed, create a **fine-grained, read-only** token scoped to the asset repo and
  store it as a repo secret named `ASSETS_TOKEN`. Never paste tokens into files here.
- Build outputs are published as **Actions artifacts** (90-day retention) or a
  **GitHub Release** in a private asset repo, then downloaded to the PC for adb install.

## Asset source (to decide)

The old project's binaries (`FIFA_Mobile.apk` ~200 MB, `libFIFAMobileNeon.so.original`,
`manifest.db`, 1,138 assets) are not in this repo. Recommended: a private repo such as
`fm23-assets` holding them as a Release, fetched by Actions via `ASSETS_TOKEN`.

## Pipeline design

| Job | Tools | Output |
| --- | --- | --- |
| `fetch-assets` | curl + `ASSETS_TOKEN` | cached APK, `.so`, manifest, assets |
| `analyze` | jadx (Docker) / llvm-objdump | decompiled Java + disassembly text dumps |
| `patch` | Python (`scripts/apply_golden_patch.py`, `patch_*.py`) | patched `.so` + hook |
| `repack` | apktool, zipalign, apksigner | signed APK artifact |
| `publish` | upload-artifact / Release | downloadable build |

Trigger: `workflow_dispatch` from the Actions tab. Start with `analyze` only — no
repack until the asset source and build scripts are confirmed.

## Current workflow

`.github/workflows/build.yml` is an intentionally small, runnable skeleton. It proves
the pipeline can check out and run Python, and marks the real jobs as TODO. It will be
fleshed out once the private asset repo exists.

## Local side of the loop

1. Download the artifact (browser or `gh release download`).
2. `adb install -r <apk>` on the lightweight emulator.
3. Run the local server on the PC (light Python process).
4. Watch `adb logcat -s FM18_HOOK` and server request logs.
5. Push findings back as docs/notes; let Actions do the next build.
