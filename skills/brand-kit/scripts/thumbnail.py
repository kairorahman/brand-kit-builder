#!/usr/bin/env python3
"""Render an on-brand thumbnail, cover, slide or banner from the kit's tokens.

usage: thumbnail.py <kit_dir> <template> --out file.png [--size WxH] [--guides]
                    [--title "..."] [--kicker "..."] [--sub "..."] [--image path]
                    [--label_tl "..."] [--label_tr "..."] [--footer "..."]
                    [--title_size 140] [--align left] [--bg_color ground] [--logo]
                    [--set key=value ...]   # any other {{placeholder}} or CSS var (--set grain=.15)

templates (in templates/): thumb-youtube (1280x720), cover-reel (1080x1920),
  slide-carousel (1080x1350; use --size 1080x1440 for a 3:4 post), text-card (1080x1350),
  highlight-cover (1080x1920), banner-youtube (2560x1440)
--guides draws the platform safe zones in red: use it for review, never for export.
Colours and fonts come from brand.json (visual.colors and visual.typography). Use
'\\n' in --title for a forced line break, and *word* to colour a word with the accent."""
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from render import render_file  # noqa: E402
from _common import die  # noqa: E402

TPL = Path(__file__).parent.parent / "templates"
SIZES = {"thumb-youtube": (1280, 720), "cover-reel": (1080, 1920), "slide-carousel": (1080, 1350),
         "text-card": (1080, 1350), "highlight-cover": (1080, 1920), "banner-youtube": (2560, 1440)}
ROLE_VARS = [("hook", "--font-hook"), ("headline", "--font-hook"), ("serif", "--font-editorial"),
             ("editorial", "--font-editorial"), ("body", "--font-body"), ("label", "--font-label"),
             ("caption", "--font-caption")]
FALLBACK = {"--font-hook": "Montserrat", "--font-editorial": "Georgia", "--font-body": "Helvetica",
            "--font-label": "Helvetica", "--font-caption": "Helvetica"}


def tokens(kit, brand):
    css_vars, faces, links = {}, [], []
    for c in brand.get("visual", {}).get("colors", []):
        if c.get("hex"):
            css_vars["--" + c["name"].lower().replace(" ", "-")] = c["hex"]
    defaults = {"--ground": "#111111", "--surface": "#1d1d1d", "--text": "#F4F1EC", "--muted": "#9a9a9a",
                "--accent": "#C8A27A"}
    for k, v in defaults.items():
        css_vars.setdefault(k, v)
    fams = {}
    for i, t in enumerate(brand.get("visual", {}).get("typography", [])):
        fam = t.get("family")
        if not fam:
            continue
        role = (t.get("role") or "").lower()
        if t.get("file"):
            fp = (kit / t["file"]) if not Path(t["file"]).is_absolute() else Path(t["file"])
            if fp.exists():
                faces.append(f"@font-face{{font-family:'{fam}';src:url('{fp.resolve().as_uri()}');"
                             f"font-weight:{t.get('weight_css', '100 900')};}}")
        elif (t.get("source") or "").lower().startswith("google"):
            links.append(f'<link href="https://fonts.googleapis.com/css2?family={fam.replace(" ", "+")}'
                         f':wght@100..900&display=block" rel="stylesheet">')
        for key, var in ROLE_VARS:
            if key in role and var not in fams:
                fams[var] = f"'{fam}'"
                if var == "--font-hook":
                    w = re.findall(r"\d{3}", str(t.get("weights", "")))
                    if w:
                        css_vars["--hook-weight"] = max(w)
                    if "sentence" in (t.get("case") or "").lower() or "lower" in (t.get("case") or "").lower():
                        css_vars["--hook-case"] = "none"
    for var, fb in FALLBACK.items():
        css_vars[var] = (fams.get(var) or fams.get("--font-body") or f"'{fb}'") + ", Helvetica, sans-serif"
    tex = str(brand.get("visual", {}).get("grade", {}).get("texture", "")).lower()
    if "grain" in tex:
        css_vars.setdefault("--grain", ".12")
    return css_vars, faces, links


