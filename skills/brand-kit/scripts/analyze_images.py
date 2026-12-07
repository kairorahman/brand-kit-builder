#!/usr/bin/env python3
"""Read the visual DNA of reference images (posts, thumbnails, moodboard shots, a logo).

usage: analyze_images.py <kit_dir | image files...> [--k 6] [--out analysis/images.json]

For each image it gives the dominant colours (k-means), and a grade fingerprint:
brightness, contrast, saturation, warmth, and the share of shadows/highlights.
It then pools every image into one aggregate palette and fingerprint, which is
the starting point for the brand palette and grade. Also writes
analysis/moodboard.html (and moodboard.png when Chrome is available) so Claude
can look at all references in one image."""
import colorsys
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import IMAGE_EXT, raw_rgb, hexcolor, die  # noqa: E402


def kmeans(pixels, k=6, iters=12, seed=7):
    random.seed(seed)
    if len(pixels) <= k:
        return [(p, 1) for p in pixels]
    # k-means++ init
    cents = [random.choice(pixels)]
    for _ in range(k - 1):
        d = [min(sum((a - b) ** 2 for a, b in zip(p, c)) for c in cents) for p in pixels]
        tot = sum(d) or 1
        r, acc = random.random() * tot, 0
        for p, dd in zip(pixels, d):
            acc += dd
            if acc >= r:
                cents.append(p)
                break
    for _ in range(iters):
        groups = [[] for _ in cents]
        for p in pixels:
            i = min(range(len(cents)), key=lambda j: sum((a - b) ** 2 for a, b in zip(p, cents[j])))
            groups[i].append(p)
        cents = [tuple(sum(c[i] for c in g) / len(g) for i in range(3)) if g else cents[n]
                 for n, g in enumerate(groups)]
    counts = [0] * len(cents)
    for p in pixels:
        i = min(range(len(cents)), key=lambda j: sum((a - b) ** 2 for a, b in zip(p, cents[j])))
        counts[i] += 1
    return sorted(zip(cents, counts), key=lambda x: -x[1])


def fingerprint(pixels):
    lum = [(0.2126 * r + 0.7152 * g + 0.0722 * b) / 255 for r, g, b in pixels]
    n = len(lum)
    mean = sum(lum) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in lum) / n)
    sats, hues = [], []
    for r, g, b in pixels:
        h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        sats.append(s if 0.08 < l < 0.92 else 0)
        if s > 0.25 and 0.12 < l < 0.88:
            hues.append(h * 360)
    warmth = sum(r - b for r, g, b in pixels) / n / 255
    hue_buckets = {}
    names = [(15, "red"), (45, "orange"), (70, "yellow"), (160, "green"), (200, "cyan"),
             (255, "blue"), (290, "purple"), (335, "magenta"), (361, "red")]
    for h in hues:
        for lim, nm in names:
            if h < lim:
                hue_buckets[nm] = hue_buckets.get(nm, 0) + 1
                break
    top_hues = sorted(hue_buckets.items(), key=lambda x: -x[1])[:3]
    return {
        "brightness": round(mean, 3),
        "contrast": round(sd, 3),
        "saturation": round(sum(sats) / n, 3),
        "warmth": round(warmth, 3),
        "shadows_pct": round(100 * sum(1 for x in lum if x < 0.2) / n, 1),
        "highlights_pct": round(100 * sum(1 for x in lum if x > 0.8) / n, 1),
        "accent_hues": [h for h, _ in top_hues],
    }


def describe(fp):
    """Plain-English read of a fingerprint, for the style notes."""
    out = []
    b = fp["brightness"]
    out.append("dark / low-key" if b < 0.3 else "bright / high-key" if b > 0.62 else "mid-key")
    c = fp["contrast"]
    out.append("punchy contrast" if c > 0.27 else "soft, flat contrast" if c < 0.16 else "moderate contrast")
    s = fp["saturation"]
    out.append("muted / desaturated" if s < 0.18 else "saturated / vivid" if s > 0.42 else "natural saturation")
    w = fp["warmth"]
    out.append("warm" if w > 0.06 else "cool" if w < -0.03 else "neutral white balance")
    if fp["accent_hues"]:
        out.append("colour pops in " + ", ".join(fp["accent_hues"]))
    return ", ".join(out)


