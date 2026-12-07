# Reading references: turning taste into rules

The scripts give you numbers. This guide turns the numbers, plus what you see in the contact sheets, into rules someone could brief to a shooter, an editor or a designer.

## Translating fingerprints (analyze_images / analyze_videos)
| Field | Low | High | What it becomes in the kit |
|---|---|---|---|
| brightness | < 0.30: low-key, moody | > 0.62: airy, high-key | grade.description, photography.lighting |
| contrast (luma SD) | < 0.16: soft, flat, film | > 0.27: punchy, crushed | grade rules ("lift blacks slightly", "deep blacks") |
| saturation | < 0.18: muted, editorial | > 0.42: vivid, pop | colour ratio, grade |
| warmth (R−B) | < −0.03: cool, teal | > 0.06: warm, amber | grade, colour tokens |
| shadows_pct / highlights_pct | | | how much negative space and silhouette is in play |
| accent_hues | | | the "colour pop" to plan into wardrobe and sets |
| avg_shot_s | < 1: hyper-fast | > 4: long takes | motion.pacing, format structure |
| hook_cuts_first_3s | 0: single-shot hook | 3+: montage hook | hook rules |

These are averages, so trust your eyes over the numbers. A single neon sign in a dark frame barely moves saturation, but it might be the whole look.

## What to look for in contact sheets and screenshots
**Framing:** locked-off tripod or handheld? Wides or close-ups? Centred and symmetrical, or rule-of-thirds? Low angles? Negative space for text?
**Subject:** face to camera, or the hands and objects doing the work? Is the person in the frame at all?
**Light:** window, practicals (lamps, neon), golden hour, flash, studio softbox?
**Edit:** cut on beat or on line? Speed ramps? Match cuts? Whip transitions? Freeze frames?
**Text on screen:** where does it sit? What size, case and font genre? Word-by-word captions or full lines? Boxed or plain?
**Covers and thumbnails:** a consistent template, or not? Title length? Is there a face? Corner labels? Is the grid planned as a whole?
**Hook (first 3 frames):** a pattern interrupt, a strong visual, text-led, or a face with a line?
**Texture:** grain, light leaks, gate weave, borders, rounded frames, overlays?
**Sound (ask, or listen if the user describes it):** music genre, VO tone, SFX density.

## Writing the Style DNA
- Name what the references have in common. Two of seven isn't a pattern; five of seven is.
- Separate **look** (grade, palette, framing) from **structure** (format, pacing, hook) from **packaging** (covers, type). Users often love one reference's structure and another's look.
- Every `borrow[]` item must be briefable: *"Locked-off wide of the activity, then a handheld insert, new shot per VO line (~1.5s)"*, not *"cinematic b-roll"*.
- Call out signature moves that belong to someone else (a creator's exact title card, their catchphrase) under `avoid[]`. Borrow the principle, not the signature.
- If the references contradict each other (bright pastel and dark moody), say so and ask which way to go. Don't average them into mud.

## Account notes
For each reference account, write one line each for:
- **Take:** the one or two things to borrow.
- **Leave:** what doesn't fit this audience or this person.
