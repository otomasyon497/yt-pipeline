# Stage 1: Beyaz Sayfa + Mastery basics, our notes (2026-12-04)

Our own words only. Transcripts, audio and frames stay private in `.course-notes` and are deleted after these notes.
Each row: what the lesson teaches, where Ink & Orbit (I&O) and Day 100 (D100) stand, and the gap.

## Study method (Eğitime Giriş, Telegram)
- The course is meant to be watched once without notes, then again with notes, and re-watched after real attempts;
  the point is the reasoning, not recipes. For us: every lesson rule becomes a checkable rule in our tools/docs,
  and we come back to these notes after each upload's numbers.
- Search the past Q&A before asking (for us: search PROGRESS.md / docs before re-deriving).

## Account and channel setup (Google Hesabı, Kanal Yönetimi)
| Lesson says | I&O now | D100 now | Gap |
|---|---|---|---|
| Owner Gmail is used only in emergencies; day-to-day work through a separate manager account, so a stolen manager login can be removed from a safe place | channel runs on the owner login (API token too) | not created yet | add a manager account for daily use; keep owner login offline (user decides) |
| Recovery phone/email must be clean (never tied to a struck or demonetised channel); since 1 Jan roles, phones, recovery mails and AdSense count as links between channels | user's own data | same | when D100 channel is made: clean recovery data, no shared roles with risky channels |
| Give helpers the narrowest role (editor-limited: upload, no delete, no revenue; viewer-limited: data without revenue), ideally on an email you created for them | n/a | n/a | none now |
| Before creating a channel: competitor analysis, name, and ~3 days of watch history in the niche before the first upload | done for I&O long ago | not yet | D100: warm the new account in the niche before first upload |

## Branding triangle (Kanal Kimliği)
| Lesson says | I&O now | D100 now | Gap |
|---|---|---|---|
| Banner, profile picture and covers share one palette, one font and fixed text placement; decide the cover style first (from competitors), then derive banner/profile from it | covers: bright photo + huge outlined words (cover_photo.py); banner/profile made earlier, not derived from cover style | not made | check I&O banner/profile against cover palette + font; D100: design cover template first, then banner/profile |
| Inconsistent covers (colours, fonts, text corners changing per video) read as an unplanned channel to viewers and to manual reviewers; strong branding softens the hit from one mistake | cover style changed 3 times (map → oblique → photo) | n/a | freeze one cover system per channel; carry colours into community posts too |

## Settings and upload defaults (Yükleme Varsayılanları)
| Lesson says | I&O now | D100 now | Gap |
|---|---|---|---|
| Country of residence set once, never changed (decides monetisation features) | set | n/a | none |
| New channel: at least 10 channel keywords and per-video tags; reduce them as the channel finds its core audience | tags per video yes; channel keywords unknown | n/a | check channel keywords in Studio (user) |
| "Not made for kids" set as the default so YouTube never flags it itself | set via API per upload | n/a | none |
| Advanced verification done (needed for long videos, thumbnails, links) | done | n/a | none |
| Upload default title pattern + fixed description block (links, playlists) | description written per video | n/a | optional: fixed block via defaults |
| Upload private and leave it ≥3 h before publishing so the checks (ads, copyright) finish | scheduled uploads, usually days ahead | n/a | none (already ≥3 h) |
| Do not pre-schedule a week or a month of videos and leave the channel; YouTube favours channels that are active around their uploads | we scheduled 6 videos ahead to 9 Dec | n/a | **conflict**: when I&O resumes, schedule at most a few days ahead and be active (community post, comments) around each release |
| Category drives which advertisers' ads appear (CPM): pick the one the content really is | check our category id in yt_upload | n/a | verify category = Education or Travel & Events consistently |
| All ad formats on; long videos: a mid-roll every ~2-3 minutes; videos with fewer ad types are recommended less | not monetised yet | n/a | when monetised: mid-rolls every 2-3 min on 15-20 min videos |

