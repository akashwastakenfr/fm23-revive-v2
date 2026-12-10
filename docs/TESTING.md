# Testing on Tiny10 — the light possible loop

No emulator-heavy build work happens on this PC. The local side is only:
**browser research + tiny Python server + emulator/adb + logcat.**

Because our best build uses an embedded **Frida gadget**, we do **not** need a rooted
emulator for the main flow — the hook redirects traffic in-process. Root is only
needed if we later switch to system-wide Frida-server / MITM CA installs.

## 1. Local tools (all small, no installers)

| Tool | Why | Notes |
| --- | --- | --- |
| Chrome | research + this repo | already working via browse |
| Python (portable/embeddable zip) | runs `server/main.py` | installed locally at `python-portable\python.exe` (3.11.9, 10.7 MB); no installer |
| `adb` | talk to the emulator | ships inside BareNox at `NoxPlayer\Nox\bin\adb.exe` — no separate download |
| Emulator | runs the APK | see below |

The old Python server is a few hundred KB. It is not a heavy process.

## 2. Emulator: BareNox (chosen)

[`akshayalix/BareNox`](https://github.com/akshayalix/BareNox) is a portable,
debloated NoxPlayer. It is the lightest practical option here:

- Release zip is only **10.7 MB** (`BareNox_04-10-23.zip`, v1).
- `Setup.bat` downloads the official full Nox package from `bignox.com` and
  **extracts** it into `NoxPlayer\Nox` with bundled 7-Zip — no installer, no services.
- `Debloat.bat` removes a pile of `/system/app` bloat and installs Nova Launcher.
- `RunNox.bat` runs it; `RunNox-Root.bat` runs with `-root:true`.
- `adb.exe` is included at `NoxPlayer\Nox\bin\adb.exe`.

**Direction change (2026-12-10):** arm64 is abandoned. We now target the
**armeabi-v7a** build, which the 32-bit Nox core runs via `libhoudini`.
See `docs/STRATEGY_32BIT.md`. The 64-bit core swap below is no longer needed.

**Important finding (2026-12-10):** BareNox's default `Setup.bat` pulls the
**32-bit** Nox package. Verified locally after setup:
`ro.build.version.release=7.1.2`, `ro.product.cpu.abi=x86`,
`ro.product.cpu.abilist=x86,armeabi-v7a,armeabi` — no arm64 translation.
Our golden native lib is ARM64, so the default core cannot run it.

Fix: replace the extracted core with Nox's official **64-bit** package:
`https://www.bignox.com/en/download/fullPackage/win_64?beta`
Download, extract over `NoxPlayer\Nox` with bundled 7-Zip (`-y`), then re-copy
`Tools\Scripts\*` into `NoxPlayer\`. Verify `abilist64` and `houdini64` after boot.

Other caveats: repo cannot stop Nox installing `BigNoxVM`; acceptable. Still far
lighter than BlueStacks/LDPlayer. If 64-bit Nox still cannot run the build, fall
back to LDPlayer (needs ≥4 GB RAM + VT).

**We do not need smooth 60 FPS** — only boot-to-`FrontEndNode`, requests, and logs.

## 3. BareNox setup (light config)

```bat
REM 1. get the small release
curl -L -o BareNox.zip https://github.com/akshayalix/BareNox/releases/download/v1/BareNox_04-10-23.zip
REM 2. extract, then in the extracted folder:
Setup.bat        REM downloads + extracts portable Nox into NoxPlayer\Nox
REM 3. first boot with root so debloat can remount /system:
RunNox-Root.bat
REM 4. with Nox running:
Debloat.bat      REM adb root + remount, removes bloat, installs Nova
REM 5. IMPORTANT: swap in the 64-bit core (see section 2)
curl -L -o Nox64.exe https://www.bignox.com/en/download/fullPackage/win_64?beta
Tools\7-Zip\7za.exe x -y Nox64.exe -oNoxPlayer\Nox
copy Tools\Scripts\* NoxPlayer\
REM 6. first boot rooted, run Debloat.bat again if needed, then restart normal
```

Inside Nox settings: RAM 2 GB, CPU 2 cores, 720p, FPS cap 30. Try DirectX vs
OpenGL if it will not boot. We only need root for a future Frida-server/system-CA
step — the gadget build redirects URLs in-process (see `CURLOPT_URL` hook in
`reference/hook_recovered.js`), so plain `RunNox.bat` is normally enough.

Import a local HTTP proxy/CA **only** if doing MITM.

## 4. The test loop

```bat
REM 1. start local server (portable python, from repo root of the old work)
C:\path\to\python.exe server\main.py

REM 2. install the build downloaded from the GitHub Actions artifact
REM    adb ships with BareNox:
BareNox\NoxPlayer\Nox\bin\adb.exe devices
BareNox\NoxPlayer\Nox\bin\adb.exe install -r fm23-build.apk
BareNox\NoxPlayer\Nox\bin\adb.exe shell am start -n com.ea.gp.fifamobile/.FifaMainActivity

REM 3. watch the hook + crash
BareNox\NoxPlayer\Nox\bin\adb.exe logcat -s FM18_HOOK
BareNox\NoxPlayer\Nox\bin\adb.exe logcat -b crash
```

Capture per run:
- server request log (`server/data/captures/*.json` equivalent)
- `adb logcat -s FM18_HOOK` output
- tombstone/crash frames (pc, fault addr, backtrace)
- screen state where it stopped (loading %, menu, dialog)

## 5. The decisive cheap test (do this before more patching)

Run **bedo's APK against our server**. Our server owns `127.0.0.1:8080`, so bedo's
embedded server cannot bind and its client must fall through to ours.
- If bedo reaches the game menu → the server is proven correct; the bug is entirely
  in our client/hook/base version.
- If bedo also fails → the server is the variable; fix that first.

## 6. Push results back

Notes, logs (small text only) and findings go into GitHub as docs/issues.
The APK, `.so`, DBs and captures stay on this PC / in the private asset repo.
GitHub Actions does the next build.
