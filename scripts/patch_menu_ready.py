#!/usr/bin/env python3
"""Force the "backend startup assets" gate + no-op error/resource suppressors.

Statically ports the remaining active hooks from bedo's hook_recovered.js:

  0x1206d10  fn returns 1 only if three internal conditions hold; the hook uses
             Interceptor.attach onLeave -> ret.replace(1). The function BODY
             MUST STILL RUN (it makes side-effect calls 0x116ee9c, 0x1176814,
             0x117fbb0 that actually initialise the backend). So we force the
             return value to 1 on each of its three return paths, preserving
             the body:
                0x1206d34 mov w0,wzr   -> mov w0,#1   (check()==0 path)
                0x1206d4c cset w0,ne   -> mov w0,#1   (success path)
                0x1206d58 mov w0,wzr   -> mov w0,#1   (byte[+0x2824]==0 path)
  0x12061dc  void(ptr) replaced with an empty function -> ret
  0x4f5af74  void(ptr) replaced with an empty function -> ret
  0x12029f8  void(ptr,ptr) "resourceError suppressed"   -> ret

Usage: python3 source/scripts/patch_menu_ready.py <in.so> <out.so>
"""
import sys
from pathlib import Path

PATCHES = {
    # 0x1206d10 "backend startup assets" — force return 1 (body preserved).
    0x1206D34: bytes.fromhex("20008052"),  # mov w0,wzr -> mov w0,#1
    0x1206D4C: bytes.fromhex("20008052"),  # cset w0,ne -> mov w0,#1
    0x1206D58: bytes.fromhex("20008052"),  # mov w0,wzr -> mov w0,#1
    0x12061DC: bytes.fromhex("c0035fd6"),  # ret
    0x4F5AF74: bytes.fromhex("c0035fd6"),  # ret
    0x12029F8: bytes.fromhex("c0035fd6"),  # ret
    # EA::Nimble::Nexus3::NimbleCppNexusGoogleAuthenticator::setup() —
    # bedo's hook replaces this with a no-op ("guest only"), which makes the
    # login flow fall through to the anonymous/guest path.
    0x16436E0: bytes.fromhex("c0035fd6"),  # ret
    # BatchCallContext._decryptPayload -> passthrough. The server sends plain
    # payloads; without this the client "decrypts" them into garbage and the
    # user/session objects never materialise.
    # ldr x9, [x0] ; str x9, [x8] ; ret   (same 12 bytes as hook patchCode)
    0x54A4124: bytes.fromhex("090040f9090100f9c0035fd6"),
}

EXPECT_PREFIX = {
    0x1206D34: "e0031f2a",  # mov w0,wzr (LE of 2a1f03e0)
    0x1206D4C: "e0079f1a",  # cset w0,ne (LE of 1a9f07e0)
    0x1206D58: "e0031f2a",  # mov w0,wzr (LE of 2a1f03e0)
    0x12061DC: "ff8302d1",  # sub sp
    0x4F5AF74: "ff0303d1",  # sub sp
    0x12029F8: "ff4302d1",  # sub sp
    0x16436E0: "ffc302d1",  # sub sp,sp,#0xb0 (LE of d102c3ff)
    0x54A4124: "ff0302d1",  # sub sp,sp,#0x80
}


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    data = bytearray(src.read_bytes())
    for addr, new in PATCHES.items():
        cur = bytes(data[addr : addr + len(new)])
        exp = EXPECT_PREFIX[addr]
        if cur[: len(exp) // 2].hex() != exp:
            sys.exit(f"unexpected bytes at {addr:#x}: {cur.hex()} (want {exp}..)")
        data[addr : addr + len(new)] = new
        print(f"patched {addr:#x}: {cur[:4].hex()} -> {new.hex()}")
    dst.write_bytes(data)
    print(f"wrote {dst} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
