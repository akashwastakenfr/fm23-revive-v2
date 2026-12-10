#!/usr/bin/env python3
"""Build the Frida-gadget APK from the golden-stock build.

Steps:
  1. Patch AndroidManifest.xml (binary AXML): swap the appComponentFactory string
     "androidx.core.app.CoreComponentFactory" -> "com.ea.gp.fifamobile.GadgetLoadFactory"
     (both exactly 38 chars, byte-for-byte in-place, no string-pool resizing).
  2. Repack: keep every base entry except AndroidManifest.xml and META-INF/*,
     preserving each entry's compression (resources.arsc must stay STORED).
  3. Add: patched AndroidManifest.xml, lib/arm64-v8a/libgadget.so,
     lib/arm64-v8a/libgadget.config.so, and classes5.dex.

Usage: build_gadget_apk.py <base.apk> <out_unaligned.apk>
"""
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GADGET_DIR = ROOT / "work" / "gadget"
DEX = GADGET_DIR / "loader_proj" / "build" / "apk" / "classes.dex"
GADGET_SO = GADGET_DIR / "lib" / "arm64-v8a" / "libgadget.so"
GADGET_CFG = GADGET_DIR / "lib" / "arm64-v8a" / "libgadget.config.so"

OLD = "androidx.core.app.CoreComponentFactory"
NEW = "com.ea.gp.fifamobile.GadgetLoadFactory"
assert len(OLD) == len(NEW) == 38, (len(OLD), len(NEW))


def main():
    base = Path(sys.argv[1])
    out = Path(sys.argv[2])

    # 1. read + patch manifest
    manifest = zipfile.ZipFile(base).read("AndroidManifest.xml")
    old_b = OLD.encode("utf-16-le")
    new_b = NEW.encode("utf-16-le")
    idx = manifest.find(old_b)
    assert idx != -1, "appComponentFactory string not found"
    assert manifest.count(old_b) == 1, "string occurs more than once"
    manifest = manifest[:idx] + new_b + manifest[idx + len(old_b):]

    out.parent.mkdir(parents=True, exist_ok=True)
    zin = zipfile.ZipFile(base, "r")
    zout = zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED)

    def add(path, data, compress=zipfile.ZIP_DEFLATED):
        zout.writestr(path, data, compress_type=compress)

    # copy base entries, preserving compression for STORED entries
    for info in zin.infolist():
        name = info.filename
        if name == "AndroidManifest.xml" or name.startswith("META-INF/"):
            continue
        data = zin.read(name)
        zout.writestr(name, data, compress_type=info.compress_type)

    # 2. new entries
    add("AndroidManifest.xml", manifest)
    add("classes5.dex", DEX.read_bytes())
    add("lib/arm64-v8a/libgadget.so", GADGET_SO.read_bytes())
    add("lib/arm64-v8a/libgadget.config.so", GADGET_CFG.read_bytes())

    zout.close()
    zin.close()
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
