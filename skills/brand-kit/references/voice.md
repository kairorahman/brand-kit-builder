# Voice: learning how they actually talk

The goal is that the user reads a draft and thinks *"I'd say that"*, not *"that's good copy"*. The only way there is **their real words**. Generic AI writing sounds polished and interchangeable; this method replaces that with measured, checkable rules built from their own talking and writing.

## 1. Gather their own words

Ask for raw, unpolished material first. Ranked from most to least revealing:
1. **Unscripted talking:** podcast or interview clips, IG Stories, lives, voice notes, Loom videos, calls they're OK sharing. This is how they actually think out loud.
2. **Messages to friends or peers:** WhatsApp or DMs about their work (they can redact names). This is the most honest written voice there is.
3. **Talking-to-camera videos:** even scripted ones. Their delivery shows rhythm and energy.
4. **Captions, posts, newsletters, emails:** their public written voice. Skip anything a ghostwriter or AI wrote; ask.
5. **Their best-performing captions:** these tell you which version of their voice the audience responds to.

**Target:** 1,500+ words per mode (spoken and written). That's about 10 minutes of talking or 30 captions. Under 500 words is guesswork, so say so and keep the voice section in draft.

Where it goes: `inbox/voice/` (ingest routes media and `.srt` to `references/voice/spoken/`, and text and `.csv` exports to `references/voice/written/`). Instagram, TikTok and YouTube captions can be pulled with a connected scraper (Apify) or a YouTube transcript tool. Only use the user's own accounts and public posts.

**The shortcut for people who hate writing:** ask them to record one 10–15 minute voice note, phone memo or Loom just talking: what they're working on, something they believe that others in their space get wrong, a recent win or mistake. Transcribe it. That's their natural speaking voice in one go.

## 2. Transcribe and measure

```bash
python3 scripts/transcribe.py --check          # is whisper.cpp set up? prints setup if not
python3 scripts/transcribe.py <kit>            # transcribes references/voice/spoken/*, local, nothing uploaded
python3 scripts/voice_profile.py <kit>         # rhythm, pronouns, fillers, signature phrases, habits → analysis/voice.json
```
If transcription isn't set up, don't block on it. Ask them to export captions as `.srt` from CapCut, Premiere or YouTube Studio, or offer `transcribe.py --get-model base`, which is a ~150MB download. Only run that after they agree.

Translating the numbers:
| Metric | Reads as |
|---|---|
| avg sentence < 9 words, short_sentences_pct > 40 | punchy, conversational. Write in fragments. One-line paragraphs are fine |
| avg sentence > 18 | flowing, explanatory. Don't chop them into slogans |
| variation_sd high | they mix short punches with long runs. Copy that rhythm, don't flatten it |
| reading_ease 80+ | everyday words. Never "leverage", "utilise" or "elevate" |
| i ≫ you | storyteller or diarist. Lead with "I" moments |
| you ≫ i | teacher or coach. Talk to the viewer directly |
| questions_pct high | they think in questions. Use rhetorical hooks |
| contractions high | casual. Never write "do not", "I am" |
| fillers | split into the tics that ARE them (keep a little in scripts) and the noise to cut |
| signature_phrases | gold, but use them sparingly (1 per piece max) or it turns into parody |
| written habits | match case, line breaks, emoji and hashtag habits exactly |

## 3. Write the voice guide

Fill `voice` in brand.json:
- `summary`: 2–3 sentences, as if briefing a ghostwriter. ("Talks like a mate explaining something over coffee: short bursts, lots of 'honestly', always lands on a one-line takeaway. Never preachy.")
- `spoken` vs `written`: they differ. Scripts follow spoken; captions follow written.
- **Make it measurable:** "most sentences under 10 words; one idea per line; lowercase captions; no hashtags; max one emoji". Rules a stranger could check beat adjectives.
- `before_after`: 4–6 pairs of how generic AI would write a line, and how they'd say it. This is the single most useful thing for future drafts.
- `sample_lines`: verbatim lines from their content, never paraphrased.
- `vocabulary`: words they reach for, slang, words they'd never use, and their swearing level.
- `banned_words`: their own dislikes, plus default AI tells unless they actually talk that way: "game-changer", "unlock", "elevate", "dive in", "journey", "here's the thing", "let that sink in", "in today's world", em-dash-heavy rhythm, rule-of-three lists.
- `metrics`: copy the key numbers from analysis/voice.json so drafts can be checked against them later.

## 4. Calibrate (prove it, then keep learning)

Don't mark voice as confirmed until a draft passes.
1. **Spot the real one.** Write 3 short pieces in their voice (a caption, a text post, a hook with 4 lines of script) on topics from their pillars. Mix them with 2 real lines or captions of theirs and don't say which is which. Ask them to pick the AI ones. If they can't tell, or say "I'd post that", it passes. *(This makes a great moment on camera.)*
2. **Edit pass.** For anything that fails, ask them to rewrite it the way they'd say it. Compare your draft with their edit and name the pattern ("you cut every intro sentence", "you swapped 'incredible' for 'mad'"). Add the lesson to `voice.calibration_log` and turn it into a `do`/`dont` rule or a `before_after` pair.
3. Repeat until 2 out of 3 drafts need only light edits.

**Ongoing:** the packaged brand skill tells Claude to keep learning. Whenever the user rewrites a draft, Claude names the lesson and, with their OK, adds it to the calibration log. The voice gets sharper the more they use it.

## Privacy
- `sample_lines` and `before_after` end up in brand.json, brand.md and the packaged skill. Before packaging, check none of them contains private details (names, addresses, family, health, finances) or anything in `guardrails`.
- Transcripts stay in the kit folder. Don't copy raw transcripts or private messages into the packaged skill; only the distilled voice rules and approved sample lines.
