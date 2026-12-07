# Thumbnails and covers

Packaging decides whether anyone watches. Each style is a **repeatable template**, not a one-off design.

## Principles (apply to every style)
1. **One idea, readable in a second.** 2–5 words. If the title needs reading, it's a caption.
2. **Design for small.** Check every render at feed size (around 160–240px wide). The title and subject must survive.
3. **The thumbnail adds to the title, it doesn't repeat it.** On YouTube, the video title and the thumbnail text should be different halves of one curiosity gap.
4. **One focal point.** A face with clear emotion, or one strong object, or one huge word. Never all three fighting.
5. **Consistency builds a recognisable grid:** the same type treatment per series, the same label positions, the same grade.
6. **Contrast first:** subject against background, text against image. Use the shade layers in the templates instead of outlines and drop shadows, unless the style calls for them.
7. **Stay inside safe zones** (see platform-specs.md). Render with `--guides` once per style to check.
8. **Never put the critical info where UI sits:** YouTube's duration badge (bottom-right), the Reels caption and buttons (bottom and right), the profile-grid crop (top and bottom of 9:16).

## Style recipes to adapt
| Style | Best for | Layout |
|---|---|---|
| **Kicker + huge word** | build logs, series covers | small accent kicker line over one or two huge words, top third |
| **Face + 3 words** | YouTube, talking head | face on one third with clear emotion, 2–4 words on the other side, shaded edge |
| **Editorial serif + swash** | lifestyle, photo dumps | serif caps title with one script swash letter, film-credit block, grain |
| **Place name** | travel, "Frames From" | thin expanded kicker over a heavy place name, centred |
| **Typographic take** | opinions, quotes | text-card, sentence case, ragged stack, no image |
| **Before/after split** | transformations, tutorials | split frame with labels, arrow or divider in the accent |
| **Object hero** | product, process | one art-directed object frame, minimal small title |
| **Number-led** | lists, timelines | huge number in the accent with a short label |

## Building a style in the kit
For each style, fill `thumbnails.styles[]`:
- `name`, `platforms`, `size`
- `layout`: where the subject, title and labels go
- `title`: font role, max words, position, colour, case
- `image`: what the frame must show (face/emotion, hero frame, object), and how it's pulled
- `elements`: corner labels, logo, grain, borders
- `template`: which file in `templates/` renders it (copy one and customise it if needed)
- `example_files`: the clean renders (paths relative to the kit)

## Grid planning (Instagram)
- The grid shows 3:4. Plan covers in rows of three: alternate image-led and type-led, or keep one series per column.
- Corner labels (date, series, name) in a muted small-caps style make a feed look art-directed with almost no effort.

## Rendering
```bash
python3 scripts/thumbnail.py <kit> thumb-youtube --title "I QUIT *MY JOB*" --kicker "Day 1" \
  --image frame.jpg --guides --out <kit>/outputs/thumbnails/yt-test.png
```
Placeholders: `--title` (`\n` for a line break, `*word*` to colour it with the accent), `--kicker`, `--sub`, `--label_tl`, `--label_tr`, `--footer`, `--title_size`, `--align`, `--bg_color`, `--logo`, and `--set grain=.15` or `--set bg-pos="30% center"`. After rendering, Read the PNG and judge it at small size before showing the user.
