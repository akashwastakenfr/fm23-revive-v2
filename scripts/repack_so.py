#!/usr/bin/env python3
"""Replace lib/arm64-v8a/libFIFAMobileNeon.so inside a signed APK build.

Keeps every other entry byte-identical (STORED entries stay STORED, deflated
stay deflated), which preserves the uncompressed resources.arsc requirement.

Usage: repack_so.py <in.apk> <new.so> <out.apk>
"""
import sys
import zipfile
from pathlib import Path

SO_ENTRY = "lib/arm64-v8a/libFIFAMobileNeon.so"


def main() -> None:
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    src, so, dst = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    so_bytes = so.read_bytes()
    with zipfile.ZipFile(src, "r") as zin, zipfile.ZipFile(dst, "w") as zout:
        for item in zin.infolist():
            data = so_bytes if item.filename == SO_ENTRY else zin.read(item.filename)
            info = zipfile.ZipInfo(item.filename, date_time=item.date_time)
            info.compress_type = item.compress_type
            info.external_attr = item.external_attr
            zout.writestr(info, data)
    print(f"wrote {dst} ({dst.stat().st_size} bytes), .so {len(so_bytes)} bytes")


if __name__ == "__main__":
    main()
