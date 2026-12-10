#!/usr/bin/env python3
"""Inject our own UI strings into the served manifest.db locale tables.

The working bedo APK gets its login labels from Frida hook.js, which we cannot
extract. This script gives us a controlled alternative: rewrite the `data`
column for known localization keys in every locale-like table of the plain
SQLite manifest served at /cdn/manifest.db.

Usage:
  python3 source/scripts/patch_localization.py --restore
  python3 source/scripts/patch_localization.py \
      --set LoginAlert_New_Title_FACEBOOK="OUR FACEBOOK" \
      --set LoginAlert_New_Title_GOOGLE="OUR GOOGLE" \
      --set LoginAlert_New_Title_NUCLEUS="OUR EA ACCOUNT"

Note: the client sometimes requests /cdn/manifest.db.zip, a custom compressed
format we cannot yet regenerate. This patch affects the plain DB only.
"""
import argparse
import shutil
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parents[2] / "server" / "data" / "cdn" / "manifest.db"
BACKUP = DB.with_suffix(".db.unpatched")

# Tables in manifest.db that carry (id, data) localization pairs.
LOCALE_TABLES = [
    "db_EN_US", "db_EN_GB", "db_EN", "db_default", "db_main", "db_text",
    "db_strings", "db_localization", "db_lang", "db_BOOTSTRAP",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    ap.add_argument("--restore", action="store_true")
    args = ap.parse_args()

    if args.restore:
        shutil.copy2(BACKUP, DB)
        print(f"restored {DB}")
        return

    if not args.set:
        ap.error("provide at least one --set KEY=VALUE")

    pairs = []
    for item in args.set:
        if "=" not in item:
            ap.error(f"bad --set value: {item}")
        key, value = item.split("=", 1)
        pairs.append((key, value))

    if not BACKUP.exists():
        shutil.copy2(DB, BACKUP)

    con = sqlite3.connect(DB)
    tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    changed = 0
    for table in LOCALE_TABLES:
        if table not in tables:
            continue
        cols = [r[1] for r in con.execute(f'PRAGMA table_info("{table}")')]
        if "id" not in cols or "data" not in cols:
            continue
        for key, value in pairs:
            cur = con.execute(
                f'UPDATE "{table}" SET data=? WHERE id=?', (value, key)
            )
            changed += cur.rowcount
    con.commit()
    con.close()
    print(f"patched {changed} rows across locale tables: {pairs}")


if __name__ == "__main__":
    main()
