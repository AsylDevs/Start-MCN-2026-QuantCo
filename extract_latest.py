#!/usr/bin/env python3
"""Extract the newest (or a chosen) case zip using the key recorded in KEYS.md.

No API key needed. Needs 7-Zip (`brew install p7zip`) and the case zips in cases/.
  ./extract_latest.py            # newest game in KEYS.md
  ./extract_latest.py 5          # a specific game
Output: cases/extracted/case_NNN/ (policy.txt, description.txt, invoices.pdf, photo.*)
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
keys = {}
for line in (ROOT / "KEYS.md").read_text().splitlines():
    m = re.match(r"\|\s*(\d+)\s*\|\s*`([^`]+)`", line)
    if m:
        keys[int(m.group(1))] = m.group(2)
if not keys:
    sys.exit("KEYS.md has no keys yet")

game = int(sys.argv[1]) if len(sys.argv) > 1 else max(keys)
if game not in keys:
    sys.exit(f"no key for game {game}; known: {sorted(keys)}")
zip_path = next((p for p in (ROOT / "cases" / f"case_{game:03d}.zip", ROOT / "cases" / f"case_{game}.zip") if p.exists()), None)
if not zip_path:
    sys.exit(f"cases/case_{game:03d}.zip not found (download cases from the Drive, see cases/README.md)")
exe = shutil.which("7z") or shutil.which("7zz") or shutil.which("7za") or sys.exit("7z not found: brew install p7zip")
out = ROOT / "cases" / "extracted" / f"case_{game:03d}"
subprocess.run([exe, "x", str(zip_path), f"-p{keys[game]}", f"-o{out}", "-y"], check=True, capture_output=True)
print(f"game {game} -> {out}")
for p in sorted(out.rglob("*")):
    if p.is_file():
        print("  ", p.relative_to(out))
