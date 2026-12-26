# The Ozarks go up (order of 26 December 2026; everything before Sunday 27 December 17:00 Turkish time)

The user's words: "herşeyi hazırla ve bana yerini bildir" / "tamam, bitince haber ver, videonun yerini söyle" / "tr saatiyle pazartesi gece 02:00 ye yeni video yetişir". They were told: the film goes up before Sunday 18:00 and is public
Monday 28 Dec 02:00; until then they can say "dur".

1. Film: `powershell -File tools\fetch_episode.ps1 ozarks -Delete` -> `Videos\yt-pipeline\ozarks\ozarks.mp4`; `tools/join_check.py ozarks <film> --sheet build/oz_joins.jpg` (venv python); look at the sheets of `tools/frame_audit.py ozarks`, `--approve`.
2. Tell the user the place at once (they want to watch it), with the measured time of the drawing.
3. `tools/upscale_4k.py ozarks`; look at three frames.
4. `youtube.txt` in the folder: title "The Ozarks Are Hiding a Town That Was Taken Away", chapters of the NEW film, no credits in the text, playlists come from docs/playlists.json (slug is in two lists).
5. `python tools/yt_upload.py ozarks --publish-at 2026-12-27T23:00:00Z`; note the id.
6. Studio (Chrome): own test with cover A, B, C (thumbnails only), end screen: "Videodan içe aktar" from 99a8bZviW_8, box 1 = New Mexico ZWFjF4tT0jM (the film's last sentence names it), times of the new ending; reopen and read back.
7. Only now Michigan: `python tools/yt_upload.py reschedule` 99a8bZviW_8 -> 2027-03-07T23:00:00Z; read back both dates.
8. `python build/oz_swap.py <id> --write`, commit, push. Then `tools/ig_series.py` needs nothing more (the pictures carry no link).
9. YouTube posts (community.md): Michigan's four posts of this week -> March (three dots -> "Düzenle"), the four Ozarks posts in (27 Dec 20:00 quiz, 28 Dec 02:30 card, 30 Dec 20:00 quiz, 1 Jan 20:00 poll).
10. Instagram: the 12 Ozarks pieces of docs/instagram-2027.json (ids "3-...") at the hours of Michigan's; Michigan's 12 leave the planner (deleted for good only after the user's yes, else "Hikayeyi yeniden planla" to a late date). First hour: Sunday 18:00.
11. West Virginia: end screen box 1 and `end_screen_related` = the new id (done by oz_swap.py in the files).
12. PROGRESS.md, memory (next-five-topics, michigan-recut), cron 7554f015 (asks about Michigan on Monday 08:47: now the Ozarks), plan file.
13. Monday morning: is it public, pinned comment, end screen seen on the watch page.
