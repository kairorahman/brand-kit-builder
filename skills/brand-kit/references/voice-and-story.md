# Voice and story: learning how they talk and who they are

The goal is that the user reads a draft and thinks *"I'd say that"*, not *"that's good copy"*. Two things get you there: **their real words** (voice) and **their real life** (story). Generic AI writing fails on both: it sounds polished, and it makes things up.

## 1. Gather their own words

Ask for raw, unpolished material first. Ranked from most to least revealing:
1. **Unscripted talking:** podcast or interview clips, IG Stories, lives, voice notes, Loom videos, calls they're OK sharing. This is how they actually think out loud.
2. **Messages to friends or peers:** WhatsApp or DMs about their work (they can redact names). This is the most honest written voice there is.
3. **Talking-to-camera videos:** even scripted ones. Their delivery shows rhythm and energy.
4. **Captions, posts, newsletters, emails:** their public written voice. Skip anything a ghostwriter or AI wrote; ask.
5. **Their best-performing captions:** these tell you which version of their voice the audience responds to.

**Target:** 1,500+ words per mode (spoken and written). That's about 10 minutes of talking or 30 captions. Under 500 words is guesswork, so say so and keep the voice section in draft.

Where it goes: `inbox/voice/` (ingest routes media and `.srt` to `references/voice/spoken/`, and text and `.csv` exports to `references/voice/written/`). Instagram, TikTok and YouTube captions can be pulled with a connected scraper (Apify) or a YouTube transcript tool. Only use the user's own accounts and public posts.

**The shortcut that feeds both voice and story:** ask them to record one 10–15 minute voice note, phone memo or Loom answering the story questions in section 3. Transcribe it. You get their speaking voice *and* their story in one go. Recommend this to anyone who hates writing.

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

## 3. Learn who they are (story mining)

Read anything in `references/about/` (bio, CV, LinkedIn PDF, press, about page). If they give links to a public site or profile, read those too. Then interview them. Ask for **stories, not adjectives**. "Tell me about a time…" beats "describe yourself". Ask 3–5 at a time, or send the whole list for the voice-note shortcut.

**What you do**
- What do you do, in the words you'd use with a friend? And who do you do it for?
- What can people buy, book or join from you?
- What's the proof: clients, results, numbers, names you're allowed to mention?

**Origin**
- Where were you before this? What were you doing day to day?
- What was the moment it changed? Where were you, and what happened?
- Why do you keep doing it when it's hard?

**Story bank prompts** (each answer becomes a `story_bank` entry, which turns into future posts)
- The first time you got paid for this.
- Your worst moment or biggest mistake in the work, and what it taught you.
- A time you were completely wrong about something.
- A client, collaborator or person who changed how you work.
- Something you turned down, and why.
- A ritual, place or object that's part of your work.
- The moment you knew you were onto something.

**What you believe**
- What does everyone in your industry get wrong?
- What would you argue about at dinner?
- What advice do you hate?

**Your world:** where you're based, places you film, people who appear (and whether they can be named), routines, interests outside work.

**Off limits:** topics, people or details never to mention (family, exes, money, health, politics, specific clients). Record them in `about.off_limits` and in `guardrails`, and respect them everywhere.

Write `about` in **their words**. Lift phrases from the transcripts and keep their tense and slang. Never invent details, numbers, names or achievements. If something's missing, leave it empty and ask.

## 4. Write the voice guide

Fill `voice` in brand.json:
- `summary`: 2–3 sentences, as if briefing a ghostwriter. ("Talks like a mate explaining something over coffee: short bursts, lots of 'honestly', always lands on a one-line takeaway. Never preachy.")
- `spoken` vs `written`: they differ. Scripts follow spoken; captions follow written.
- **Make it measurable:** "most sentences under 10 words; one idea per line; lowercase captions; no hashtags; max one emoji". Rules a stranger could check beat adjectives.
- `before_after`: 4–6 pairs of how generic AI would write a line, and how they'd say it. This is the single most useful thing for future drafts.
- `sample_lines`: verbatim lines from their content, never paraphrased.
- `vocabulary`: words they reach for, slang, words they'd never use, and their swearing level.
- `banned_words`: their own dislikes, plus default AI tells unless they actually talk that way: "game-changer", "unlock", "elevate", "dive in", "journey", "here's the thing", "let that sink in", "in today's world", em-dash-heavy rhythm, rule-of-three lists.
- `metrics`: copy the key numbers from analysis/voice.json so drafts can be checked against them later.

## 5. Calibrate (prove it, then keep learning)

Don't mark voice as confirmed until a draft passes.
1. **Spot the real one.** Write 3 short pieces in their voice (a caption, a text post, a hook with 4 lines of script) on topics from their pillars and story bank. Mix them with 2 real lines or captions of theirs and don't say which is which. Ask them to pick the AI ones. If they can't tell, or say "I'd post that", it passes. *(This makes a great moment on camera.)*
2. **Edit pass.** For anything that fails, ask them to rewrite it the way they'd say it. Compare your draft with their edit and name the pattern ("you cut every intro sentence", "you swapped 'incredible' for 'mad'"). Add the lesson to `voice.calibration_log` and turn it into a `do`/`dont` rule or a `before_after` pair.
3. Repeat until 2 out of 3 drafts need only light edits.

**Ongoing:** the packaged brand skill tells Claude to keep learning. Whenever the user rewrites a draft, Claude names the lesson and, with their OK, adds it to the calibration log. Whenever they tell a new story in chat, Claude offers to add it to the story bank. The voice gets sharper the more they use it.

## Privacy
- The `about` section ends up in brand.json, brand.md and the packaged skill. Before packaging, check that nothing they marked off-limits or private is in there, and that nothing sensitive (addresses, family details, health, finances) is stored unless they want it.
- Transcripts stay in the kit folder. Don't copy raw transcripts or private messages into the packaged skill; only the distilled voice rules and the stories they approved.