## SEO coherence (Anahtar Kelime/SEO, Hakkında, Video Açıklaması, Video Yükleme)
| Lesson says | I&O now | D100 now | Gap |
|---|---|---|---|
| One vocabulary everywhere: channel keywords, About, title, description, tags, cover words, on-screen text and the spoken script all use the same search words; mismatches confuse YouTube about what the channel is | script and title written separately; cover words often not in the title | n/a | `yt-package` lint: cover words + title keyword must appear in the script's first minute and in the description's first line |
| About: first paragraph carries 10-15 of the channel's real keywords in natural sentences; no hashtags; not pasted AI text, rewrite it in your own voice; set once, rarely change | About written once by us | not made | review I&O About against our real topic words (place names, "why nobody lives", maps); D100 About when the channel is made |
| Description opens with the sentence a viewer would type into search, not a summary; then links, playlists, chapters | intro + chapters (our rule) | n/a | make the first line a search query ("Why does almost nobody live in ...?") |
| Chapters on every long video (viewers jump to a section; retention rises there) | yes | planned | none |
| Per-video tags are about that video; channel tags about the channel; reduce both once a core audience exists | yes | n/a | none |
| Comments: ask for opinions/questions inside the video; never "type X below" (spam-filtered) | hook guide: in-content questions | n/a | none (we never seed comments from other accounts, which the teacher admits doing) |
| Upload file name = final title (first metadata YouTube sees) | API sets the title; file is `video.mp4` | upload.py | rename the upload file to the title slug (cheap) |
| Upload 4K when the audience watches on TV (better encode even for 1080p sources) | renders 1080p; TV = 33 % of watch time | 1080p | test a 4K upscale upload on one I&O video |
| Schedule at most 1-3 videos ahead; same time each day is good; be active in Studio around each release | 6 scheduled to 9 Dec | n/a | see settings table: keep the queue short when resuming |

## Covers and titles (Küçük Resim Stratejisi, Başlık, Mastery Başlık/Küçük Resim)
| Lesson says | I&O now | D100 now | Gap |
|---|---|---|---|
| Build the cover style from the niche's best channels (stay in their visual language, do it better), not from taste | covers built from our taste; changed 3 times | Klondike cover TBD | competitor cover study for geography/geopolitics (RealLifeLore, Wendover, Business Basics, William Spaniel, History Matters were the teacher's own example niche) |
| Fixed cover template: same font, size, colour set, text corner; 2-3 words; readable on a phone; nothing in the bottom-right (duration badge) | huge outlined words; position varies | n/a | freeze a template; check bottom-right is empty |
| A returning viewer must recognise the channel from the cover alone; low returning-viewer share means covers/titles don't signal "same channel" | returning viewers 0 % | n/a | **top gap**: consistent cover + title pattern for recognition |
| The first 3-5 s of the video show the cover's scene/colours, and that mood carries to 30 s | hook guide covers words, not visuals | Klondike cold open = closeup | rule: first shot = the cover image (same photo/map, same colours) |
| Title pattern: copy the *structure* that works best in the niche (e.g. "Why ...?"), keep it across videos; every title word must be said in the video; exaggerate but never promise what is not delivered | "Why almost nobody lives..." pattern wins (analysis 2026-11-23) | "I Survived 100 Days in..." pattern | keep one pattern per channel; lint that title words occur in the script |
| Title 60-70 chars, ≥1 search keyword, write 5 options, test with Test & Compare | 1-3 options | 1 | 5 title options per video for the user to pick |
| Faces raise CTR; for a global audience use few or no words on the cover | no faces; big words | stick figure Eli (a face) | test a cover variant with fewer words (Test & Compare) |
| Evergreen channels use calmer, explanatory covers; map covers click well in geopolitics | painted-map covers were rejected 2026-11-19 for photo covers | n/a | worth one Test & Compare: map cover vs photo cover |

