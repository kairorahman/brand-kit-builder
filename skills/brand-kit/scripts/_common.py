"""Shared helpers. Standard library only; needs ffmpeg/ffprobe on PATH.
Chrome (or any Chromium browser) is optional and only used for rendering HTML to PNG."""
import json
import os
import shutil
import subprocess
import sys

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".tif", ".tiff", ".bmp", ".gif"}
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi"}
FONT_EXT = {".otf", ".ttf", ".woff", ".woff2", ".ttc"}
LUT_EXT = {".cube", ".3dl"}
PRESET_EXT = {".xmp", ".lrtemplate", ".dng", ".look", ".drx", ".cdl", ".ffx", ".prfpset"}
VECTOR_EXT = {".svg", ".pdf", ".ai", ".eps"}
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aif", ".aiff", ".flac"}
DOC_EXT = {".md", ".txt", ".pdf", ".docx", ".rtf"}


def die(msg, code=1):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


def need(tool):
    path = shutil.which(tool)
    if not path:
        die(f"{tool} not found. Install it (macOS: `brew install ffmpeg`) and retry.")
    return path


def run(cmd, capture=True, check=True, input_bytes=None):
    res = subprocess.run(cmd, capture_output=capture, input=input_bytes)
    if check and res.returncode != 0:
        err = res.stderr.decode(errors="replace")[-1500:] if res.stderr else ""
        die(f"command failed: {' '.join(map(str, cmd[:6]))} ...\n{err}")
    return res


def probe(path):
    need("ffprobe")
    res = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)])
    return json.loads(res.stdout or b"{}")


def video_stream(info):
    for s in info.get("streams", []):
        if s.get("codec_type") == "video":
            return s
    return None


def raw_rgb(path, w=64, h=64, seek=None):
    """Return list of (r,g,b) tuples from an image or a video frame, downscaled."""
    need("ffmpeg")
    cmd = ["ffmpeg", "-v", "error"]
    if seek is not None:
        cmd += ["-ss", str(seek)]
    cmd += ["-i", str(path), "-frames:v", "1", "-vf", f"scale={w}:{h}:flags=area",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    data = run(cmd).stdout
    return [(data[i], data[i + 1], data[i + 2]) for i in range(0, len(data) - 2, 3)]


def find_chrome():
    candidates = [
        os.environ.get("CHROME_PATH", ""),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "C:/Program Files/Google/Chrome/Application/chrome.exe",
        "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        p = shutil.which(name)
        if p:
            return p
    return None


def hexcolor(rgb):
    return "#{:02X}{:02X}{:02X}".format(*[max(0, min(255, int(round(c)))) for c in rgb])


def luminance(rgb):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