def fill(tpl, values, guides, logo_tag):
    def g(m):
        body = m.group(1)
        if body.startswith("guides:"):
            if not guides:
                return ""
            out = []
            for x, y, w, h, label in json.loads(body[7:]):
                out.append(f'<div class="guide" style="left:{x};top:{y};width:{w};height:{h}"><span>{label}</span></div>')
            return "".join(out)
        if body == "logo_tag":
            return logo_tag
        key, _, default = body.partition("|")
        v = values.get(key)
        return v if v not in (None, "") else default
    return re.sub(r"\{\{(.*?)\}\}", g, tpl, flags=re.S)


def fmt_title(s):
    s = html.escape(s).replace("\\n", "<br>")
    return re.sub(r"\*(.+?)\*", r'<span style="color:var(--accent)">\1</span>', s)


def main():
    argv = sys.argv[1:]
    if len(argv) < 2:
        print(__doc__); sys.exit(1)
    kit, name = Path(argv[0]).expanduser(), argv[1].replace(".html", "")
    opts, sets, flags = {}, {}, set()
    i = 2
    while i < len(argv):
        a = argv[i]
        if a in ("--guides", "--logo"):
            flags.add(a[2:]); i += 1; continue
        if a == "--set":
            k, _, v = argv[i + 1].partition("="); sets[k] = v; i += 2; continue
        if a.startswith("--"):
            opts[a[2:]] = argv[i + 1]; i += 2; continue
        i += 1
    if "out" not in opts:
        die("--out is required")
    tpl_path = TPL / f"{name}.html"
    if not tpl_path.exists():
        die(f"unknown template {name}; have: {', '.join(sorted(SIZES))}")
    brand = json.loads((kit / "brand.json").read_text()) if (kit / "brand.json").exists() else {}
    w, h = SIZES.get(name, (1080, 1350))
    if "size" in opts:
        w, h = map(int, opts["size"].lower().split("x"))
    css_vars, faces, links = tokens(kit, brand)
    css_vars.update({"--w": f"{w}px", "--h": f"{h}px"})
    for k, v in sets.items():
        if k.startswith("--") or k in ("grain", "shade", "bg-pos", "bg-filter", "hook-weight", "hook-case", "hook-tracking"):
            css_vars[k if k.startswith("--") else "--" + k] = v
        else:
            opts[k] = v
    values = {k: html.escape(v) for k, v in opts.items() if k not in ("out", "size", "image")}
    if "title" in opts:
        values["title"] = fmt_title(opts["title"])
    if "image" in opts:
        values["image"] = Path(opts["image"]).expanduser().resolve().as_uri()
    logo_tag = ""
    if "logo" in flags:
        lp = kit / "outputs" / "profile" / "logo-fg.png"
        if not lp.exists():
            lp = kit / "outputs" / "profile" / "logo-white.png"
        if lp.exists():
            logo_tag = f'<img class="logo" src="{lp.resolve().as_uri()}">'
    body = fill(tpl_path.read_text(), values, "guides" in flags, logo_tag)
    root = ":root{" + ";".join(f"{k}:{v}" for k, v in css_vars.items()) + "}"
    # Titles never wrap on their own (line breaks come from \n); shrink each until it fits its box.
    fit = ("<script>document.fonts.ready.then(()=>{document.querySelectorAll('.title').forEach(t=>{"
           "let s=parseFloat(getComputedStyle(t).fontSize);"
           "while(t.scrollWidth>t.clientWidth+1&&s>12){s-=2;t.style.fontSize=s+'px';}});"
           "document.body.dataset.fit='1';});</script>")
    doc = (f'<!DOCTYPE html><html><head><meta charset="utf-8">{"".join(links)}<style>{"".join(faces)}{root}'
           f'{(TPL / "_base.css").read_text()}</style></head><body>{body}{fit}</body></html>')
    out = Path(opts["out"]).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    html_out = out.with_suffix(".html")
    html_out.write_text(doc)
    try:
        render_file(html_out, out, w, h)
    except Exception as e:
        die(f"{e}\nThe HTML is at {html_out}")
    print(json.dumps({"png": str(out), "html": str(html_out), "size": f"{w}x{h}", "guides": "guides" in flags}))


if __name__ == "__main__":
    main()
