#!/usr/bin/env python3
"""Build the brand board: one self-contained HTML page with the whole kit, set in the brand's own type.

usage: build_board.py <kit_dir> [--no-embed]

Writes <kit>/outputs/brand-board.html. Images and fonts are embedded (base64), so the single
file can be emailed to a client, dropped in Notion, or published as an artifact. --no-embed
links local files instead (smaller, only works on this machine).
Sections render only when brand.json has data for them, so it's fine to run mid-build."""
import base64
import html
import json
import mimetypes
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import hex_to_rgb, contrast  # noqa: E402

E = html.escape


def src(path, embed):
    p = Path(path)
    if not p.exists():
        return ""
    if not embed:
        return p.resolve().as_uri()
    mt = mimetypes.guess_type(p.name)[0] or ("font/otf" if p.suffix.lower() == ".otf" else
                                               "font/ttf" if p.suffix.lower() == ".ttf" else "application/octet-stream")
    return f"data:{mt};base64,{base64.b64encode(p.read_bytes()).decode()}"


def lst(items):
    items = [i for i in (items or []) if i]
    return "<ul>" + "".join(f"<li>{E(str(i))}</li>" for i in items) + "</ul>" if items else ""


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    kit = Path(sys.argv[1]).expanduser()
    embed = "--no-embed" not in sys.argv
    b = json.loads((kit / "brand.json").read_text())
    meta, ident, aud = b.get("meta", {}), b.get("identity", {}), b.get("audience", {})
    content, voice, vis = b.get("content", {}), b.get("voice", {}), b.get("visual", {})
    thumbs, insp = b.get("thumbnails", {}), b.get("inspiration", {})

    colors = [c for c in vis.get("colors", []) if c.get("hex")]
    cmap = {c["name"]: c["hex"] for c in colors}
    ground, text = cmap.get("ground", "#111111"), cmap.get("text", "#F4F1EC")
    accent, muted = cmap.get("accent", "#C8A27A"), cmap.get("muted", "#9a9a9a")
    surface = cmap.get("surface", "#1c1c1c")

    faces, fam = [], {}
    for t in vis.get("typography", []):
        if not t.get("family"):
            continue
        role = (t.get("role") or "").lower()
        if t.get("file") and (kit / t["file"]).exists():
            faces.append(f"@font-face{{font-family:'{t['family']}';src:url('{src(kit / t['file'], embed)}');}}")
        for key in ("hook", "headline", "serif", "editorial", "body", "label", "caption"):
            if key in role:
                fam.setdefault(key, t["family"])
    gf = [t["family"] for t in vis.get("typography", []) if (t.get("source") or "").lower().startswith("google")]
    links = "".join(f'<link href="https://fonts.googleapis.com/css2?family={f.replace(" ", "+")}:wght@100..900&display=swap" rel="stylesheet">' for f in gf)
    hook = fam.get("hook") or fam.get("headline") or "Helvetica"
    body = fam.get("body") or fam.get("label") or "Helvetica"
    label = fam.get("label") or body

    S = []

    def section(title, inner, kicker=""):
        kicker = f"{len(S) + 1:02d} · " + re.sub(r"^\d+ · ", "", kicker)  # auto-number shown sections
        if inner.strip():
            S.append(f'<section><div class="k">{E(kicker)}</div><h2>{E(title)}</h2>{inner}</section>')

    # Identity
    inner = ""
    if ident.get("one_liner"):
        inner += f'<p class="lead">{E(ident["one_liner"])}</p>'
    if ident.get("target_reaction"):
        inner += f'<p><b>Target reaction:</b> “{E(ident["target_reaction"])}”</p>'
    if ident.get("personality"):
        inner += '<div class="chips">' + "".join(f"<span>{E(p)}</span>" for p in ident["personality"]) + "</div>"
    if ident.get("goals"):
        inner += "<h3>Goals</h3>" + lst(ident["goals"])
    section("Who we are", inner, "01 · Identity")

    # About
    ab = b.get("about", {})
    inner = ""
    if ab.get("bio_long") or ab.get("bio_short"):
        inner += f'<p class="lead">{E(ab.get("bio_long") or ab.get("bio_short"))}</p>'
    wid = [w for w in ab.get("what_i_do", []) if w.get("thing")]
    if wid:
        inner += "<h3>What I do</h3>" + lst([w["thing"] + (f" — for {w['for_who']}" if w.get("for_who") else "") for w in wid])
    os_ = ab.get("origin_story") or {}
    if any(os_.values()):
        inner += '<div class="grid2">' + "".join(
            f'<div class="card"><h3>{k.title()}</h3><p>{E(os_[k])}</p></div>' for k in ("before", "turn", "now", "why") if os_.get(k)) + "</div>"
    tl = [t for t in ab.get("timeline", []) if t.get("what")]
    if tl:
        inner += "<h3>Timeline</h3><table>" + "".join(
            f"<tr><td>{E(t.get('when', ''))}</td><td><b>{E(t['what'])}</b> {E(t.get('detail', ''))}</td></tr>" for t in tl) + "</table>"
    if ab.get("wins") or ab.get("beliefs"):
        inner += f'<div class="grid2"><div><h3>Proof</h3>{lst(ab.get("wins"))}</div><div><h3>Beliefs</h3>{lst(ab.get("beliefs"))}</div></div>'
    sb = [x for x in ab.get("story_bank", []) if x.get("title")]
    if sb:
        inner += f"<h3>Story bank · {len(sb)} stories</h3>" + '<div class="grid3">' + "".join(
            f'<div class="card"><h3>{E(x["title"])}</h3><p>{E(x.get("story", ""))}</p>'
            f'<p class="muted">{E(x.get("pillar", ""))}{" · " + E(x["lesson"]) if x.get("lesson") else ""}</p></div>' for x in sb[:9]) + "</div>"
    section("About me", inner, "Story")

    # Audience
    p = aud.get("primary") or {}
    inner = ""
    if p.get("name") or p.get("situation"):
        inner += f'<div class="card"><h3>{E(p.get("name", "Primary audience"))}</h3>'
        for k in ("age", "where", "situation", "wants", "fears"):
            if p.get(k):
                inner += f"<p><b>{k.title()}:</b> {E(str(p[k]))}</p>"
        if p.get("watches"):
            inner += f"<p><b>Watches:</b> {E(', '.join(p['watches']))}</p>"
        inner += "</div>"
    if aud.get("not_for"):
        inner += "<h3>Not for</h3>" + lst(aud["not_for"])
    section("Audience", inner, "02 · Audience")

    # Inspiration
    inner = ""
    if insp.get("style_dna"):
        inner += f'<p class="lead">{E(insp["style_dna"])}</p>'
    accs = [a for a in insp.get("accounts", []) if a.get("handle")]
    if accs:
        inner += '<table><tr><th>Reference</th><th>Borrow</th><th>Leave</th></tr>' + "".join(
            f"<tr><td>{E(a['handle'])}</td><td>{E(a.get('take', ''))}</td><td>{E(a.get('avoid', ''))}</td></tr>" for a in accs) + "</table>"
    mb = kit / "analysis" / "moodboard.png"
    if mb.exists():
        inner += f'<img class="wide" src="{src(mb, embed)}">'
    for cs in sorted((kit / "analysis" / "videos").glob("*/contact.jpg"))[:4]:
        inner += f'<figure><img class="wide" src="{src(cs, embed)}"><figcaption>{E(cs.parent.name)}</figcaption></figure>'
    if insp.get("borrow"):
        inner += "<h3>Moves we borrow</h3>" + lst(insp["borrow"])
    section("Inspiration", inner, "03 · Style DNA")

    # Pillars
    pillars = [x for x in content.get("pillars", []) if x.get("name")]
    inner = ""
    if pillars:
        inner += '<div class="grid3">' + "".join(
            f'<div class="card"><div class="pct">{x.get("share_pct", "")}{"%" if x.get("share_pct") else ""}</div>'
            f'<h3>{E(x["name"])}</h3><p>{E(x.get("promise", ""))}</p>{lst(x.get("examples"))}</div>' for x in pillars) + "</div>"
    series = [x for x in content.get("series", []) if x.get("name")]
    if series:
        inner += "<h3>Named series</h3><table><tr><th>Series</th><th>Pillar</th><th>Format</th><th>Type</th></tr>" + "".join(
            f"<tr><td>{E(s['name'])}</td><td>{E(s.get('pillar', ''))}</td><td>{E(s.get('format', ''))}</td><td>{E(s.get('type_treatment', ''))}</td></tr>" for s in series) + "</table>"
    fmts = [x for x in content.get("formats", []) if x.get("name")]
    if fmts:
        inner += "<h3>Formats</h3><table><tr><th>Format</th><th>Length</th><th>Structure</th><th>Cadence</th></tr>" + "".join(
            f"<tr><td>{E(f['name'])}</td><td>{E(f.get('length', ''))}</td><td>{E(f.get('structure', ''))}</td><td>{E(f.get('cadence', ''))}</td></tr>" for f in fmts) + "</table>"
    section("Content pillars", inner, "04 · Content")

    # Voice
    inner = ""
    if voice.get("summary"):
        inner += f'<p class="lead">{E(voice["summary"])}</p>'
    if voice.get("tone"):
        inner += '<div class="chips">' + "".join(f"<span>{E(t)}</span>" for t in voice["tone"]) + "</div>"
    if voice.get("do") or voice.get("dont"):
        inner += f'<div class="grid2"><div><h3>Do</h3>{lst(voice.get("do"))}</div><div><h3>Don’t</h3>{lst(voice.get("dont"))}</div></div>'
    sp, wr = voice.get("spoken") or {}, voice.get("written") or {}
    if any(sp.values()) or any(wr.values()):
        def mode(d):
            return lst([d.get("rhythm"), d.get("energy"), d.get("formatting"), d.get("how_they_open"), d.get("how_they_close")]) + \
                (f'<p class="muted">Signature: {E(" · ".join(d["signature_phrases"]))}</p>' if d.get("signature_phrases") else "")
        inner += f'<div class="grid2"><div><h3>When I talk</h3>{mode(sp)}</div><div><h3>When I write</h3>{mode(wr)}</div></div>'
    ba = [x for x in voice.get("before_after", []) if x.get("them")]
    if ba:
        inner += "<h3>Generic vs me</h3><table><tr><th>How AI would say it</th><th>How I'd say it</th></tr>" + "".join(
            f'<tr><td class="muted"><s>{E(x.get("generic", ""))}</s></td><td><b>{E(x["them"])}</b></td></tr>' for x in ba) + "</table>"
    if voice.get("sample_lines"):
        inner += "<h3>In my own words</h3>" + "".join(f'<blockquote>{E(s)}</blockquote>' for s in voice["sample_lines"][:4])
    if voice.get("banned_words"):
        inner += f'<p class="muted"><b>Never say:</b> {E(", ".join(voice["banned_words"]))}</p>'
    section("Voice", inner, "05 · Voice")

    # Colour
    inner = ""
    if colors:
        inner += '<div class="sw">' + "".join(
            f'<div><div class="chip" style="background:{c["hex"]}"></div><b>{E(c["name"])}</b><code>{c["hex"]}</code>'
            f'<small>{E(c.get("role", ""))}</small><small>{contrast(hex_to_rgb(c["hex"]), hex_to_rgb(ground)):.1f}:1 on ground</small></div>'
            for c in colors) + "</div>"
    if vis.get("color_ratio"):
        inner += f"<p><b>Ratio:</b> {E(vis['color_ratio'])}</p>"
    inner += lst(vis.get("color_rules"))
    section("Colour", inner, "06 · Visual")

    # Type
    types = [t for t in vis.get("typography", []) if t.get("family")]
    inner = "".join(
        f'<div class="type"><div class="meta">{E(t.get("role", ""))} · {E(t["family"])} {E(str(t.get("weights", "")))} · {E(t.get("licence", "") or t.get("source", ""))}</div>'
        f'<div style="font-family:\'{t["family"]}\';font-size:clamp(30px,5vw,64px);line-height:1.05;overflow-wrap:anywhere;'
        f'text-transform:{"uppercase" if "caps" in (t.get("case") or "").lower() or "upper" in (t.get("case") or "").lower() else "none"}">'
        f'{E(meta.get("name") or "Brand")} tells stories</div></div>' for t in types)
    inner += lst(vis.get("type_rules"))
    section("Typography", inner, "07 · Visual")

    # Logo
    prof = kit / "outputs" / "profile"
    logos = [f for f in ("logo-master.png", "logo-white.png", "logo-black.png", "avatar-preview.png") if (prof / f).exists()]
    inner = ""
    if logos:
        inner += '<div class="logos">' + "".join(
            f'<div style="background:{"#f2f2f2" if "black" in f else surface}"><img src="{src(prof / f, embed)}"><small>{f}</small></div>' for f in logos) + "</div>"
    lg = vis.get("logo", {})
    for k in ("clear_space", "min_size", "placement"):
        if lg.get(k):
            inner += f"<p><b>{k.replace('_', ' ').title()}:</b> {E(lg[k])}</p>"
    inner += lst(lg.get("dont"))
    section("Logo", inner, "08 · Visual")

    # Grade
    gr = vis.get("grade", {})
    inner = ""
    if gr.get("description"):
        inner += f'<p class="lead">{E(gr["description"])}</p>'
    if gr.get("lut"):
        inner += f"<p><b>House LUT:</b> {E(gr['lut'])} <span class='muted'>({E(gr.get('lut_kind', ''))})</span></p>"
    if gr.get("camera_profile"):
        inner += f"<p><b>Shoot:</b> {E(gr['camera_profile'])}</p>"
    comp = kit / "analysis" / "luts" / "compare.jpg"
    lutprev = sorted((kit / "analysis" / "luts").glob("*.jpg")) if (kit / "analysis" / "luts").exists() else []
    chosen = [x for x in lutprev if gr.get("lut") and Path(gr["lut"]).stem in x.name]
    if chosen:
        inner += f'<figure><img class="wide" src="{src(chosen[0], embed)}"><figcaption>before | after</figcaption></figure>'
    elif comp.exists():
        inner += f'<img class="wide" src="{src(comp, embed)}">'
    inner += lst(gr.get("rules"))
    ph = vis.get("photography", {})
    if ph.get("framing") or ph.get("lighting"):
        inner += "<h3>Shooting</h3>" + lst([ph.get("lighting"), *(ph.get("framing") or []), ph.get("hero_frame")])
    mo = vis.get("motion", {})
    if mo.get("pacing"):
        inner += "<h3>Edit</h3>" + lst([mo.get("pacing"), mo.get("captions"), mo.get("text_animation"), *(mo.get("transitions") or [])])
    section("Grade, shooting & edit", inner, "09 · Look")

    # Thumbnails
    inner = lst(thumbs.get("principles"))
    for st in thumbs.get("styles", []):
        if not st.get("name"):
            continue
        ex = "".join(f'<img src="{src(kit / e, embed)}">' for e in st.get("example_files", []) if (kit / e).exists())
        inner += (f'<div class="card"><h3>{E(st["name"])}</h3><p class="muted">{E(", ".join(st.get("platforms", [])))} · {E(st.get("size", ""))}</p>'
                  f'<p>{E(st.get("layout", ""))}</p><div class="thumbs">{ex}</div></div>')
    section("Thumbnails & covers", inner, "10 · Packaging")

    # Platforms
    plats = b.get("platforms", {})
    inner = ""
    for k, v in plats.items():
        vals = {kk: vv for kk, vv in (v or {}).items() if vv}
        if vals:
            inner += f'<div class="card"><h3>{E(k.replace("_", " / ").title())}</h3>' + "".join(
                f"<p><b>{E(kk.title())}:</b> {E(', '.join(vv) if isinstance(vv, list) else str(vv))}</p>" for kk, vv in vals.items()) + "</div>"
    section("Platforms", f'<div class="grid2">{inner}</div>' if inner else "", "11 · Channels")
    section("Guardrails", lst(b.get("guardrails")), "12 · Rules")

    doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(meta.get('name', 'Brand'))} · Brand Kit</title>{links}<style>{''.join(faces)}
