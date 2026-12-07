#!/usr/bin/env python3
"""Check LUTs and show what each one does to the brand's own footage.

usage: luts.py <kit_dir | .cube files...> [--frame image_or_video]

For each .cube: title, grid size, input range, and whether it looks like a
log-to-Rec709 conversion LUT (expects LOG footage) or a creative look.
Renders analysis/luts/<name>.jpg: the test frame before | after, plus a grid of
every LUT on the same frame (luts/compare.jpg) so the user can pick the house look
(compare.jpg panels run left-to-right, top-to-bottom in the same order as luts.json).

The test frame defaults to the first reference video/image in the kit. If the
LUT is a log conversion LUT, the 'before' should be LOG footage, or the
preview will look over-cooked; say so rather than judging the LUT on it."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import IMAGE_EXT, VIDEO_EXT, LUT_EXT, need, run, die, raw_rgb  # noqa: E402
from analyze_images import fingerprint, describe  # noqa: E402

LOG_HINTS = ("log", "slog", "s-log", "clog", "c-log", "vlog", "v-log", "flog", "f-log", "n-log",
             "logc", "arri", "rec709", "709", "conversion", "cst")


def parse_cube(p):
    info = {"file": p.name, "title": "", "size": None, "domain_min": "0 0 0", "domain_max": "1 1 1", "rows": 0}
    with p.open(errors="replace") as fh:
        for line in fh:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            u = s.upper()
            if u.startswith("TITLE"):
                info["title"] = s.split(None, 1)[1].strip('"') if " " in s else ""
            elif u.startswith("LUT_3D_SIZE"):
                info["size"] = int(s.split()[1])
            elif u.startswith("LUT_1D_SIZE"):
                info["size_1d"] = int(s.split()[1])
            elif u.startswith("DOMAIN_MIN"):
                info["domain_min"] = " ".join(s.split()[1:])
            elif u.startswith("DOMAIN_MAX"):
                info["domain_max"] = " ".join(s.split()[1:])
            elif re.match(r"^-?[0-9.]", s):
                info["rows"] += 1
    exp = (info["size"] or 0) ** 3
    info["valid"] = bool(info["size"]) and info["rows"] == exp
    blob = (p.stem + " " + info["title"]).lower()
    info["kind"] = "log-to-display conversion (needs LOG footage)" if any(h in blob for h in LOG_HINTS) \
        else "creative look (apply on Rec709 / graded footage)"
    return info


def pick_frame(kit):
    for sub in ("references/videos", "references/images"):
        for f in sorted((kit / sub).glob("*")):
            if f.suffix.lower() in VIDEO_EXT | IMAGE_EXT:
                return f
    return None


def main():
    argv = sys.argv[1:]
    frame = None
    if "--frame" in argv:
        i = argv.index("--frame"); frame = Path(argv[i + 1]).expanduser(); del argv[i:i + 2]
    if not argv:
        print(__doc__); sys.exit(1)
    need("ffmpeg")
    first = Path(argv[0]).expanduser()
    kit = first if first.is_dir() and (first / "brand.json").exists() else None
    luts = []
    for a in argv:
        p = Path(a).expanduser()
        src = (p / "assets" / "luts") if p.is_dir() and (p / "brand.json").exists() else p
        if src.is_dir():
            luts += [f for f in sorted(src.glob("*")) if f.suffix.lower() in LUT_EXT]
        elif src.suffix.lower() in LUT_EXT:
            luts.append(src)
    if not luts:
        die("no .cube/.3dl files found")
    if frame is None and kit:
        frame = pick_frame(kit)
    outdir = ((kit / "analysis") if kit else Path(".")) / "luts"
    outdir.mkdir(parents=True, exist_ok=True)

    base = None
    if frame:
        base = outdir / "_before.png"
        seek = ["-ss", "1.5"] if frame.suffix.lower() in VIDEO_EXT else []
        run(["ffmpeg", "-v", "error", "-y", *seek, "-i", str(frame), "-frames:v", "1",
             "-vf", "scale=540:-2", str(base)])

    results = []
    for lut in luts:
        info = parse_cube(lut) if lut.suffix.lower() == ".cube" else {"file": lut.name, "kind": "3dl", "valid": None}
        if base:
            after = outdir / f"{lut.stem}_after.png"
            esc = str(lut.resolve()).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
            r = run(["ffmpeg", "-v", "error", "-y", "-i", str(base), "-vf", f"lut3d=file='{esc}'",
                     str(after)], check=False)
            if after.exists():
                side = outdir / f"{lut.stem}.jpg"
                run(["ffmpeg", "-v", "error", "-y", "-i", str(base), "-i", str(after), "-filter_complex",
                     "[0][1]hstack=inputs=2", "-q:v", "3", str(side)], check=False)
                info["preview"] = str(side)
                fp = fingerprint(raw_rgb(after, 48, 48))
                info["look"] = describe(fp)
                info["fingerprint"] = fp
            else:
                info["preview_error"] = r.stderr.decode(errors="replace")[-300:]
        results.append(info)

    afters = [outdir / f"{Path(r['file']).stem}_after.png" for r in results if r.get("preview")]
    if len(afters) > 1:
        inputs = sum([["-i", str(a)] for a in afters], [])
        cols = min(3, len(afters))
        parts = []
        for i in range(len(afters)):
            c, r = i % cols, i // cols
            x = "+".join(["w0"] * c) or "0"
            y = "+".join(["h0"] * r) or "0"
            parts.append(f"{x}_{y}")
        run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex",
             f"xstack=inputs={len(afters)}:layout={'|'.join(parts)}:fill=black", "-q:v", "3",
             str(outdir / "compare.jpg")], check=False)
    report = {"test_frame": str(frame) if frame else None, "luts": results,
              "compare": str(outdir / "compare.jpg") if (outdir / "compare.jpg").exists() else None}
    (outdir / "luts.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
