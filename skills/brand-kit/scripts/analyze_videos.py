#!/usr/bin/env python3
"""Break reference videos down into what can be copied: pacing, framing, grade, structure.

usage: analyze_videos.py <kit_dir | video files...> [--threshold 0.3] [--max-frames 24]

For each video it writes into analysis/videos/<name>/:
  contact.jpg  - one frame per shot, tiled, so Claude can see the edit at a glance
  shots/NN.jpg - the individual shot frames (first 3 are the hook)
  report.json  - duration, aspect, fps, shot count, average shot length, cuts per
                 minute, hook pacing (cuts in first 3s), the grade fingerprint and
                 whether it has an audio track
Then analysis/videos.json pools them into one pacing and grade profile."""
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import VIDEO_EXT, need, run, probe, video_stream, raw_rgb, die  # noqa: E402
from analyze_images import fingerprint, describe, kmeans  # noqa: E402
from _common import hexcolor  # noqa: E402


def scene_times(path, threshold):
    res = run(["ffmpeg", "-hide_banner", "-i", str(path), "-vf",
               f"scale=320:-2,select='gt(scene,{threshold})',showinfo", "-an", "-f", "null", "-"], check=False)
    return [float(m) for m in re.findall(r"pts_time:([0-9.]+)", res.stderr.decode(errors="replace"))]


def analyze(path, outroot, threshold, max_frames):
    info = probe(path)
    vs = video_stream(info)
    if not vs:
        return {"file": path.name, "error": "no video stream"}
    dur = float(info.get("format", {}).get("duration") or vs.get("duration") or 0)
    w, h = int(vs.get("width", 0)), int(vs.get("height", 0))
    rot = 0
    for sd in vs.get("side_data_list", []) or []:
        rot = int(sd.get("rotation", 0) or 0)
    if abs(rot) == 90:
        w, h = h, w
    num, den = (vs.get("avg_frame_rate") or "0/1").split("/")
    fps = round(float(num) / float(den), 2) if float(den) else 0
    has_audio = any(s.get("codec_type") == "audio" for s in info.get("streams", []))

    cuts = [t for t in scene_times(path, threshold) if 0.15 < t < dur - 0.1]
    starts = [0.0] + cuts
    lengths = [b - a for a, b in zip(starts, starts[1:] + [dur])]
    avg = sum(lengths) / len(lengths) if lengths else dur

    safe = re.sub(r"[^A-Za-z0-9_-]+", "_", path.stem)[:40]
    od = outroot / safe
    (od / "shots").mkdir(parents=True, exist_ok=True)
    for old in (od / "shots").glob("*.jpg"):
        old.unlink()
    picks = starts if len(starts) <= max_frames else [starts[round(i * (len(starts) - 1) / (max_frames - 1))]
                                                       for i in range(max_frames)]
    pool = []
    for i, t in enumerate(picks):
        seek = min(t + min(0.35, (lengths[starts.index(t)] if t in starts else 1) / 2), max(dur - 0.05, 0))
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{seek:.2f}", "-i", str(path), "-frames:v", "1",
             "-vf", "scale=360:-2", "-q:v", "3", str(od / "shots" / f"{i:02d}.jpg")], check=False)
        try:
            pool += raw_rgb(path, 48, 48, seek=seek)
        except SystemExit:
            pass
    cols = 6 if len(picks) > 8 else max(1, min(len(picks), 4))
    rows = math.ceil(len(picks) / cols)
    run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", str(od / "shots" / "%02d.jpg"),
         "-vf", f"scale=240:-2,pad=ceil(iw/2)*2:ceil(ih/2)*2,tile={cols}x{rows}:padding=6:color=0x111111",
         "-frames:v", "1", "-q:v", "3", str(od / "contact.jpg")], check=False)

    fp = fingerprint(pool) if pool else {}
    pal = kmeans(pool, 6) if pool else []
    ar = w / h if h else 0
    aspect = "9:16 vertical" if 0.5 < ar < 0.6 else "4:5" if 0.78 < ar < 0.82 else "1:1" if 0.95 < ar < 1.05 \
        else "16:9 horizontal" if 1.7 < ar < 1.8 else f"{w}x{h}"
    report = {
        "file": path.name,
        "duration_s": round(dur, 1),
        "resolution": f"{w}x{h}", "aspect": aspect, "fps": fps,
        "has_audio": has_audio,
        "shots": len(starts),
        "avg_shot_s": round(avg, 2),
        "median_shot_s": round(sorted(lengths)[len(lengths) // 2], 2) if lengths else None,
        "cuts_per_min": round(60 * len(cuts) / dur, 1) if dur else 0,
        "hook_cuts_first_3s": sum(1 for c in cuts if c < 3),
        "pacing": ("very fast (sub-1s cuts)" if avg < 1 else "fast montage" if avg < 2 else
                   "steady" if avg < 4 else "slow / long takes"),
        "grade": fp, "grade_read": describe(fp) if fp else "",
        "palette": [hexcolor(c) for c, _ in pal],
        "contact_sheet": str(od / "contact.jpg"),
        "hook_frames": [str(od / "shots" / f"{i:02d}.jpg") for i in range(min(3, len(picks)))],
        "note": "scene detection misses soft dissolves and flags flashes; sanity-check against the contact sheet",
    }
    (od / "report.json").write_text(json.dumps(report, indent=2))
    return report


def main():
    argv = sys.argv[1:]
    th, mf = 0.3, 24
    if "--threshold" in argv:
        i = argv.index("--threshold"); th = float(argv[i + 1]); del argv[i:i + 2]
    if "--max-frames" in argv:
        i = argv.index("--max-frames"); mf = int(argv[i + 1]); del argv[i:i + 2]
    if not argv:
        print(__doc__); sys.exit(1)
    need("ffmpeg")
    first = Path(argv[0]).expanduser()
    kit = first if first.is_dir() and (first / "brand.json").exists() else None
    files = []
    for a in argv:
        p = Path(a).expanduser()
        if p.is_dir():
            src = p / "references" / "videos" if (p / "brand.json").exists() else p
            files += [f for f in sorted(src.glob("*")) if f.suffix.lower() in VIDEO_EXT]
        elif p.suffix.lower() in VIDEO_EXT:
            files.append(p)
    if not files:
        die("no videos found")
    outroot = (kit / "analysis" / "videos") if kit else Path("video-analysis")
    reports = [analyze(f, outroot, th, mf) for f in files]
    ok = [r for r in reports if "error" not in r]
    summary = {}
    if ok:
        summary = {
            "videos": len(ok),
            "avg_duration_s": round(sum(r["duration_s"] for r in ok) / len(ok), 1),
            "avg_shot_s": round(sum(r["avg_shot_s"] for r in ok) / len(ok), 2),
            "avg_cuts_per_min": round(sum(r["cuts_per_min"] for r in ok) / len(ok), 1),
            "aspects": sorted({r["aspect"] for r in ok}),
            "grade_reads": [r["grade_read"] for r in ok],
        }
    out = outroot.parent / "videos.json"
    out.write_text(json.dumps({"summary": summary, "videos": reports}, indent=2))
    print(json.dumps({"out": str(out), "summary": summary,
                      "contact_sheets": [r.get("contact_sheet") for r in ok]}, indent=2))


if __name__ == "__main__":
    main()
