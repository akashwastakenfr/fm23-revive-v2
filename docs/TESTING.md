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
| Python (portable/embeddable zip) | runs `server/main.py` | ~11 MB, unzip and run `python.exe`; no installer, no PATH changes |
| `adb` | talk to the emulator | ships inside LDPlayer/MuMu/Nox install folders — no separate download needed |
| Emulator | runs the APK | see below |

The old Python server is a few hundred KB. It is not a heavy process.

## 2. Emulator choice (research findings — verify yourself)

Web research (Guru99 + Codersera, 2026 — both affiliate-style, so treat as leads)
converges on these for weak PCs:

1. **NoxPlayer Lite** — "low-memory launcher", Android 5/7/9, works on 1–2 GB RAM,
   VT optional. Officially from `bignox.com`. Best fit for a true low-end Tiny10 box.
   Caveat: older Android versions; check FIFA Mobile 23 launches on it.
2. **LDPlayer (9/14)** — editor's choice on Guru99 and known-good for FIFA Mobile,
   root toggle, built-in adb. Needs **≥4 GB RAM and VT enabled**; heavier than Nox Lite.
   Use this if the machine can spare the RAM.
3. **MuMu / MuMu Nebula** — Android 12, optimised for low-end PCs, reportedly
   ~3 s startup. Some sources say the Nebula build is **delisted** — only download
   from the official MuMu site, never a third-party mirror.

Avoid (widely reported as unsuitable on 2 GB / no VT / no GPU): Genymotion,
BlueStacks 5 standard, MEmu standard, Droid4X, Andy, standard Nox (use Lite).

**We do not need smooth 60 FPS.** We only need the client to reach `FrontEndNode`,
perform its requests, and produce logs. So the lightest emulator that boots the APK
wins — pick NoxPlayer Lite first, fall back to LDPlayer if it fails.

## 3. Emulator setup (light config)

- RAM: 2 GB (3 GB if LDPlayer and host has ≥4 GB).
- CPU: 2 cores. Resolution 720p, FPS cap 30.
- Graphics: try DirectX/OpenGL, whichever boots (Nox has a toggle).
- Root: enable only if a future step needs Frida-server or a system CA cert.
- Import the local HTTP proxy/CA **only** if doing MITM; the gadget build redirects
  `curl` URLs itself (see `reference/hook_recovered.js`, `CURLOPT_URL` hook).

## 4. The test loop

```bat
REM 1. start local server (portable python, from repo root of the old work)
C:\path\to\python.exe server\main.py

REM 2. install the build downloaded from the GitHub Actions artifact
adb connect 127.0.0.1:<emulator-adb-port>
adb install -r fm23-build.apk
adb shell am start -n com.ea.gp.fifamobile/.FifaMainActivity

REM 3. watch the hook + crash
adb logcat -s FM18_HOOK
adb logcat -b crash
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
