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
- Speed (user, 2026-12-12): new reads come from ElevenLabs at `speed` 1.08 (docs/voice-pace.json settings); the
  projection scales the measured pace by speed / measured_speed. Never stretch a read afterwards (script
  `voice_tempo`, rubberband): the user found the stretched New Mexico voice bad. eleven_v4 support for `speed` is
  not documented: after the first paragraph of the next full read, check its pace before reading on.
- Model: `eleven_v4` (100,000 characters per request). **Charged 0.44 credits per character** on our account, read from
  the usage history (NM 7,445 for 16,835 characters, UP 7,661 for 17,317, WV 7,375 for 16,735): a full read = ~7,400.
- Key: the user's environment variable `ELEVENLABS_API_KEY` (user scope). Claude never types, prints or stores it.
  In a session started before `setx`, load it in the same PowerShell call:
  `$env:ELEVENLABS_API_KEY = [Environment]::GetEnvironmentVariable('ELEVENLABS_API_KEY','User')`.
- Python: use `%USERPROFILE%\.yt-pipeline\venv\Scripts\python.exe` for these tools (numpy + requests); the system
  python has no numpy.
- The credit balance settles minutes after a call: do not trust a before/after difference read immediately.

## Steps
1. **Text lock** (no credits): script.json built, `episode_check` OK, factcheck has no FIX/unmatched, no `[CHECK]`
   left in drafts/narration.md, and the **user has OK'd the text** (show a Turkish chapter-by-chapter summary;
   label your own descriptions as yours, never as narration).
2. **Cost**: `python tools/eleven_voice.py cost <slug>` -> characters for the full read and for the hook sample.
   Budget (user, 2026-12-14): the credits are spread over 6 videos (West Virginia + 5). At ~7,400 credits a read that is
   no limit (96,812 left after WV = about 13 reads), so length decides: ~2,950 words, 15-20 min. Run `credits` before
   every read and report what is left and for how many videos, in CREDITS, never in characters.
3. **Hard names**: add respellings to `episodes/<slug>/pronunciations.json` (`"eleven": "..."`) before any read.
4. **No paid sample** (user, 2026-12-06): the length is projected from the channel pace in `docs/voice-pace.json`
   (real pace of the last full read as played after shaping; Texas: 167 words/min, projection 17:20 vs real 17:19).
   If the projection is outside 16:12-19:48, fix the TEXT before any credit is spent. `sample` = new voice/model only.
   No hook-first voicing either (user, 2026-12-11): do not voice the intro alone for a listen check; after the text
   OK, run step 5 for the whole episode at once.
5. **Full read, one paragraph per call** (user, 2026-12-06: NOT whole chapters in one call):
   `python tools/eleven_voice.py full <slug> --yes` in the background (venv python). Each call is stitched to the
   previous paragraphs' requests (previous_request_ids, <2 h, eleven_v4) and gets the next text, so it runs on
   like one take. Read the whole episode in one sitting so the stitching chain is unbroken.
6. **Joins must not be heard** (user: "like one take"): the render plays every paragraph through
   `pipeline/voice_join.py: shape()` (lead-in 0.02-0.06 s, closing silence 0.24-0.40 s -> joins 0.64-0.84 s, a bit
   longer than a full stop; level matched; end bursts cut; 8 ms edge fades). Then
   `python tools/eleven_voice.py seams <slug>`: joins are measured against the voice's own sentence breaks inside
   paragraphs; only steps beyond their 95th percentile are flagged, with the minute in the listening file.
   Listen to every flagged join; re-read a paragraph (step 8) only if the join is audible.
7. **Listening file**: `python tools/eleven_voice.py listen <slug>` -> `build/eleven/<slug>/<slug>_full_listen.mp3`
   (exactly what the render plays); give the user the full Windows path and the flagged minutes.
8. **Fix one paragraph**: `python tools/eleven_voice.py full <slug> --yes --only c05p04` (150-300 credits; read
   alone with the neighbouring text as context).
   A text change after voicing makes that paragraph "stale"; the render stops until it is re-read.
9. Script must say `"voice": "eleven:UT7AugYlxWsVdrgk7TZr"`; commit `episodes/<slug>/voice/` (FLAC + JSON) and push
   before the render, because the runner never calls ElevenLabs.

## Why one paragraph per call
The user's choice. Fixes stay cheap (one paragraph), pictures stay timed to the words, and request stitching +
voice_join shaping make the joins behave like the voice's own sentence breaks (Texas: level step median 1.7 dB
vs 1.3 inside paragraphs; pitch reset 36 % vs 31 %).

## Voice Design (only when the user asks for a new voice)
`python tools/eleven_design.py make --model v4` -> `build/voice-design/v4/` (5 male descriptions x 3 previews,
~5 x text length credits). `save sesN --model v4 --name "..."` adds the chosen one to the account.
