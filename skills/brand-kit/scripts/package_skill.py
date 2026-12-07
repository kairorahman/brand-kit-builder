#!/usr/bin/env python3
"""Package the finished kit as a standalone '<slug>-brand' skill that Claude uses day to day.

usage: package_skill.py <kit_dir> [--install] [--no-assets]

Expects <kit>/outputs/skill/SKILL.md (written by Claude from templates/client-skill.md).
Builds <kit>/outputs/skill/<slug>-brand/ containing:
  SKILL.md, brand.json, brand.md (if present),
  assets/ (fonts, LUTs, logo set, avatar) unless --no-assets,
  templates/ + scripts/thumbnail.py + render.py so it can still render on-brand covers
and zips it to <kit>/outputs/<slug>-brand-skill.zip (upload in claude.ai > Settings >
Capabilities > Skills, or unzip into ~/.claude/skills/).
--install copies it to ~/.claude/skills/<slug>-brand for Claude Code on this machine."""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    kit = Path(sys.argv[1]).expanduser()
    brand = json.loads((kit / "brand.json").read_text())
    slug = brand["meta"].get("slug") or "brand"
    name = f"{slug}-brand"
    skill_md = kit / "outputs" / "skill" / "SKILL.md"
    if not skill_md.exists():
        print(f"error: write {skill_md} first (from templates/client-skill.md)", file=sys.stderr); sys.exit(1)
    dest = kit / "outputs" / "skill" / name
    if dest.exists():
        shutil.rmtree(dest)
    (dest / "scripts").mkdir(parents=True)
    shutil.copy2(skill_md, dest / "SKILL.md")
    shutil.copy2(kit / "brand.json", dest / "brand.json")
    if (kit / "brand.md").exists():
        shutil.copy2(kit / "brand.md", dest / "brand.md")
    if "--no-assets" not in sys.argv:
        for sub in ("assets/fonts", "assets/luts", "assets/logo", "outputs/profile"):
            s = kit / sub
            if s.exists() and any(s.iterdir()):
                shutil.copytree(s, dest / "assets" / Path(sub).name, dirs_exist_ok=True)
        # brand.json paths point at assets/fonts etc.; keep them working inside the skill
    shutil.copytree(HERE.parent / "templates", dest / "templates",
                    ignore=shutil.ignore_patterns("brand.schema.json", "client-skill.md"))
    for f in ("thumbnail.py", "render.py", "_common.py"):
        shutil.copy2(HERE / f, dest / "scripts" / f)
    # make the skill folder look like a kit to thumbnail.py
    (dest / "outputs").mkdir(exist_ok=True)
    if (dest / "assets" / "profile").exists():
        shutil.copytree(dest / "assets" / "profile", dest / "outputs" / "profile", dirs_exist_ok=True)
        shutil.rmtree(dest / "assets" / "profile")
    z = shutil.make_archive(str(kit / "outputs" / f"{name}-skill"), "zip", dest.parent, name)
    installed = None
    if "--install" in sys.argv:
        target = Path.home() / ".claude" / "skills" / name
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(dest, target)
        installed = str(target)
    size = sum(f.stat().st_size for f in dest.rglob("*") if f.is_file())
    print(json.dumps({"skill": str(dest), "zip": z, "installed": installed, "size_mb": round(size / 1e6, 1)}))


if __name__ == "__main__":
    main()
