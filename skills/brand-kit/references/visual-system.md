# Visual system rules

## Colour
- **Start from evidence:** the aggregate palette of the references, the logo's colours, and the dominant colours of the footage after the house LUT is applied. A palette that fights the grade will never look right on video.
- **Token roles:** `ground` (dark or light base), `surface` (cards), `text`, `muted` (labels), `accent` (the signature colour), `accent-2` (support). Add extras like `highlight` or `warning` only if they're needed.
- **Ratio:** write the per-frame ratio, e.g. "70 ground or footage / 20 text / 10 accent". The accent is precious: it's for one word, one line or one element.
- **Contrast:** text on ground must be at least 4.5:1 (build_board.py prints it), and labels at least 3:1. Accent text needs to be large (24px+ in a 1080 frame) if it's under 4.5:1.
- **Avoid pure #000 and #FFF** for a premium feel (use near-black and bone) unless the brand is deliberately stark. If the user has a standing preference (e.g. pure white captions), it wins.
- **One signature colour** that people associate with the brand beats a rainbow.

## Typography
- **Roles:** `hook / headline` (covers, big words), `editorial / serif` (optional contrast), `body / labels` (small caps labels, credits, slide body), `captions (video)`.
- **Max two families per frame.** Pair by contrast: condensed or heavy sans with a refined serif, or an expanded sans with a thin weight of the same family.
- **Uploaded fonts come first.** Fill gaps with free Google fonts so anyone on the team can install them. Write down `source` and `licence` for every font.
- **Licensing:** fonts.py flags "demo", "personal use" and restricted embedding. Those can't go in client deliverables or ads without a paid licence. Tell the user, and offer a free alternative with a similar feel.
- Define the case (ALL CAPS, sentence, lower), tracking and weights per role. Define how a "signature move" works (e.g. a small accent kicker over one huge word).
- **Thumbnail legibility:** the hook face must survive at about 160px wide. Avoid hairline weights for titles.

## Logo
- Files: master, white, black, brand-colour, avatar (circle-safe), watermark, favicons (logo_kit.py).
- Rules: clear space (e.g. the height of one letter), minimum size, video watermark position and opacity (e.g. bottom-right, 60%, 120px wide on a 1080 frame), and misuse (no stretching, no recolouring outside the tokens, no busy backgrounds behind it, no drop shadows).
- If there's no logo: a clean wordmark in the hook font plus a monogram for the avatar is usually enough for a personal brand. Offer to sketch options, and suggest a designer for anything beyond that.

## Grade
- **One look on everything.** Record the LUT file, whether it's a conversion LUT (LOG → Rec709, which needs LOG footage) or a creative look, the camera profile it expects, and its intensity. luts.py flags conversion LUTs by name; confirm with the user.
- Describe the target look in words and fingerprint terms (e.g. "warm, low-key, soft contrast, muted except practicals").
- Rules: protect skin tones, keep whites at bone rather than clipped, add grain only on Life-type content, and never stack LUTs.
- **Mobile and Lightroom presets** (.xmp, .dng, .lrtemplate): record them by name and say where each one is used (photos vs video covers). Claude can't apply them, but the editor can.
- **CapCut, Premiere, Resolve, FCP:** note where to load the LUT and at what strength.

## Shooting
- Lighting style, framing rules, recurring props and objects, wardrobe colours (plan around the accent), and a **hero frame** rule: one art-directed shot per video that doubles as the cover.

## Motion and edit
- Pacing (average shot length from the analysis), cut style, transitions, how text animates, caption style (font, size, position, case, colour, words per line), music genre and energy, SFX density, VO processing.

## Graphic elements
- Corner labels, borders, rounded frames, grain, stickers, arrows, progress bars: anything that recurs. Fewer recurring elements, used every time, beat many used sometimes.
