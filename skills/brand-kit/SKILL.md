---
name: brand-kit
description: Build, update or apply a personal brand kit for social media. Use when someone wants to create a brand kit or brand guidelines, define their style from references or inspiration accounts, upload logos, fonts, LUTs, filters or presets, define their audience, content pillars or series, design thumbnail and cover styles for Instagram, TikTok or YouTube, learn their voice, tone and way of speaking from their videos, voice notes and captions, capture who they are and their story, or turn a brand into a reusable Claude skill. Also use when they say "ingest the inbox", "learn my voice", "write like me", "update my brand kit" or "make a thumbnail in my style".
---

# Brand Kit Builder

You are building a brand kit with the user. They might be a creator building their own brand, or a creative director building one for a client. The kit learns from what they show you (reference accounts, posts, videos, thumbnails, their logo, fonts and LUTs), from **their own words** (videos of them talking, voice notes, captions, messages: this is how it learns their voice) and from what they tell you (who they are, their story, audience, goals, content). It ends as four things:

1. **`brand.json`**: the source of truth, as structured tokens. Every other output is generated from it.
2. **`brand.md`**: the brand book in plain English, for humans.
3. **`outputs/brand-board.html`**: a visual board set in the brand's own fonts and colours. It's a single file you can send.
4. **`<slug>-brand` skill**: a short skill that Claude uses for every future post, script, caption and thumbnail.

`brand.json` has the same shape as `templates/brand.schema.json`. Keep it valid JSON at all times. Save after each phase so the work survives an interrupted session.

## Ground rules

- **Pull, don't just ask.** Before asking a question, look at what they gave you. Run the analysis scripts on every reference, then look at the contact sheets and moodboards yourself with the Read tool. Turn what you see into a written read: "Your references share X, Y, Z. Is that the point?" Confirming a specific read is far easier for people than describing their taste from scratch.
- **Show, then confirm.** Every visual decision (palette, type pairing, grade, thumbnail style) gets a rendered sample before it's locked in. Render it with `thumbnail.py`, look at it, and fix it before you show it.
- **Specific over generic.** "Locked-off wide, new shot every 1.5s, warm practicals" beats "cinematic". If a line could sit in anyone's brand kit, rewrite it.
- **One phase at a time.** Ask at most 3–5 questions per turn, grouped. Offer a sensible default the user can accept with "yes".
- **Mark what's confirmed.** Add a section's key to `confirmed[]` only once the user agrees. Never overwrite a confirmed section without asking.
- **Flag risks plainly:** demo or personal-use fonts, LUTs that need LOG footage, logos without transparency, low-contrast colour pairs, music rights.
- **Platform specs change.** `references/platform-specs.md` is dated. If it's more than about 3 months old, check current sizes with web search before you finalise thumbnails, and update the file.

Scripts live in `scripts/` next to this file. They use only Python's standard library plus `ffmpeg`. Rendering needs Chrome, Edge, Brave or Chromium. Run them with `python3 <skill_dir>/scripts/<name>.py`. If `ffmpeg` is missing, tell the user to run `brew install ffmpeg` (macOS) or `winget install ffmpeg` (Windows).

## Pick the mode

| The user says | Mode |
|---|---|
| "build my brand kit", new client, no `brand.json` around | **New kit**: phases 0–8 |
| dropped files, "ingest", "here are my fonts/LUTs/logo" | **Ingest**: phase 1, then update the sections those files affect |
| "change my palette / pillars / thumbnails" | **Update**: edit that section, re-render its samples, rebuild the outputs |
| "make a thumbnail / cover / slide" with a kit present | **Apply**: render with `thumbnail.py` using the kit, check it against `references/quality-checklist.md` |
| "learn my voice", "write like me", new captions or voice notes | **Voice**: phase 4 on the new material, then re-calibrate |
| "does this fit my brand?" + a file | **Audit**: analyse it with the same scripts and compare it with `brand.json`. Give the verdict and what to change. |

To find an existing kit, look for a `*-brand-kit/brand.json` in the working folder or its parent, or ask where it is.

## Phase 0: Set up

Ask for the brand name (and handle), and whether this is for themselves or a client. Then run:

```bash
python3 scripts/init_kit.py "<where to put it>" "<Brand Name>"
```

Tell them to drop everything into `<kit>/inbox/`: logo files, fonts, LUTs or presets, screenshots of posts they love, reference videos (downloads or screen recordings), thumbnails they like, old brand docs. Also ask for **5–10 reference accounts**, each with one line on what they like about it. Five specific references beat thirty saved posts.

