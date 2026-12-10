#!/usr/bin/env python3
"""Prepare a runnable hook.js from hook_recovered.js for our own Frida-gadget build.

Transformations:
  1. Enable logging: FM18_VERBOSE=true and replace the empty `function log(msg) {}`
     with one that writes to logcat (tag FM18_HOOK) via __android_log_write.
  2. Remove the anti-tamper `__RT_OK` self-check (which unlinks hook.js and calls
     _exit(1) unless libneon_aux.so + GL_CACHE_REV are present) -> `const __RT_OK = true;`
     so the poller installs the hook as soon as libFIFAMobileNeon.so is mapped.
  3. Add a startup log right after the LIB constant.

Output: work/gadget/hook_local.js
"""
from pathlib import Path

SRC = Path("hook_recovered.js")
OUT = Path("work/gadget/hook_local.js")

src = SRC.read_text(encoding="utf-8", errors="replace")

# 1. enable logging
src = src.replace(
    "const FM18_VERBOSE = false;",
    "const FM18_VERBOSE = true;",
)
src = src.replace(
    "function log(msg) {}",
    "function log(msg) {\n"
    "  try { if (nativeLog) { const s = Memory.allocUtf8String(\"[FM18] \" + msg); nativeLog(4, LOG_TAG_PTR, s); } } catch (e) {}\n"
    "}",
)

# 2. remove anti-tamper (replace the whole __RT_OK IIFE with true)
start = src.index("const __RT_OK = (function () {")
end = src.index("})();", start) + len("})();")
src = src[:start] + "const __RT_OK = true;" + src[end:]

# 3. startup log after LIB constant
anchor = 'const LIB = "libFIFAMobileNeon.so";'
src = src.replace(
    anchor,
    anchor + '\nlog("hook_local: script loaded, LIB=" + LIB);',
    1,
)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(src, encoding="utf-8")
print(f"wrote {OUT} ({len(src)} bytes)")
