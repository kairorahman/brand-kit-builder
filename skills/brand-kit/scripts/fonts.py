#!/usr/bin/env python3
"""Identify uploaded fonts, flag licence limits, and render a specimen sheet.

usage: fonts.py <kit_dir | font files...>

Reads each .otf/.ttf name table (family, style, designer, licence text/URL) and the
OS/2 table (weight, width, embedding permission). Groups files into families and
writes analysis/fonts.json + analysis/fonts.html (+ fonts.png when Chrome is
available) so Claude can see what each face looks like before assigning roles.

Licence flag: 'restricted' embedding, or 'demo'/'personal use' in the name or
licence text, means it must not be used in client deliverables without buying a
licence. Always surface that to the user."""
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import FONT_EXT, die  # noqa: E402

WIDTHS = {1: "ultra-condensed", 2: "extra-condensed", 3: "condensed", 4: "semi-condensed", 5: "normal",
          6: "semi-expanded", 7: "expanded", 8: "extra-expanded", 9: "ultra-expanded"}


def read_tables(data, offset=0):
    num = struct.unpack(">H", data[offset + 4:offset + 6])[0]
    tables = {}
    for i in range(num):
        rec = data[offset + 12 + 16 * i: offset + 28 + 16 * i]
        tag, _, off, length = struct.unpack(">4sIII", rec)
        tables[tag.decode("latin-1")] = (off, length)
    return tables


def name_table(data, off):
    _, count, str_off = struct.unpack(">HHH", data[off:off + 6])
    names = {}
    for i in range(count):
        pid, eid, lid, nid, length, noff = struct.unpack(">HHHHHH", data[off + 6 + 12 * i: off + 18 + 12 * i])
        raw = data[off + str_off + noff: off + str_off + noff + length]
        try:
            s = raw.decode("utf-16-be") if pid in (0, 3) else raw.decode("mac_roman")
        except Exception:
            continue
        # prefer Windows English
        if nid not in names or (pid == 3 and lid == 0x409):
            names[nid] = s.strip()
    return names


def inspect(path):
    data = path.read_bytes()
    sig = data[:4]
    if sig in (b"wOFF", b"wOF2"):
        return {"file": path.name, "format": "woff", "note": "web font; convert to OTF/TTF for editing apps"}
    if sig == b"ttcf":
        offset = struct.unpack(">I", data[12:16])[0]
    else:
        offset = 0
    t = read_tables(data, offset)
    n = name_table(data, t["name"][0]) if "name" in t else {}
    weight, width, fstype = None, None, 0
    if "OS/2" in t:
        o = t["OS/2"][0]
        weight, width, fstype = struct.unpack(">HHH", data[o + 4:o + 10])
    family = n.get(16) or n.get(1) or path.stem
    style = n.get(17) or n.get(2) or "Regular"
    lic_text = (n.get(13, "") + " " + n.get(0, "")).lower()
    blob = (path.name + " " + family + " " + style + " " + lic_text).lower()
    flags = []
    if fstype & 0x0002 and not fstype & 0x000C:
        flags.append("embedding restricted")
    for word in ("demo", "personal use", "personal-use", "non-commercial", "noncommercial", "trial"):
        if word in blob:
            flags.append(f"'{word}' licence")
    return {
        "file": path.name, "family": family, "style": style, "full_name": n.get(4, ""),
        "weight": weight, "width": WIDTHS.get(width, width), "designer": n.get(9, ""),
        "foundry": n.get(8, ""), "licence_url": n.get(14, ""),
        "licence_summary": n.get(13, "")[:240], "licence_flags": flags,
        "commercial_ok": "no" if flags else "check licence",
    }


def specimen(fonts, out_html):
    faces, rows = [], []
    for i, f in enumerate(fonts):
        if "family" not in f:
            continue
        uri = Path(f["path"]).resolve().as_uri()
        faces.append(f"@font-face{{font-family:'f{i}';src:url('{uri}');}}")
        flag = f' <b class="warn">{", ".join(f["licence_flags"])}</b>' if f["licence_flags"] else ""
        rows.append(f"""<section><div class="meta">{f['family']} · {f['style']} · {f.get('weight') or ''}{flag}
<span>{f['file']}</span></div><div class="big" style="font-family:'f{i}'">Brand Story 2026</div>
<div class="small" style="font-family:'f{i}'">ABCDEFGHIJKLM nopqrstuvwxyz 0123456789 &amp;!?</div></section>""")
    out_html.write_text(f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{''.join(faces)}
body{{margin:0;padding:24px;background:#f4f1ec;color:#141212;font-family:-apple-system,Helvetica,sans-serif}}
section{{border-bottom:1px solid #d8d2c8;padding:14px 0}}
.meta{{font-size:12px;color:#7a716a;display:flex;gap:10px}}.meta span{{margin-left:auto}}
.warn{{color:#b3261e}}.big{{font-size:56px;line-height:1.1;margin:6px 0}}.small{{font-size:20px}}
</style></head><body>{''.join(rows)}</body></html>""")
    return len(rows)


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    first = Path(sys.argv[1]).expanduser()
    kit = first if first.is_dir() and (first / "brand.json").exists() else None
    files = []
    for a in sys.argv[1:]:
        p = Path(a).expanduser()
        src = (p / "assets" / "fonts") if p.is_dir() and (p / "brand.json").exists() else p
        if src.is_dir():
            files += [f for f in sorted(src.rglob("*")) if f.suffix.lower() in FONT_EXT]
        elif src.suffix.lower() in FONT_EXT:
            files.append(src)
    if not files:
        die("no font files found")
    fonts = []
    for f in files:
        try:
            info = inspect(f)
        except Exception as e:
            info = {"file": f.name, "error": f"unreadable: {e}"}
        info["path"] = str(f)
        fonts.append(info)
    families = {}
    for f in fonts:
        if "family" in f:
            families.setdefault(f["family"], []).append(f["style"])
    outdir = (kit / "analysis") if kit else Path(".")
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "fonts.json").write_text(json.dumps({"families": families, "fonts": fonts}, indent=2))
    html = outdir / "fonts.html"
    n = specimen(fonts, html)
    png = None
    try:
        from render import render_file
        png = render_file(html, outdir / "fonts.png", 1200, 60 + 150 * n)
    except Exception:
        pass
    print(json.dumps({"families": families,
                      "licence_warnings": {f["file"]: f["licence_flags"] for f in fonts if f.get("licence_flags")},
                      "specimen_png": str(png) if png else None, "specimen_html": str(html)}, indent=2))


if __name__ == "__main__":
    main()