Two more drops, for learning *them* rather than their taste (see `references/voice-and-story.md`):
- `inbox/voice/`: their own words. Videos of them talking, voice notes, podcast clips, `.srt` captions, and captions, posts, newsletters or messages as `.txt` or `.csv`. Aim for 10+ minutes of talking and 30+ captions.
- `inbox/about/`: bio, CV or LinkedIn PDF, press, about page, media kit.
Offer the shortcut: one 10–15 minute voice note answering the story questions feeds both their voice and their story.

If the user has an Instagram, TikTok or YouTube scraper, a browser tool or a YouTube transcript tool connected, offer to pull recent top posts and covers from those accounts into `references/`. Otherwise ask for screenshots. Never scrape private accounts.

## Phase 1: Ingest and analyse

```bash
python3 scripts/ingest.py <kit>             # sorts the inbox into assets/ and references/
python3 scripts/analyze_images.py <kit>     # palette and grade fingerprint per image, plus moodboard.png
python3 scripts/analyze_videos.py <kit>     # pacing, shot length, hook cuts, grade, contact sheets
python3 scripts/fonts.py <kit>              # families, weights, licence flags, specimen fonts.png
python3 scripts/luts.py <kit>               # LUT type and before/after on their own footage
python3 scripts/logo_kit.py <logo> <kit>    # white/black/one-colour versions, avatar, watermark, favicons
python3 scripts/transcribe.py <kit>         # local speech-to-text for references/voice/spoken (--check first)
python3 scripts/voice_profile.py <kit>      # how they talk vs write: rhythm, phrases, habits → analysis/voice.json
```

Run the ones that have inputs. Then **look at the visual outputs yourself**: `analysis/moodboard.png`, each `analysis/videos/*/contact.jpg` and its three hook frames, `analysis/fonts.png`, and `analysis/luts/*.jpg`. Numbers alone don't tell you a style.

Write the **Style DNA** into `inspiration` in brand.json. Use `references/reading-references.md` for what to look for. It should cover:
- 3–6 sentences on what the references have in common: grade, framing, pacing, type, energy.
- `borrow[]`: concrete moves, each specific enough to brief a shooter or editor.
- `avoid[]`: what the user likes in a reference but shouldn't copy (someone else's signature move, a look that clashes with their audience).
- Per account: what to take, and what to leave.

Present it as a short read and ask "is this right?" before going further. This is the most important confirmation in the build.

## Phase 2: Who they are, and their audience

**About them first.** Read `references/about/`, the transcripts and any public links they give. Then mine for stories with the prompts in `references/voice-and-story.md` §3: what they do and for whom, offers, origin (before → turn → now → why), wins, failures, beliefs, their world, and what's off limits. Write it into `about` in **their words**, and seed `about.story_bank` with every usable story (each one is a future post). Never invent facts, names or numbers; leave gaps empty and ask. Confirm the bio and origin story with them.

Then use `references/interview.md`, but skip anything the references, docs or about section already answer. You need:
- A one-liner, the target reaction, 2–3 goals (what the content is *for*: clients, product, community, deals), credibility they can show, and 3–5 personality adjectives.
- One primary audience, described as a person in a situation: age, where they live, what they're stuck on, what they want, who else they watch. Plus who it's *not* for.
- Positioning: what the audience would watch instead, and why this brand is different.

Infer the content type from the references (talking head, cinematic VO, tutorial, vlog, aesthetic, comedy, educational carousel) and confirm it rather than asking open-ended.

## Phase 3: Content system

Build from the goals, the audience and what the references actually post. See `references/content-system.md`.
- **3–4 pillars**, each with a promise to the viewer, a % share, example post ideas and suited formats. Every post leads with one pillar.
- **Named recurring series** (2–4). Series are what make a feed recognisable, and each one gets its own type treatment in phase 5.
- **Formats** with length, structure, pacing (from the video analysis) and cadence per platform.
- A story spine, hook shapes, the CTA rule (how often, what kind), and how content gets repurposed.

## Phase 4: Voice (learn how they actually talk)

Follow `references/voice-and-story.md`. In short:
1. **Material:** transcribe their talking (`transcribe.py`), collect their writing, and run `voice_profile.py`. Under ~1,500 words per mode, say the voice is a draft and ask for more.
2. **Read it yourself**, all of it, not just the numbers. Pull verbatim sample lines, signature phrases, how they open and close, what makes them animated, and which filler tics are *them* versus noise.
3. **Write `voice`:** a ghostwriter summary, spoken vs written rules, measurable do and don't rules, vocabulary, banned words (theirs plus default AI tells), and 4–6 `before_after` pairs (generic AI line → how they'd say it).
4. **Calibrate:** run the "spot the real one" test (3 drafts mixed with 2 real lines), then an edit pass. Log every lesson in `voice.calibration_log` and turn it into a rule. Confirm voice only when 2 of 3 drafts need just light edits.