def collect(args):
    files = []
    for a in args:
        p = Path(a).expanduser()
        if p.is_dir() and (p / "brand.json").exists():
            for sub in ("references/images", "references/thumbnails"):
                files += [f for f in sorted((p / sub).glob("*")) if f.suffix.lower() in IMAGE_EXT]
        elif p.is_dir():
            files += [f for f in sorted(p.glob("*")) if f.suffix.lower() in IMAGE_EXT]
        elif p.suffix.lower() in IMAGE_EXT:
            files.append(p)
    return files


def moodboard(files, out_html, title="Reference moodboard"):
    tiles = "\n".join(f'<figure><img src="file://{f.resolve()}"><figcaption>{f.name[:38]}</figcaption></figure>'
                      for f in files[:48])
    out_html.write_text(f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{title}</title>
<style>body{{margin:0;background:#111;color:#bbb;font:12px -apple-system,Helvetica,sans-serif}}
h1{{font-size:14px;padding:16px 20px 0;margin:0;color:#eee}}
.g{{display:grid;grid-template-columns:repeat(6,1fr);gap:8px;padding:16px}}
figure{{margin:0}}img{{width:100%;aspect-ratio:4/5;object-fit:cover;display:block;border-radius:4px}}
figcaption{{padding:4px 0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}</style></head>
<body><h1>{title} · {len(files)} images</h1><div class="g">{tiles}</div></body></html>""")


def main():
    argv = sys.argv[1:]
    k = 6
    out = None
    if "--k" in argv:
        i = argv.index("--k"); k = int(argv[i + 1]); del argv[i:i + 2]
    if "--out" in argv:
        i = argv.index("--out"); out = Path(argv[i + 1]); del argv[i:i + 2]
    if not argv:
        print(__doc__); sys.exit(1)
    files = collect(argv)
    if not files:
        die("no images found")
    kit = Path(argv[0]).expanduser() if Path(argv[0]).is_dir() and (Path(argv[0]) / "brand.json").exists() else None
    if out is None:
        out = (kit / "analysis" / "images.json") if kit else Path("images-analysis.json")

    results, pool = [], []
    for f in files:
        try:
            px = raw_rgb(f, 64, 64)
        except SystemExit:
            results.append({"file": f.name, "error": "could not decode"})
            continue
        pal = kmeans(px, k)
        fp = fingerprint(px)
        results.append({
            "file": f.name,
            "palette": [{"hex": hexcolor(c), "share": round(100 * n / len(px), 1)} for c, n in pal],
            "fingerprint": fp,
            "read": describe(fp),
        })
        pool += random.sample(px, min(600, len(px)))

    agg_pal = kmeans(pool, k + 2) if pool else []
    agg_fp = fingerprint(pool) if pool else {}
    report = {
        "count": len(files),
        "aggregate": {
            "palette": [{"hex": hexcolor(c), "share": round(100 * n / len(pool), 1)} for c, n in agg_pal],
            "fingerprint": agg_fp,
            "read": describe(agg_fp) if agg_fp else "",
        },
        "images": results,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2))

    mb = out.parent / "moodboard.html"
    moodboard(files, mb)
    png = None
    try:
        from render import render_file
        png = render_file(mb, mb.with_suffix(".png"), 1600, 200 + 300 * math.ceil(min(len(files), 48) / 6))
    except Exception:
        pass
    print(json.dumps({"out": str(out), "moodboard_html": str(mb), "moodboard_png": str(png) if png else None,
                      "aggregate": report["aggregate"]}, indent=2))


if __name__ == "__main__":
    main()
