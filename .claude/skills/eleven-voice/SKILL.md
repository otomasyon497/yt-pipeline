---
name: eleven-voice
description: >-
  Voice an Ink & Orbit episode with ElevenLabs without wasting credits: text lock, paid hook sample with
  measured pace, full read paragraph by paragraph, seam check, single-paragraph fixes, one listening file.
  Use whenever narration is to be generated or changed, a word is mispronounced, a paragraph is rewritten
  after voicing, or the user asks about the voice, credits or ElevenLabs models.
---

# eleven-voice

Credits are money: every step below exists so the full read happens **once**.

## Fixed facts
- Channel voice: **"Ink & Orbit Narrator"**, voice_id `UT7AugYlxWsVdrgk7TZr` (our own Voice Design, v4, chosen by
  the user 2026-12-06: most natural, best emotion). **Male only**: never design, propose or test female voices.
- Model: `eleven_v4` (1 credit per character, same as v2; 100,000 characters per request).
- Key: the user's environment variable `ELEVENLABS_API_KEY` (user scope). Claude never types, prints or stores it.
  In a session started before `setx`, load it in the same PowerShell call:
  `$env:ELEVENLABS_API_KEY = [Environment]::GetEnvironmentVariable('ELEVENLABS_API_KEY','User')`.
- Python: system `python` works for the tools; `build_script.py` / pipeline code need
  `%USERPROFILE%\.yt-pipeline\venv\Scripts\python.exe`.
- The credit balance settles minutes after a call: do not trust a before/after difference read immediately.

## Steps
1. **Text lock** (no credits): script.json built, `episode_check` OK, factcheck has no FIX/unmatched, no `[CHECK]`
   left in drafts/narration.md, and the **user has OK'd the text** (show a Turkish chapter-by-chapter summary;
   label your own descriptions as yours, never as narration).
2. **Cost**: `python tools/eleven_voice.py cost <slug>` -> characters for the full read and for the hook sample.
3. **Hard names**: add respellings to `episodes/<slug>/pronunciations.json` (`"eleven": "..."`) before any read.
4. **No paid sample** (user, 2026-12-06): the length is projected from the channel pace in `docs/voice-pace.json`
   (real words/second of the last full read; Texas: 165 words/min, projection 17:34 vs real 17:35). If the
   projection is outside 16:12-19:48, fix the TEXT before any credit is spent. `sample` is only for a new voice/model.
5. **Full read**: `python tools/eleven_voice.py full <slug> --yes` (run in the background). Default `--by chapter`:
   the paragraphs of a chapter are read in ONE call, so the emotion runs through the whole chapter, then cut into
   per-paragraph clips in the pauses (tested 2026-12-06: every cut in silence). After a complete read the
   channel pace is updated automatically.
6. **Seam check** (no credits): loudness per paragraph within ~2 dB, no burst after the closing silence, no
   paragraph starting at full level. `pipeline/tts.py: clean_edges()` trims end bursts and fades 8 ms at render;
   re-read a paragraph only if it is audibly wrong.
7. **Listening file** for the user: join the paragraphs with PARA_PAUSE / CHAPTER_PAUSE through `clean_edges`
   into `build/eleven/<slug>/<slug>_full_listen.mp3` and give the full Windows path.
8. **Fix one paragraph**: `python tools/eleven_voice.py full <slug> --yes --only c05p04` (150-300 credits; read
   alone with the neighbouring text as context).
   A text change after voicing makes that paragraph "stale"; the render stops until it is re-read.
9. Script must say `"voice": "eleven:UT7AugYlxWsVdrgk7TZr"`; commit `episodes/<slug>/voice/` (FLAC + JSON) and push
   before the render, because the runner never calls ElevenLabs.

## Why chapters, cut into paragraphs
One request could hold the whole script, but a fix would then cost the full read again and very long reads
drift in tone. A chapter per call keeps the performance continuous; per-paragraph clips keep fixes cheap and
the pictures timed to the words.

## Voice Design (only when the user asks for a new voice)
`python tools/eleven_design.py make --model v4` -> `build/voice-design/v4/` (5 male descriptions x 3 previews,
~5 x text length credits). `save sesN --model v4 --name "..."` adds the chosen one to the account.
