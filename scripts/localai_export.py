#!/usr/bin/env python3
"""Export each live skill as an Agent Skills zip for LocalAI import.

LocalAI (and other Agent Skills clients) import one zip per skill with
the skill folder at the zip root: <name>/SKILL.md plus support files.
This builds <outdir>/<name>.zip from .agents/skills/<name>/ for every
live skill. metadata.json and README.md are repo ledgers, not skill
content, so they are skipped (same rule as registry_sync.py).

Usage: python scripts/localai_export.py [outdir]   (default: dist/)
"""
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".agents" / "skills"
LEDGER_FILES = {"metadata.json", "README.md"}


def main():
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist"
    outdir.mkdir(exist_ok=True)
    for d in sorted(p for p in SKILLS.iterdir() if p.is_dir() and p.name != "shared"):
        if not (d / "SKILL.md").is_file():
            continue
        zpath = outdir / f"{d.name}.zip"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(d.rglob("*")):
                if f.is_file() and f.name not in LEDGER_FILES:
                    z.write(f, f"{d.name}/{f.relative_to(d)}")
            # ../shared/ links resolve one level above the skill folder;
            # bundle the referenced shared files at the zip root under
            # shared/ so the links keep working after import (the skill
            # folder sits at the zip root). Containment: only files inside
            # .agents/skills/shared, never absolute or .. paths.
            shared_root = (SKILLS / "shared").resolve()
            for f in sorted(d.rglob("*.md")):
                if not f.is_file():
                    continue
                text = f.read_text(encoding="utf-8", errors="replace")
                for ref in set(re.findall(r"\]\(\.\./shared/([^)]+)\)", text)):
                    if not ref or ref.startswith("/") or ".." in Path(ref).parts:
                        continue
                    src = (shared_root / ref).resolve()
                    if shared_root in src.parents and src.is_file():
                        arc = f"shared/{ref}"
                        if arc not in z.namelist():
                            z.write(src, arc)
        print(zpath)


if __name__ == "__main__":
    main()
