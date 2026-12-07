#!/usr/bin/env python3
"""Render an HTML file to PNG with headless Chrome (exact pixel size).

usage: render.py <file.html> <out.png> <width> <height>

Used for font specimens, moodboards, thumbnails and covers. Local fonts and
images referenced with file:// or relative paths load fine."""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import find_chrome, die  # noqa: E402


def render_file(html, out, width, height):
    chrome = find_chrome()
    if not chrome:
        raise RuntimeError("No Chrome/Chromium/Edge found. Set CHROME_PATH or open the HTML and screenshot it.")
    html, out = Path(html).resolve(), Path(out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as prof:
        cmd = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
               "--no-default-browser-check", "--allow-file-access-from-files",
               f"--user-data-dir={prof}", "--force-device-scale-factor=1",
               "--virtual-time-budget=4000", "--default-background-color=00000000",
               f"--window-size={int(width)},{int(height)}", f"--screenshot={out}", html.as_uri()]
        res = subprocess.run(cmd, capture_output=True, timeout=90)
    if not out.exists():
        raise RuntimeError("Chrome did not write a screenshot: " + res.stderr.decode(errors="replace")[-600:])
    return out


if __name__ == "__main__":
    if len(sys.argv) != 5:
        print(__doc__)
        sys.exit(1)
    try:
        print(render_file(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])))
    except Exception as e:
        die(str(e))
