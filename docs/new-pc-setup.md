# Setting up another PC (Claude Code + yt-pipeline)

Written 2026-12-12 when the user asked how to run Claude on a second computer. Renders and voice files live on
GitHub (Actions + the repo), so any Windows 10/11 PC with 4 GB+ RAM can do the rest. Steps 1-2 need the user's own
logins and files; step 4 is for Claude on the new PC ("docs/new-pc-setup.md'yi uygula").

## 0. No setup at all: Remote Control
To talk to the session running on the main PC from anywhere: type `/remote-control` in that session (or start it
with `claude --remote-control`), then open claude.ai/code in any browser or the Claude mobile app and pick the
session. The main PC and its `claude` process must stay on.

## 1. The user installs (own accounts)
- Git for Windows, Python 3.12 (python.org, tick "Add to PATH"), Node.js, GitHub CLI, Google Chrome,
  ffmpeg (`winget install Gyan.FFmpeg`).
- Claude Code, in PowerShell: `irm https://claude.ai/install.ps1 | iex` (or `winget install Anthropic.ClaudeCode`),
  then run `claude` and log in with the same Claude account (the usage limit is per account: both PCs share it).
- `gh auth login` with the same GitHub account.
- Chrome: sign in to the channel's Google account; install the Claude in Chrome extension, sign in with the same
  Claude account.
- Keys, typed by the user in their own PowerShell window (never in chat, never with the `!` prefix):
  `setx ELEVENLABS_API_KEY "..."` and, once it exists, `setx CENSUS_API_KEY "..."`.

## 2. Copy from the main PC by USB stick (not chat, e-mail or cloud; delete from the stick afterwards)
- `%USERPROFILE%\.yt-pipeline\`: `client_secret.json`, `token.json`, `token_upload.json`, `music.key`
  (YouTube access and the music key: whoever has these can upload to the channel). Not `venv` (rebuilt below).
- `%USERPROFILE%\.claude\projects\C--projeler-yt-pipeline\memory\` (Claude's memory; it is per machine and not
  synced) and `%USERPROFILE%\.claude\CLAUDE.md`, `%USERPROFILE%\.claude\youtube\voice.md`.
- Optional: the old conversations (`*.jsonl` in the same projects folder), only if `/resume` of an old session is
  wanted. PROGRESS.md + memory carry the context without them.

## 3. Clone to the same path
`git clone https://github.com/otomasyon497/yt-pipeline C:\projeler\yt-pipeline`
The same path keeps the memory folder name (`C--projeler-yt-pipeline`) and the skill junction targets valid.

## 4. Claude finishes the setup
- Git identity: `git config --global user.name otomasyon497` and the same `@users.noreply.github.com` address as
  the main PC (`git config user.email` there; never the user's personal e-mail).
- Pipeline venv: `python -m venv %USERPROFILE%\.yt-pipeline\venv`, then with its python:
  `-m pip install pydantic requests numpy soundfile Pillow shapely searoute rasterio pypdfium2 soxr scipy pyproj pyshp pypdf`
  (the main PC's top-level venv packages, 2026-12-12; `pipeline/requirements.txt` is the runner's list).
- System python: `python -m pip install google-api-python-client google-auth-oauthlib google-auth-httplib2 requests numpy Pillow yt-dlp`.
- Remotion: `npm ci` in `remotion/`.
- Skill junctions (fresh clones lack them): for each of threejs-geometry, threejs-react-three-fiber,
  threejs-textures, thumbnail-design, youtube-scriptwriting:
  `New-Item -ItemType Junction -Path .claude\skills\<name> -Target C:\projeler\yt-pipeline\.agents\skills\<name>`.
  remotion-best-practices has no licence upstream: restore it from `skills-lock.json`, never commit it.
- oh-my-claudecode plugin: `/plugin marketplace add https://github.com/Yeachan-Heo/oh-my-claudecode.git`, then
  `/plugin install oh-my-claudecode@omc`.
- Checks (print no secrets): `python tools/yt_upload.py playlists --dry-run` (YouTube token works),
  `gh run list -L 1` (GitHub works), and that `[Environment]::GetEnvironmentVariable('ELEVENLABS_API_KEY','User')`
  is non-empty (test the length only).
- Music: the runner decrypts `music/library-enc` with the MUSIC_KEY secret, so renders need nothing local. The plain
  copies (`music/library/`, git-ignored) exist only on the main PC; music.key is needed to add tracks. Without it,
  `tools/music_library.py` now stops instead of making a new key (a new key would overwrite MUSIC_KEY and break
  every render).

## 5. Two PCs, one project
- One PC at a time: `git pull` before starting; Claude commits and pushes after every step.
- Memory is per PC: after working on the second PC, copy the memory folder back (or keep one main PC and use
  Remote Control from the other).
