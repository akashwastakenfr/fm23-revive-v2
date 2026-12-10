#!/usr/bin/env python3
"""Apply the working-reference binary patch to libFIFAMobileNeon.so.

The reference APK (FIFA_Mobile.apk, v18.1.01) ships an ARM64
libFIFAMobileNeon.so that is byte-identical to our v18.0.04
libFIFAMobileNeon.so.original except for 66 bytes in 4 ranges.

Instead of hardcoding addresses, this script diffs the reference .so
against the original and copies the reference bytes over. It refuses to
run if the two files are not the same size or if the number of differing
bytes is unexpected, so a wrong reference cannot silently corrupt output.

Usage:
  python3 source/scripts/apply_golden_patch.py \
      --original libFIFAMobileNeon.so.original \
      --reference work/ref/libFIFAMobileNeon.so.ref \
      --output work/lib/arm64-v8a/libFIFAMobileNeon.so.golden
"""
import argparse
import hashlib
import shutil
import sys

EXPECTED_DIFF_BYTES = 66


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--original", required=True)
    ap.add_argument("--reference", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    org = bytearray(open(args.original, "rb").read())
    ref = open(args.reference, "rb").read()

    if len(org) != len(ref):
        sys.exit(f"size mismatch: {len(org)} vs {len(ref)}")

    offsets = [i for i, (a, b) in enumerate(zip(org, ref)) if a != b]
    if len(offsets) != EXPECTED_DIFF_BYTES:
        sys.exit(
            f"unexpected diff count {len(offsets)} (want {EXPECTED_DIFF_BYTES}); "
            "reference may be the wrong build"
        )

    groups = []
    cur = [offsets[0]]
    for off in offsets[1:]:
        if off - cur[-1] <= 16:
            cur.append(off)
        else:
            groups.append(cur)
            cur = [off]
    groups.append(cur)

    for off in offsets:
        org[off] = ref[off]

    with open(args.output, "wb") as f:
        f.write(org)

    print(f"patched {len(offsets)} bytes in {len(groups)} ranges:")
    for g in groups:
        print(f"  0x{g[0]:x}-0x{g[-1]:x} ({len(g)} bytes)")
    print(f"output sha256: {sha256(args.output)}")
    print(f"reference sha256: {sha256(args.reference)}")


if __name__ == "__main__":
    main()