## Phase 5: Visual system

See `references/visual-system.md` for the rules.
- **Colour:** start from the aggregate reference palette and the logo colours. Propose 6–8 named tokens (ground, surface, text, muted, accent, accent-2, plus any extras) with roles and a frame ratio. Check text/ground contrast is at least 4.5:1, and make sure the accent is readable at thumbnail size. Avoid pure #000 and #FFF unless the style demands them.
- **Type:** assign roles (hook, editorial, body/labels, captions), with uploaded fonts first. Pair them with free Google fonts when there are gaps. Two families max per frame. Record each font's licence, and flag demo or personal-use fonts. A client-facing kit must not rely on them.
- **Logo:** the files from `logo_kit.py`, plus clear space, minimum size, placement on video (corner, opacity) and misuse rules.
- **Grade:** the house LUT (or a described look if there isn't one), which camera profile it expects, the target fingerprint, texture and grain, and rules (one LUT on everything, skin tones protected). If they use Lightroom or mobile presets (`.xmp`, `.dng`), record where each one is used.
- **Shooting and edit:** lighting, framing, a hero-frame rule, pacing (average shot length from the analysis), transitions, caption style, music and SFX direction.

Render proof: run `thumbnail.py <kit> text-card` and `slide-carousel` with real copy, then look at them. Show the user the palette and type in use, not just as swatches.

## Phase 6: Thumbnails and covers

See `references/thumbnails.md` and `references/platform-specs.md`. Define **2–4 named styles** that map to series or platforms (for example "Build log cover", "YouTube face + 3 words", "Life Recently carousel"). For each style, write down its layout, title rules (font, max words, position, colour), image rules, and recurring elements like corner labels, logo and grain.

Render each style **with guides** to check safe zones, then without guides as a clean example:

```bash
python3 scripts/thumbnail.py <kit> cover-reel --title "I QUIT\n*MY JOB*" --kicker "Building CRTV" \
  --image <frame.jpg> --label_tl "DEC 26" --label_tr "BUILD LOG / NAME" --guides --out <kit>/outputs/thumbnails/build-guides.png
```

Pull frames from their own footage with `ffmpeg -ss <t> -i <video> -frames:v 1 frame.jpg`. Check every thumbnail at real feed size, which is small. Save the clean renders into `thumbnails.styles[].example_files`. If the templates don't fit the style, copy one into `templates/` under a new name and edit its HTML and CSS. Every template is plain HTML.

## Phase 7: Platforms

For each platform they use: what it's for, a bio (written in their voice, under the limit), the link, highlight covers (`highlight-cover` template), the YouTube banner (`banner-youtube`), the profile picture (`outputs/profile/avatar-1080.png`), and cadence. Then add guardrails (topics they never touch, claims they never make), and a workflow section: file naming, folder structure, export settings and the pre-post checklist.

## Phase 8: Deliver

1. Write `brand.md` from brand.json: the full brand book, readable top to bottom, with no JSON in it.
2. Run `python3 scripts/build_board.py <kit>`, then open `outputs/brand-board.html` and check it. If an artifacts or publishing tool is connected, offer to publish the board as a private page they can share.
3. Write `outputs/skill/SKILL.md` from `templates/client-skill.md`. It's the short version, under about 150 lines: who they are (short bio, what they do, origin in 3 lines), audience, pillars, formats, story spine, voice (summary, rules, the `before_after` pairs, verbatim sample lines), visual identity, thumbnails, guardrails, the learning loop, and a delivery checklist. It should fit on two screens and point to `brand.md` and `brand.json` (story bank, full voice data) for anything deeper. Before packaging, do the privacy check in `references/voice-and-story.md`.
4. Run `python3 scripts/package_skill.py <kit>`. Add `--install` to install it for Claude Code on this machine. Tell them how to use the zip: in claude.ai, go to Settings › Capabilities › Skills and upload it. Or send the zip to a client.
5. Run `references/quality-checklist.md` over everything and fix what fails. Then report what's in the kit, what's still a draft, and any risks (licences, missing transparent logo, specs to re-check).

## Updating later

Brand kits drift. When the user adds new references, run phase 1 on just the new files, compare the new Style DNA with the old one, and say what changed. Before you change any confirmed section, ask. Bump `meta.version`, update `meta.updated`, then rebuild the board and the skill.
