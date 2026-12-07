#!/usr/bin/env python3
"""Create a brand kit workspace.

usage: init_kit.py <parent_dir> "<Brand Name>"

Creates <parent_dir>/<slug>-brand-kit/ with an inbox to drop anything into,
sorted asset folders, and an empty brand.json to fill in."""
import json
import re
import sys
from datetime import date
from pathlib import Path

FOLDERS = [
    "inbox",
    "assets/logo", "assets/fonts", "assets/luts", "assets/presets",
    "assets/audio", "assets/docs",
    "references/images", "references/videos", "references/thumbnails",
    "references/accounts", "references/voice/spoken", "references/voice/written", "references/about",
    "inbox/voice", "inbox/about",
    "analysis", "outputs/thumbnails", "outputs/profile", "outputs/skill",
]


KEEP = {"name", "role"}  # schema hints worth keeping in a fresh kit (colour names, type roles)


def blank(v, key=None):
    """Strip the schema's guidance strings so they never leak into outputs. The schema file keeps them."""
    if isinstance(v, dict):
        return {k: blank(x, k) for k, x in v.items() if not k.startswith("_")}
    if isinstance(v, list):
        out = [blank(x) for x in v]
        return [x for x in out if x not in ("", {}, None)] if all(isinstance(x, str) for x in v) else out
    if isinstance(v, str):
        return v if key in KEEP else ""
    return v


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "brand"


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    parent, name = Path(sys.argv[1]).expanduser(), sys.argv[2]
    slug = slugify(name)
    root = parent / f"{slug}-brand-kit"
    for f in FOLDERS:
        (root / f).mkdir(parents=True, exist_ok=True)
    skeleton = blank(json.loads((Path(__file__).parent.parent / "templates" / "brand.schema.json").read_text()))
    skeleton["meta"].update({"name": name, "slug": slug, "created": date.today().isoformat(),
                             "updated": date.today().isoformat(), "version": "0.1",
                             "kit_path": str(root.resolve())})
    bj = root / "brand.json"
    if not bj.exists():
        bj.write_text(json.dumps(skeleton, indent=2))
    (root / "inbox" / "README.txt").write_text(
        "Drop anything here: logos, fonts, LUTs, presets, screenshots of posts you love,\n"
        "reference videos, thumbnails, old brand docs. Then ask Claude to 'ingest the inbox'.\n\n"
        "inbox/voice/  YOUR OWN words, so Claude learns how you talk and write:\n"
        "              videos of you talking, voice notes, podcast clips, .srt captions,\n"
        "              and captions / posts / newsletters / messages as .txt or .csv\n"
        "inbox/about/  about YOU: bio, CV or LinkedIn PDF, press, about page, media kit, notes\n")
    (root / "references" / "accounts" / "accounts.md").write_text(
        "# Reference accounts\n\nOne per line: handle or URL, platform, and what you like about it.\n\n"
        "- @handle (Instagram): why\n")
    print(json.dumps({"kit": str(root), "slug": slug}))


if __name__ == "__main__":
    main()
