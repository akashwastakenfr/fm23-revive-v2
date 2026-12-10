#!/usr/bin/env python3
"""Static equivalent of bedo's hook login bypass.

hook_recovered.js does two things inside FrontEndNode._determineNextState:
  1. writes obj+0x344 = 1 ("login video skipped") before the call
  2. forces the function at 0x5901524 to return 0

Static equivalents (v18.0.04, file offset == VA in the first LOAD):
  0x4ed0a64: ldrb w8,[x19,#0x344]  -> orr w8, wzr, #1   (flag always 1)
             394d1268              -> 320003e8
  0x4ed0ae0: tbz w0,#0,0x4ed0b08   -> b 0x4ed0b08       (always "proceed")
             36000140              -> 1400000a

Both instructions are copied from the function's own code (0x4ed0aa4 uses the
same `orr w8, wzr, #1`), so encodings are guaranteed valid.

Usage: patch_skip_login.py <in.so> <out.so>
"""
import sys
from pathlib import Path

PATCHES = [
    (0x4ed0a64, bytes.fromhex("68124d39"), bytes.fromhex("e8030032")),
    (0x4ed0ae0, bytes.fromhex("40010036"), bytes.fromhex("0a000014")),
]


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    data = bytearray(src.read_bytes())
    for off, old, new in PATCHES:
        cur = bytes(data[off:off + 4])
        if cur != old:
            sys.exit(f"unexpected bytes at {off:#x}: {cur.hex()} != {old.hex()}")
        data[off:off + 4] = new
        print(f"patched {off:#x}: {old.hex()} -> {new.hex()}")
    dst.write_bytes(data)
    print(f"wrote {dst} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
