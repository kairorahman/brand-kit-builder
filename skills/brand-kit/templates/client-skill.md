---
name: "{{slug}}-brand"
description: "Use for any {{Name}} brand work: reels, carousels, text posts, hooks, scripts, captions, thumbnails, covers, content ideas, calendars or brand decisions."
---

<!-- Fill every {{...}} from brand.json and delete these comments. Keep it under ~150 lines.
     Short and specific beats long and complete: this is read on every task. -->

# {{Name}} brand skill

This file is the short version. For most tasks, work from it alone. For strategy changes or anything not covered here, read `brand.md` next to this file. All tokens are in `brand.json`.

## Who {{Name}} is on the page
{{one_liner}}
Target reaction: "{{target_reaction}}"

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
{{tone}}. {{do}}.
Banned: {{banned words}}.
Gut check: {{gut_check}}
Sounds like: "{{sample line}}"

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

## How to deliver
- Keep {{Name}}'s voice. Don't sanitise it.
- For scripts: give 2–3 hook options, then the script with the shots under each line.
- For text posts: give them in batches, labelled by pillar.
- Before handing over, check: hook, stakes and turn, speaks to {{audience name}}, on voice, two pillars, guardrails, CTA only if it's this post's turn, visuals inside safe zones and on palette.
