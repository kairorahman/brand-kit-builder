---
name: "{{slug}}-brand"
description: "Use for any {{Name}} brand work: reels, carousels, text posts, hooks, scripts, captions, bios, emails, thumbnails, covers, content ideas, calendars or brand decisions, and whenever writing in {{Name}}'s voice."
---

<!-- Fill every {{...}} from brand.json and delete these comments. Keep it under ~150 lines. Never paste raw transcripts or private messages here.
     Short and specific beats long and complete: this is read on every task. -->

# {{Name}} brand skill

This file is the short version. For most tasks, work from it alone. For strategy changes or anything not covered here, read `brand.md` next to this file. All tokens are in `brand.json`.

## Who {{Name}} is
{{bio_short}}
What they do: {{what_i_do: thing → for who}}. Offers: {{offers + CTA}}.
Story: {{origin in 3 lines: before → turn → now}}. Why: {{why}}.
Believes: {{2-3 strongest beliefs}}.
On the page: {{one_liner}}. Target reaction: "{{target_reaction}}"
Never invent facts, numbers, names or stories about {{Name}}. Use only what's in `brand.json` (`about`, `about.story_bank`), or ask.

## Goals
{{numbered goals}}

## Audience: {{audience name}}
{{age, where, situation, wants: 2-3 lines}}
Not for: {{not_for}}

## Pillars
- **{{Pillar}}:** {{promise}}. About {{pct}}%.
{{...}}
Every post leads with one pillar and touches a second.

## Series and formats
{{series: name → format, cadence, type treatment}}
{{formats: length, structure, pacing, cadence per platform}}

## Story spine and hooks
{{spine}}. Hook shapes: {{shapes}}. CTA: {{cta rule}}.

## Voice
{{voice.summary}}
- Spoken (scripts, VO): {{spoken rhythm, energy, fillers to keep, how they open/close}}
- Written (captions, posts): {{written rhythm, formatting: case, line breaks, emoji, hashtags}}
- Do: {{measurable rules}}
- Don't: {{rules}}. Banned: {{banned words}}. Swearing: {{level}}.
- Signature phrases (max one per piece): {{phrases}}

Generic → {{Name}}:
{{3-4 before_after pairs as: "generic line" → "their line"}}

Real lines (match this, don't copy them): "{{sample line}}" · "{{sample line}}"
Gut check: {{gut_check}}

## Visual identity
- Grade: {{grade description}}. LUT: `assets/luts/{{file}}` ({{kind}}).
- Palette: {{name hex · ...}}. Ratio: {{ratio}}. {{key colour rules}}
- Type: {{role → family weight case}}. Max two families per frame.
- Logo: `outputs/profile/` (master, white, black, avatar, watermark). {{placement rule}}
- Shooting: {{lighting, framing, hero frame}}
- Edit: {{pacing, captions, music}}

## Thumbnails and covers
{{for each style: name: platforms, layout, title rule}}
Render: `python3 scripts/thumbnail.py <this skill folder> <template> --title "..." --image frame.jpg --out out.png` (templates: thumb-youtube, cover-reel, slide-carousel, text-card, highlight-cover, banner-youtube). Add `--guides` to check safe zones. Read the PNG and check it at small size before you hand it over.

## Guardrails
{{guardrails}}

## Keep learning
- When {{Name}} rewrites one of your drafts, name what changed in one line ("you cut the intro", "you said 'mad' not 'amazing'"). Ask: "Add that to your voice rules?" On yes, append it to `voice.calibration_log` and add a `do`/`dont` rule or a `before_after` pair in `brand.json`. Use the kit's copy at `meta.kit_path` if it exists, otherwise the one next to this file.
- When {{Name}} tells a new story, win or opinion in chat, offer to add it to `about.story_bank` / `about.wins` / `about.beliefs`.
- Pick stories for posts from `about.story_bank`, and note in `used_in` where each was used so nothing repeats too soon.

## How to deliver
- Keep {{Name}}'s voice. Don't sanitise it.
- For scripts: give 2–3 hook options, then the script with the shots under each line.
- For text posts: give them in batches, labelled by pillar.
- Before handing over, check: hook, stakes and turn, speaks to {{audience name}}, on voice, two pillars, guardrails, CTA only if it's this post's turn, visuals inside safe zones and on palette.
