#!/usr/bin/env python3
"""Transcribe the user's own talking: videos, voice notes, podcasts, calls. Runs locally (whisper.cpp).

usage: transcribe.py <kit_dir | media files...> [--model path] [--lang en|auto] [--max-min 20]
       transcribe.py --check          # is transcription set up? prints setup steps if not
       transcribe.py --get-model base # download a model (base.en ~150MB, small ~490MB, turbo ~1.6GB)

With a kit dir it transcribes everything in references/voice/spoken/ that has no transcript yet.
Writes <name>.txt and <name>.srt next to each file. Nothing is uploaded anywhere.

Setup (once): `brew install whisper-cpp` (macOS) and a model. The script looks for models in
$WHISPER_MODEL, ~/.cache/whisper-models, ~/.cache/whisper, ~/whisper-models, preferring the largest.
Only download a model after the user agrees: it is a large file from huggingface.co (ggerganov/whisper.cpp)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import VIDEO_EXT, AUDIO_EXT, need, run, probe, die  # noqa: E402

MODEL_DIRS = [Path.home() / ".cache" / "whisper-models", Path.home() / ".cache" / "whisper",
              Path.home() / "whisper-models"]
MODELS = {"base": "ggml-base.en.bin", "small": "ggml-small.bin", "turbo": "ggml-large-v3-turbo.bin"}
URL = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/"
SETUP = ("Transcription is not set up.\n"
         "  1. macOS: brew install whisper-cpp   (Windows/Linux: build whisper.cpp from github.com/ggml-org/whisper.cpp)\n"
         "  2. a model: python3 transcribe.py --get-model base   (or small / turbo for better accuracy)\n"
         "No setup? Export captions instead: CapCut / Premiere / YouTube Studio can all export .srt files.\n"
         "Drop those in references/voice/spoken/ and skip this step.")


def find_cli():
    for name in ("whisper-cli", "whisper-cpp", "main"):
        p = shutil.which(name)
        if p and (name != "main" or "whisper" in os.path.realpath(p)):
            return p
    return None


def find_model(explicit=None):
    if explicit:
        return Path(explicit).expanduser() if Path(explicit).expanduser().exists() else None
    if os.environ.get("WHISPER_MODEL") and Path(os.environ["WHISPER_MODEL"]).exists():
        return Path(os.environ["WHISPER_MODEL"])
    found = [f for d in MODEL_DIRS if d.exists() for f in d.glob("ggml-*.bin")]
    return max(found, key=lambda f: f.stat().st_size) if found else None


def get_model(size):
    if size not in MODELS:
        die(f"pick one of: {', '.join(MODELS)}")
    dest = MODEL_DIRS[0] / MODELS[size]
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        print(json.dumps({"model": str(dest), "status": "already there"})); return
    need("curl")
    subprocess.run(["curl", "-L", "--fail", "-o", str(dest), URL + MODELS[size]], check=True)
    print(json.dumps({"model": str(dest), "status": "downloaded"}))


def transcribe(src, cli, model, lang, max_min):
    info = probe(src)
    dur = float(info.get("format", {}).get("duration") or 0)
    if not any(s.get("codec_type") == "audio" for s in info.get("streams", [])):
        return {"file": src.name, "error": "no audio track"}
    with tempfile.TemporaryDirectory() as t:
        wav = Path(t) / "a.wav"
        run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-t", str(max_min * 60), "-vn",
             "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav)])
        base = src.with_suffix("")
        res = subprocess.run([cli, "-m", str(model), "-f", str(wav), "-l", lang, "-otxt", "-osrt",
                              "-of", str(base), "-np"], capture_output=True)
        if res.returncode != 0:
            return {"file": src.name, "error": res.stderr.decode(errors="replace")[-400:]}
    txt = base.with_suffix(".txt")
    words = len(txt.read_text(errors="replace").split()) if txt.exists() else 0
    return {"file": src.name, "minutes": round(min(dur, max_min * 60) / 60, 1), "words": words,
            "txt": str(txt), "srt": str(base.with_suffix(".srt"))}


def main():
    argv = sys.argv[1:]
    if not argv:
        print(__doc__); sys.exit(1)
    if argv[0] == "--get-model":
        get_model(argv[1] if len(argv) > 1 else "base"); return
    model_arg, lang, max_min = None, "auto", 20
    if "--model" in argv:
        i = argv.index("--model"); model_arg = argv[i + 1]; del argv[i:i + 2]
    if "--lang" in argv:
        i = argv.index("--lang"); lang = argv[i + 1]; del argv[i:i + 2]
    if "--max-min" in argv:
        i = argv.index("--max-min"); max_min = int(argv[i + 1]); del argv[i:i + 2]
    cli, model = find_cli(), find_model(model_arg)
    if argv[0] == "--check":
        print(json.dumps({"whisper_cli": cli, "model": str(model) if model else None, "ready": bool(cli and model),
                          "setup": None if cli and model else SETUP}, indent=2)); return
    if not (cli and model):
        die(SETUP)
    need("ffmpeg")
    files = []
    for a in argv:
        p = Path(a).expanduser()
        if p.is_dir():
            src = p / "references" / "voice" / "spoken" if (p / "brand.json").exists() else p
            files += [f for f in sorted(src.glob("*")) if f.suffix.lower() in VIDEO_EXT | AUDIO_EXT
                      and not f.with_suffix(".txt").exists()]
        elif p.suffix.lower() in VIDEO_EXT | AUDIO_EXT:
            files.append(p)
    if not files:
        print(json.dumps({"transcribed": [], "note": "nothing new to transcribe"})); return
    out = [transcribe(f, cli, model, lang, max_min) for f in files]
    print(json.dumps({"model": model.name, "transcribed": out}, indent=2))


if __name__ == "__main__":
    main()