:root{{--g:{ground};--s:{surface};--t:{text};--a:{accent};--m:{muted}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--g);color:var(--t);font:16px/1.55 '{body}',-apple-system,Helvetica,sans-serif}}
header{{padding:140px 7vw 90px;border-bottom:1px solid #ffffff18}}
header .k,section .k{{font-family:'{label}',sans-serif;color:var(--a);letter-spacing:.14em;text-transform:uppercase;font-size:13px}}
header h1{{font-family:'{hook}',sans-serif;font-size:clamp(56px,10vw,150px);line-height:.9;margin:.15em 0;text-transform:uppercase}}
header p{{color:var(--m);max-width:60ch}}
section{{padding:90px 7vw;border-bottom:1px solid #ffffff14;max-width:1400px}}
h2{{font-family:'{hook}',sans-serif;font-size:clamp(34px,5vw,64px);margin:.1em 0 .6em;text-transform:uppercase;line-height:1}}
h3{{font-family:'{label}',sans-serif;letter-spacing:.06em;text-transform:uppercase;font-size:14px;color:var(--a);margin:1.6em 0 .5em}}
.lead{{font-size:22px;max-width:65ch}}.muted{{color:var(--m)}}
.chips span{{display:inline-block;border:1px solid var(--a);color:var(--a);padding:4px 12px;border-radius:99px;margin:0 6px 6px 0;font-size:14px}}
.card{{background:var(--s);padding:22px;border-radius:10px;margin:10px 0}}.card h3{{margin-top:0}}
.grid3{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}}
.grid2{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:20px}}
.pct{{font-family:'{hook}',sans-serif;font-size:48px;color:var(--a);line-height:1}}
table{{border-collapse:collapse;width:100%;margin:10px 0}}td,th{{text-align:left;padding:10px 12px;border-bottom:1px solid #ffffff14;vertical-align:top}}
th{{font-family:'{label}',sans-serif;color:var(--m);font-weight:600;text-transform:uppercase;font-size:12px;letter-spacing:.08em}}
blockquote{{border-left:3px solid var(--a);margin:12px 0;padding:6px 18px;font-size:20px}}
.sw{{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:16px}}
.sw .chip{{height:110px;border-radius:8px;border:1px solid #ffffff22;margin-bottom:8px}}
.sw b,.sw code,.sw small{{display:block}}.sw code{{color:var(--m)}}.sw small{{color:var(--m);font-size:12px}}
.type{{padding:18px 0;border-bottom:1px solid #ffffff14}}.type .meta{{color:var(--m);font-size:13px;margin-bottom:6px}}
.logos{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:14px}}
.logos div{{border-radius:8px;padding:24px;text-align:center}}.logos img{{max-width:100%;max-height:140px}}.logos small{{display:block;color:#888;margin-top:8px}}
img.wide{{width:100%;border-radius:8px;margin:12px 0}}figure{{margin:0}}figcaption{{color:var(--m);font-size:13px}}
.thumbs{{display:flex;gap:10px;flex-wrap:wrap}}.thumbs img{{height:220px;border-radius:6px}}
footer{{padding:60px 7vw;color:var(--m);font-size:13px}}</style></head><body>
<header><div class="k">Brand kit · v{E(str(meta.get('version', '')))} · {E(meta.get('updated', ''))}</div>
<h1>{E(meta.get('name', 'Brand'))}</h1><p>{E(ident.get('one_liner', ''))}</p></header>
{''.join(S)}<footer>Built with Brand Kit Builder · {E(meta.get('handle', ''))}</footer></body></html>"""
    out = kit / "outputs" / "brand-board.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc)
    print(json.dumps({"board": str(out), "sections": len(S), "embedded": embed,
                      "size_kb": round(out.stat().st_size / 1024)}))


if __name__ == "__main__":
    main()
