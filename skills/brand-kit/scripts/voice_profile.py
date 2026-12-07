#!/usr/bin/env python3
"""Measure how someone actually talks and writes, from their own words.

usage: voice_profile.py <kit_dir | text files...> [--out analysis/voice.json]

Reads references/voice/spoken/ (transcripts: .txt .srt .vtt) and references/voice/written/
(captions, posts, newsletters, DMs, emails: .txt .md .csv). Spoken and written are profiled
separately, because almost everyone talks differently from how they type.
In written files, separate posts with a line containing only --- (or 2+ blank lines).

Measures: sentence length and rhythm, questions, I/you/we balance, contractions, fillers,
hedges, intensifiers, swearing, emoji, hashtags, caps and lowercase habits, punctuation habits,
reading ease, how posts open and close, and signature phrases (repeated 2-4 word phrases).
Also pulls sample lines for Claude to read.

Numbers point at patterns: Claude must still read the raw text and write the voice guide."""
import csv
import io
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

TEXT_EXT = {".txt", ".md", ".srt", ".vtt", ".csv"}
STOP = set("""a an the and or but if so of to in on at for from by with as is are was were be been being am
it its it's this that these those there here then than i me my mine you your yours we us our they them their he
him his she her do does did doing done have has had having not no yes just like can could would should will
what which who whom when where why how all any some more most very really also too up down out about into over
again once only own same such few each both other off now get got go going im i'm you're dont don't thats that's
gonna wanna yeah oh ok okay""".split())
FILLERS = ["like", "you know", "literally", "honestly", "basically", "kind of", "sort of", "i mean", "actually",
           "right?", "so yeah", "obviously", "to be honest", "at the end of the day", "you know what i mean"]
HEDGES = ["maybe", "probably", "i think", "i feel like", "i guess", "perhaps", "might", "sort of", "kind of"]
INTENS = ["really", "very", "super", "so", "insanely", "crazy", "literally", "absolutely", "massively", "genuinely"]
SWEARS = ["fuck", "shit", "damn", "bloody", "hell", "bullshit", "ass", "crap", "wtf"]
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF]")


def clean_subs(text):
    text = re.sub(r"^WEBVTT.*$", "", text, flags=re.M)
    text = re.sub(r"^\d+\s*$", "", text, flags=re.M)
    text = re.sub(r"^[\d:.,]+\s*-->\s*[\d:.,]+.*$", "", text, flags=re.M)
    text = re.sub(r"<[^>]+>", "", text)
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    return " ".join(lines)


def load(path):
    raw = path.read_text(errors="replace")
    if path.suffix.lower() in (".srt", ".vtt"):
        return [clean_subs(raw)]
    if path.suffix.lower() == ".csv":
        rows = list(csv.reader(io.StringIO(raw)))
        if not rows:
            return []
        hdr = [h.lower() for h in rows[0]]
        col = next((i for i, h in enumerate(hdr) if h in ("caption", "text", "content", "body", "post", "message")), None)
        return [r[col] for r in rows[1:] if col is not None and len(r) > col and r[col].strip()] if col is not None \
            else [" ".join(r) for r in rows]
    if path.suffix.lower() == ".txt" and re.search(r"-->\s*\d", raw):
        return [clean_subs(raw)]
    parts = re.split(r"\n\s*---+\s*\n|\n\s*\n\s*\n", raw)
    return [p.strip() for p in parts if p.strip()]


def sentences(text):
    s = re.split(r"(?<=[.!?…])\s+|\n+", text)
    return [x.strip() for x in s if len(x.strip().split()) >= 1]


def words(text):
    return re.findall(r"[a-zA-Z']+", text.lower())


def syllables(w):
    w = w.lower().strip("'")
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def per100(n, total):
    return round(100 * n / total, 2) if total else 0


def count_phrase(text_l, phrase):
    end = "" if phrase.endswith("?") else r"\b"
    return len(re.findall(r"\b" + re.escape(phrase) + end, text_l))


