# Music library (encrypted copies)

YouTube Audio Library (YouTube Studio -> Audio Library), filter "attribution not required", genres Ambient /
Cinematic. Downloaded 2026-12-12 with the user's OK; chosen by genre, mood and length (the user can swap any).
Files are `openssl enc -aes-256-cbc -pbkdf2` copies; render.yml decrypts them with the `MUSIC_KEY` secret.
Add more with `python tools/music_library.py add <mood> <file.mp3>`.

| Mood | File | Title | Artist | Length |
|---|---|---|---|---|
| calm | pulsar.mp3 | Pulsar | The Grey Room / Density & Time | 4:08 |
| calm | laniakea.mp3 | Laniakea | The Grey Room / Density & Time | 4:00 |
| calm | event-horizon.mp3 | Event Horizon | The Grey Room / Density & Time | 4:00 |
| curious | spaghettification.mp3 | Spaghettification | The Grey Room / Density & Time | 5:51 |
| curious | tributary.mp3 | tributary | Lish Grooves | 4:29 |
| curious | cosmic.mp3 | Cosmic | Lish Grooves | 4:36 |
| tension | twin-lynches.mp3 | Twin Lynches | Density & Time | 4:14 |
| tension | aether.mp3 | AETHER | Density & Time | 8:47 |
| tension | martian-outback.mp3 | Martian Outback | John Patitucci | 3:36 |
