#!/usr/bin/env python3
"""Turn one logo file into the set of logo files a social brand needs.

usage: logo_kit.py <logo file> <kit_dir> [--bg "#0A0909"] [--fg "#F6F2EC"]

Writes into <kit>/outputs/profile/:
  logo-master.png           cleaned copy (2048px longest side)
  logo-white.png / logo-black.png   one-colour versions (keep alpha) for watermarks and overlays
  logo-fg.png               logo recoloured to the brand text colour (--fg)
  avatar-1080.png           square profile picture, logo centred on --bg with safe padding
                            (profile pics are shown as circles: content stays in the middle ~70%)
  avatar-preview.png        circle-masked preview of the avatar
  watermark-256.png         small white mark for video corners
  favicon-512.png / favicon-192.png
Also reports whether the source has transparency. A logo without alpha (a JPG,
or a PNG on a white box) can't make clean white/black versions; say so and ask
for a transparent PNG or SVG. SVG/PDF are rasterised with macOS Quick Look."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import need, run, probe, video_stream, die, hex_to_rgb  # noqa: E402


def rasterise(src, tmp):
    if src.suffix.lower() not in {".svg", ".pdf"}:
        return src
    if shutil.which("qlmanage"):
        subprocess.run(["qlmanage", "-t", "-s", "2048", "-o", str(tmp), str(src)], capture_output=True)
        out = tmp / (src.name + ".png")
        if out.exists():
            return out
    for tool in ("rsvg-convert", "inkscape"):
        if shutil.which(tool):
            out = tmp / "logo.png"
            cmd = [tool, "-w", "2048", "-o", str(out), str(src)] if tool == "rsvg-convert" else \
                [tool, str(src), "--export-type=png", f"--export-filename={out}", "-w", "2048"]
            subprocess.run(cmd, capture_output=True)
            if out.exists():
                return out
    die("could not rasterise the vector logo; export a 2048px transparent PNG and retry")


def main():
    argv = sys.argv[1:]
    bg, fg = "#0A0909", "#F6F2EC"
    if "--bg" in argv:
        i = argv.index("--bg"); bg = argv[i + 1]; del argv[i:i + 2]
    if "--fg" in argv:
        i = argv.index("--fg"); fg = argv[i + 1]; del argv[i:i + 2]
    if len(argv) < 2:
        print(__doc__); sys.exit(1)
    need("ffmpeg")
    src, kit = Path(argv[0]).expanduser(), Path(argv[1]).expanduser()
    out = kit / "outputs" / "profile"
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        img = rasterise(src, tmp)
        vs = video_stream(probe(img)) or {}
        pix = vs.get("pix_fmt", "")
        has_alpha = any(a in pix for a in ("rgba", "ya", "argb", "bgra", "pal8", "yuva"))
        def ff(vf, dest, extra_in=None):
            run(["ffmpeg", "-v", "error", "-y", *(extra_in or []), "-i", str(img), "-filter_complex", vf,
                 "-frames:v", "1", str(out / dest)])
        ff("scale='if(gt(iw,ih),2048,-1)':'if(gt(iw,ih),-1,2048)',format=rgba", "logo-master.png")
        written = ["logo-master.png"]
        if has_alpha:
            fr, fgc, fb = hex_to_rgb(fg)
            ff("format=rgba,lutrgb=r=255:g=255:b=255", "logo-white.png")
            ff("format=rgba,lutrgb=r=0:g=0:b=0", "logo-black.png")
            ff(f"format=rgba,lutrgb=r={fr}:g={fgc}:b={fb}", "logo-fg.png")
            ff("format=rgba,lutrgb=r=255:g=255:b=255,scale=256:-1", "watermark-256.png")
            written += ["logo-white.png", "logo-black.png", "logo-fg.png", "watermark-256.png"]
        c = bg.lstrip("#")
        # avatar: logo fits inside 62% of the square so it survives the circle crop
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x{c}:s=1080x1080",
             "-i", str(img), "-filter_complex",
             "[1]format=rgba,scale=670:670:force_original_aspect_ratio=decrease[l];"
             "[0][l]overlay=(W-w)/2:(H-h)/2:format=auto", "-frames:v", "1", str(out / "avatar-1080.png")])
        run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "avatar-1080.png"), "-vf",
             "format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='if(lte(hypot(X-540,Y-540),540),255,0)'",
             "-frames:v", "1", str(out / "avatar-preview.png")])
        for s in (512, 192):
            run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "avatar-1080.png"), "-vf", f"scale={s}:{s}",
                 "-frames:v", "1", str(out / f"favicon-{s}.png")])
        written += ["avatar-1080.png", "avatar-preview.png", "favicon-512.png", "favicon-192.png"]
    dest_logo = kit / "assets" / "logo" / src.name
    if not dest_logo.exists() and src.resolve().parent != dest_logo.parent.resolve():
        shutil.copy2(src, dest_logo)
    print(json.dumps({"source": str(src), "transparent": has_alpha, "pix_fmt": pix,
                      "written": [str(out / w) for w in written],
                      "warning": None if has_alpha else
                      "No transparency: only master/avatar made. Ask for a transparent PNG or SVG."}, indent=2))


if __name__ == "__main__":
    main()