def ngrams(ws, n):
    return [" ".join(ws[i:i + n]) for i in range(len(ws) - n + 1)]


def profile(posts, mode):
    text = "\n".join(posts)
    tl = text.lower()
    sents = [s for p in posts for s in sentences(p)]
    ws = words(text)
    W = len(ws) or 1
    lens = [len(words(s)) for s in sents if words(s)]
    lens_sorted = sorted(lens)
    # signature phrases: repeated 2-4 grams that are not all stopwords
    sig = Counter()
    for n in (4, 3, 2):
        for g in ngrams(ws, n):
            parts = g.split()
            if sum(1 for x in parts if x not in STOP) >= 1 and not all(x in STOP for x in parts):
                sig[g] += 1
    sig_list = [(g, c) for g, c in sig.most_common(200) if c >= 2]
    # drop sub-phrases of a longer phrase with the same count
    keep = []
    for g, c in sig_list:
        if not any(g in k and c <= kc for k, kc in keep):
            keep.append((g, c))
    content_words = Counter(w for w in ws if w not in STOP and len(w) > 2)
    openers = Counter(" ".join(words(p)[:3]) for p in posts if len(words(p)) >= 3)
    closers = [sentences(p)[-1] for p in posts if sentences(p)]
    syl = sum(syllables(w) for w in ws)
    flesch = 206.835 - 1.015 * (W / max(1, len(sents))) - 84.6 * (syl / W)
    short = [s for s in sents if 3 <= len(words(s)) <= 9]
    punchy = sorted(short, key=lambda s: (-(" i " in f" {s.lower()} " or " you " in f" {s.lower()} "), len(s)))[:12]
    step = max(1, len(sents) // 10)
    out = {
        "mode": mode,
        "pieces": len(posts), "words": len(ws), "sentences": len(sents),
        "rhythm": {
            "avg_sentence_words": round(sum(lens) / len(lens), 1) if lens else 0,
            "median_sentence_words": lens_sorted[len(lens_sorted) // 2] if lens_sorted else 0,
            "short_sentences_pct": per100(sum(1 for l in lens if l <= 6), len(lens)),
            "long_sentences_pct": per100(sum(1 for l in lens if l >= 25), len(lens)),
            "variation_sd": round(math.sqrt(sum((l - sum(lens) / len(lens)) ** 2 for l in lens) / len(lens)), 1) if lens else 0,
        },
        "reading_ease": round(flesch, 1),
        "reading_ease_note": "90+ very easy (spoken-like) · 60-70 plain English · <50 dense",
        "questions_pct": per100(sum(1 for s in sents if s.endswith("?")), len(sents)),
        "exclamations_pct": per100(sum(1 for s in sents if s.endswith("!")), len(sents)),
        "pronouns_per_100w": {
            "i": per100(sum(1 for w in ws if w in ("i", "me", "my", "i'm", "im", "i've", "i'd", "i'll", "myself")), W),
            "you": per100(sum(1 for w in ws if w in ("you", "your", "you're", "yours", "you've", "yourself")), W),
            "we": per100(sum(1 for w in ws if w in ("we", "us", "our", "we're", "we've")), W),
        },
        "contractions_per_100w": per100(sum(1 for w in ws if "'" in w), W),
        "fillers": {f: count_phrase(tl, f) for f in FILLERS if count_phrase(tl, f)},
        "hedges": {h: count_phrase(tl, h) for h in HEDGES if count_phrase(tl, h)},
        "intensifiers": {h: count_phrase(tl, h) for h in INTENS if count_phrase(tl, h)},
        "swearing": {s: count_phrase(tl, s) for s in SWEARS if count_phrase(tl, s)},
        "signature_phrases": [{"phrase": g, "count": c} for g, c in keep[:25]],
        "top_words": [w for w, _ in content_words.most_common(30)],
        "sample_lines": punchy,
        "spread_sample": [sents[i] for i in range(0, len(sents), step)][:10],
    }
    if mode == "written":
        out["habits"] = {
            "emoji_per_piece": round(len(EMOJI.findall(text)) / max(1, len(posts)), 2),
            "top_emoji": [e for e, _ in Counter(EMOJI.findall(text)).most_common(8)],
            "hashtags_per_piece": round(len(re.findall(r"#\w+", text)) / max(1, len(posts)), 2),
            "mentions_per_piece": round(len(re.findall(r"@\w+", text)) / max(1, len(posts)), 2),
            "line_breaks_per_piece": round(text.count("\n") / max(1, len(posts)), 1),
            "lowercase_starts_pct": per100(sum(1 for s in sents if s[:1].islower()), len(sents)),
            "all_caps_words_per_100w": per100(len(re.findall(r"\b[A-Z]{3,}\b", text)), W),
            "em_dashes": text.count("—") + text.count(" - "),
            "ellipses": text.count("...") + text.count("…"),
            "avg_piece_words": round(len(ws) / max(1, len(posts))),
        }
        out["openers"] = [o for o, _ in openers.most_common(12)]
        out["closers"] = closers[:12]
    return out


def main():
    argv = sys.argv[1:]
    out = None
    if "--out" in argv:
        i = argv.index("--out"); out = Path(argv[i + 1]); del argv[i:i + 2]
    if not argv:
        print(__doc__); sys.exit(1)
    first = Path(argv[0]).expanduser()
    kit = first if first.is_dir() and (first / "brand.json").exists() else None
    buckets = {"spoken": [], "written": []}
    if kit:
        for mode in buckets:
            for f in sorted((kit / "references" / "voice" / mode).glob("*")):
                if f.suffix.lower() in TEXT_EXT:
                    buckets[mode].append(f)
    else:
        for a in argv:
            p = Path(a).expanduser()
            fs = [f for f in sorted(p.glob("*")) if f.suffix.lower() in TEXT_EXT] if p.is_dir() else [p]
            for f in fs:
                buckets["spoken" if f.suffix.lower() in (".srt", ".vtt") or "spoken" in str(f).lower() else "written"].append(f)
    # transcribe.py writes name.txt + name.srt of the same speech: count it once
    for mode, fs in buckets.items():
        txt_stems = {f.with_suffix("") for f in fs if f.suffix.lower() in (".txt", ".md")}
        buckets[mode] = [f for f in fs if not (f.suffix.lower() in (".srt", ".vtt") and f.with_suffix("") in txt_stems)]
    report = {"files": {m: [f.name for f in fs] for m, fs in buckets.items()}}
    for mode, fs in buckets.items():
        posts = [p for f in fs for p in load(f)]
        if posts:
            report[mode] = profile(posts, mode)
    if "spoken" not in report and "written" not in report:
        print(json.dumps({"error": "no text found. Put transcripts in references/voice/spoken/ and "
                                   "captions/posts in references/voice/written/ (or run transcribe.py)"}))
        sys.exit(1)
    total = sum(report.get(m, {}).get("words", 0) for m in buckets)
    report["enough_material"] = total >= 1500
    report["material_note"] = (f"{total} words. Aim for 1,500+ (about 10 min of talking or 30 captions) "
                               "before locking the voice; under 500 is guesswork.")
    if out is None:
        out = (kit / "analysis" / "voice.json") if kit else Path("voice-profile.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False))
    brief = {m: {k: report[m][k] for k in ("words", "rhythm", "reading_ease", "questions_pct", "pronouns_per_100w",
                                           "fillers", "signature_phrases")} for m in buckets if m in report}
    for m in brief:
        brief[m]["signature_phrases"] = brief[m]["signature_phrases"][:10]
    print(json.dumps({"out": str(out), "material_note": report["material_note"], "summary": brief},
                     indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