## Analytics and activity (Studio, Analytics, Mastery 12 madde, 15 hata)
| Lesson says | I&O now | D100 now | Gap |
|---|---|---|---|
| Returning viewers are the fuel: if your audience doesn't come back YouTube won't show you to new people | 0 % returning | n/a | covers/titles/series coherence (above); community posts |
| Community posts can bring large impressions and the most loyal subscribers; playlists can also be pushed and recommended | none | n/a | community post per release (user decides) |
| Never ask to subscribe in the first 30 s (those subs are removed as spam) | no early ask | n/a | none |
| Use "audience also watches" to find ideas and competitors | not used | n/a | read it in Studio monthly (API has no endpoint) |
| Compare groups of videos (Advanced mode) to see which kind works | yt_analytics per video | n/a | add a group-compare command to yt_analytics.py |
| Aim for ≥35 % of viewers at the end; tease the ending in the first 5 s | hook guide: open loops | Klondike tease | none new |
| On-screen text throughout info videos (muted viewing) | captions on | captions on | none |
| Match competitors' cut rhythm (stopwatch their scene changes) | 5-7 s per picture | dense | none |
| Shorts on a long-form channel hurt it until the long videos have a core audience; keep them on separate channels | I&O posts Shorts; they pull a TR audience | n/a | **stop Shorts on I&O** or move them to a separate channel |
| Judge a long-form channel only after 15-20 videos; don't switch strategy, niche or video length before that | ~15 long videos; style changed often | first video | hold one system for the next 10 uploads |
| Keep video length in a tight band (±1-2 min) set by the niche's most-viewed lengths (teacher's geopolitics example: 18-20 min) | 15-20 min | 15-20 | narrow I&O to ~16-18 min |
| Next video related to the previous one (series coherence) | topics jump between continents | series by design | order I&O topics in related runs |
| Not 100 % AI: show human value (own script edits, editing, branding); otherwise monetisation can be refused | AI voice + AI script, user approves | same | keep the user's own picks visible (opening choice, title pick); consider recording user's voice later |
| Do not stock more than ~5 videos before launch | n/a | D100 one video | none |
| Be active: reply to comments, check Studio every ≤3 days | rare | n/a | weekly comment pass (yt-comment skill) |

## Monetisation, AdSense, music, fair use
- Apply for YPP only at the full 1000 subs + 4000 h (not the 500/3000 early tier): an eligible channel without ads gets
  less reach. Reviewers check first, last, most popular and most-watched videos against the channel theme, plus About and
  branding. When accepted: mid-rolls on every 8+ min video right away.
- AdSense: one per person; a struck or demonetised channel poisons every channel on the same AdSense (since 1 Jan 2026
  even demonetisation spreads). D100 should not share AdSense/roles with risky channels. Create AdSense from inside
  Studio, country = Türkiye, W-8BEN 10/10/0, identity verification (Persona) instead of PIN.
- Music: YouTube Audio Library is safe on YouTube only (not on other platforms); external licences: wait for the claim
  to clear before publishing; check licence length.
- Fair use: transformation with commentary, short clips, never compilations; we use our own pictures, so low risk.

## Competitor analysis method (Rakip Analizi 1-3, Ozillo)
1. Start from a keyword of the niche in a clean profile; keep faceless channels (skip national TV and face channels).
2. Paste competitors' titles into search to find more channels; use the recommendations of their videos too; spread it
   over a week; keep a folder (we: `episodes/<slug>/competitors.md` + a channel list).
3. Length analysis: most-viewed lengths of the competitors → our fixed band.
4. Cover analysis: common colours, text placement, map vs faces; title analysis: common structure.
5. In-video: how they open (big text, first picture), colour grade, voice, logos, on-screen text; read their transcripts.
6. Keep doing it every month; competitors copy each other, so must we.

## Stage 1 summary: proposals for the user (nothing applied yet)
1. **Recognition package for I&O** (fixes 0 % returning viewers): one frozen cover template + one title pattern ("Why ...?"),
   first shot = cover image, topics in related runs, no Shorts on the long channel.
2. **Competitor study for geography explainers** (RealLifeLore, Wendover, Business Basics, History Matters, Geography Now,
   Atlas Pro...): lengths, cover styles, title structures, openings → our template (map cover A/B test included).
3. **SEO coherence lint** in `yt-package`: title keyword + cover words in the script's first minute and in the first
   description line; upload file renamed to the title.
4. **Activity habits**: short schedule queue, community post per release, weekly comment replies (user's call).
5. **D100 channel setup checklist**: clean account + manager role, branding triangle before the first upload, 3 days of
   niche watching, own AdSense later.
