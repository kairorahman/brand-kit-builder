# Brand Kit Builder

A Claude plugin that builds a high-quality social-media brand kit from what you show it and what you tell it, then turns that kit into a personal brand skill Claude uses for every post, script, caption and thumbnail.

## What it does

| You give it | It gives you |
|---|---|
| Reference accounts, saved posts, screenshots | **Style DNA**: what your references have in common, with moves to borrow and what to avoid |
| Reference videos | Pacing (average shot length, cuts per minute, hook cuts), grade fingerprint, and a contact sheet of every shot |
| Your logo | White, black and brand-colour versions, a circle-safe avatar, a video watermark and favicons |
| Your fonts | Family and weight detection, **licence warnings** (demo or personal-use fonts), a specimen sheet |
| Your LUTs and presets | LOG vs creative LUT detection, plus a before/after on your own footage |
| Videos of you talking, voice notes, captions, messages | **Your voice**: transcribed locally, measured (rhythm, phrases, habits, spoken vs written), turned into rules, "generic vs me" examples, then tested until you can't tell its drafts from yours |
| Your bio, CV, about page, and a story interview | **About you**: what you do, origin story, wins, beliefs, and a story bank that feeds future posts |
| Answers about your audience and your content | Identity, audience, positioning, **content pillars**, named series, formats, voice |
| — | Colour tokens with contrast checks, type roles, grade, shooting and edit rules |
| — | **Thumbnail and cover styles** for Instagram, TikTok and YouTube, rendered with safe-zone guides |
| — | Bios, highlight covers, YouTube banner, guardrails, workflow |
| — | `brand.md` (brand book), `brand-board.html` (a visual board you can send) and a `<name>-brand` skill |

## Install

**Claude Code** (CLI or desktop app):
```bash
claude plugin marketplace add kairorahman/brand-kit-builder
claude plugin install brand-kit-builder@kairo-brand-tools
```

**claude.ai** (web or desktop): zip `skills/brand-kit/`, then upload it in Settings › Capabilities › Skills. Script-based steps need a code-execution environment that has ffmpeg.

**Optional, for learning your voice from video and voice notes:** `brew install whisper-cpp` plus a speech model (the plugin offers to download one). Transcription runs on your computer; nothing is uploaded. No setup? Export `.srt` captions from CapCut, Premiere or YouTube Studio instead.

**Requirements:** Python 3 and `ffmpeg` (`brew install ffmpeg` on macOS, `winget install ffmpeg` on Windows). Rendering thumbnails and specimens needs Google Chrome, Edge, Brave or Chromium. No pip installs.

## Use

Ask Claude:
- "Build my brand kit". It creates the kit folder and walks you through each phase.
- "Ingest the inbox" after you drop files into `<name>-brand-kit/inbox/` (your own talking and writing go in `inbox/voice/`, bio and CV in `inbox/about/`).
- "Learn my voice" or "write like me" with new captions or voice notes.
- "Make a YouTube thumbnail for my video about X" once a kit exists.
- "Does this cover fit my brand?" with a file attached.
- "Update my pillars" or "add these new references".

## Kit folder

```
<name>-brand-kit/
  inbox/          drop anything here
  assets/         logo, fonts, luts, presets, audio, docs (sorted for you)
  references/     images, videos, thumbnails, accounts.md, voice/ (spoken + written), about/
  analysis/       moodboard, contact sheets, palettes, font specimens, LUT previews
  outputs/        thumbnails/, profile/ (logo set + avatar), brand-board.html, skill/
  brand.json      the source of truth
  brand.md        the brand book
```

## For clients

Run the builder with them, or for them. Deliver `brand-board.html` (one self-contained file) and `<name>-brand-skill.zip`. They install the zip as a skill, and their Claude then writes and designs in their brand.
