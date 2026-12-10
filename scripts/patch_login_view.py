#!/usr/bin/env python3
"""Statically apply bedo's `view_LOGINVIDEOVIEW -> animxml_WIFITIPS` swap.

hook_recovered.js does this at runtime (Interceptor.attach at 0x533a538).
The string is unique in the library, so the same effect can be baked into
libFIFAMobileNeon.so without Frida:

  "view_LOGINVIDEOVIEW" (19 bytes at 0x6ffdcae) -> "animxml_WIFITIPS\\0\\0\\0"

Usage:
  python3 source/scripts/patch_login_view.py <in.so> <out.so>
"""
import sys
from pathlib import Path

OLD = b"view_LOGINVIDEOVIEW"
NEW = b"animxml_WIFITIPS"


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])

    data = bytearray(src.read_bytes())
    hits = [i for i in range(len(data)) if data.startswith(OLD, i)]
    if len(hits) != 1:
        sys.exit(f"expected exactly 1 occurrence of {OLD!r}, found {len(hits)}")

    off = hits[0]
    assert len(NEW) <= len(OLD)
    data[off:off + len(OLD)] = NEW.ljust(len(OLD), b"\x00")
    dst.write_bytes(data)
    print(f"patched {OLD.decode()} at 0x{off:x} -> {NEW.decode()} ({dst})")


if __name__ == "__main__":
    main()
