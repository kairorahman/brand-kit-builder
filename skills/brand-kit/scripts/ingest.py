#!/usr/bin/env python3
"""Sort everything in <kit>/inbox into the right asset folder and write analysis/manifest.json.

usage: ingest.py <kit_dir> [--copy]   (default moves files; --copy leaves the inbox intact)

Routing rules:
  fonts -> assets/fonts        luts -> assets/luts          presets -> assets/presets
  audio -> assets/audio        name contains 'logo'/'mark'/'icon' or vector -> assets/logo
  name contains 'thumb'/'cover' -> references/thumbnails
  other images -> references/images      videos -> references/videos
  docs -> assets/docs"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import (IMAGE_EXT, VIDEO_EXT, FONT_EXT, LUT_EXT, PRESET_EXT, VECTOR_EXT,  # noqa: E402
                     AUDIO_EXT, DOC_EXT)


def route(p: Path):
    ext, name = p.suffix.lower(), p.stem.lower()
    if ext in FONT_EXT:
        return "assets/fonts"
    if ext in LUT_EXT:
        return "assets/luts"
    if ext in PRESET_EXT:
        return "assets/presets"
    if ext in AUDIO_EXT:
        return "assets/audio"
    if any(k in name for k in ("logo", "wordmark", "monogram", "mark", "icon")) and (ext in IMAGE_EXT or ext in VECTOR_EXT):
        return "assets/logo"
    if ext in {".svg", ".ai", ".eps"}:
        return "assets/logo"
    if ext in IMAGE_EXT:
        if any(k in name for k in ("thumb", "cover", "yt", "youtube")):
            return "references/thumbnails"
        return "references/images"
    if ext in VIDEO_EXT:
        return "references/videos"
    if ext in DOC_EXT:
        return "assets/docs"
    return None


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    kit = Path(sys.argv[1]).expanduser()
    copy = "--copy" in sys.argv
    inbox = kit / "inbox"
    moved, skipped = [], []
    for p in sorted(inbox.rglob("*")):
        if not p.is_file() or p.name.startswith(".") or p.name == "README.txt":
            continue
        dest_dir = route(p)
        if not dest_dir:
            skipped.append(str(p.relative_to(kit)))
            continue
        dest = kit / dest_dir / p.name
        i = 1
        while dest.exists():
            dest = kit / dest_dir / f"{p.stem}-{i}{p.suffix}"
            i += 1
        (shutil.copy2 if copy else shutil.move)(str(p), str(dest))
        moved.append({"from": p.name, "to": str(dest.relative_to(kit))})

    manifest = {}
    for folder in ["assets/logo", "assets/fonts", "assets/luts", "assets/presets", "assets/audio",
                   "assets/docs", "references/images", "references/videos", "references/thumbnails"]:
        manifest[folder] = sorted(f.name for f in (kit / folder).glob("*") if f.is_file() and not f.name.startswith("."))
    (kit / "analysis").mkdir(exist_ok=True)
    (kit / "analysis" / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print(json.dumps({"moved": moved, "unrecognised": skipped, "manifest": manifest}, indent=2))


if __name__ == "__main__":
    main()
