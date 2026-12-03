# Training panel: course map (2026-12-03)

The user's own course panel (Serkan Turanlı, Teachable; the user signs in, Claude only reads, never clicks
"Complete and Continue"). Lessons are videos on Teachable's own player, with no captions, no transcript and no
attachments on the video lessons; text lessons (prompt guides, files) are readable. Course text is never copied into the
repo: only our own rules, with the lesson name as the source.

Marks: **A** = Ink & Orbit, **D** = Day 100 History, **both**; done = the user has completed it on the panel.
Order = what to study first for our two channels.

## Priority 1: packaging and the first minute (our weakest point, CTR 1.5 %)
| Course / lesson | For | Panel |
|---|---|---|
| Beyaz Sayfa: Küçük Resim Stratejisi (13:26) | both | |
| Beyaz Sayfa: Stratejik Başlık Oluşturma (9:35) | both | |
| Mastery: Etkili Başlık Yazımı (2:00), Küçük Resim Oluşturma (2:44) | both | done |
| Mastery: AI Thumbnail Analizi (Ozillo, 9:18), Thumbnail Önizleme (2:40) | both | |
| Shorts: İzlenme ve CTR Artırma Stratejileri (17:09) | both (Shorts) | |
| Metin Yazarlığı: SEO Uyumlu Video Metni (15:02), CTA (20:10) | both | done |
| Niş Sırları: SIFIR İzlenme Problemi (22:44) | both | |
| Niş Sırları: Video Süresi Optimizasyonu (11:30) | both | |

## Priority 2: the channel as a brand, returning viewers
| Course / lesson | For | Panel |
|---|---|---|
| Niş Sırları: Kanal ve Niş Markalama (31:06), Niş Daraltma (30:47) | both | |
| Beyaz Sayfa: Kanal SEO (8:19), Hakkında (6:29), Açıklama (6:02), Analytics okuma (13:45) | both | |
| Mastery: Kaçınmanız Gereken 15 Hata (7:45), Yükselişteyken Yapılmaması Gerekenler (2:33) | both | partly done |
| Mastery: Manuel Rakip Analizi (7:42 + 6:15 + 36:11) | both | done |
| Mastery: Ozillo Studio (12 lessons; competitor and niche tools) | both | 1/12 |

## Priority 3: Day 100 History (story / animation channel)
| Course / lesson | For | Panel |
|---|---|---|
| Niş Sırları: Favori Niş 7 Animasyon Kanalı (36:35), Favori Niş 8 Hikaye Kanalı (35:50) | D | |
| Metin Yazarlığı: Claude ile Kanal Analizi + Hikaye Üretim Sistemi (21:06), Sıfırdan Hikaye (12:07) | D | |
| Mastery live: Hikaye Özel (95:43), Animasyon Kanalı (54:56) | D | |

## Priority 4: Shorts and money (later)
Shorts course (16 lessons: niche, script/edit, upload rhythm, 10K-30K barrier, content-abuse policy, RPM);
Mastery money section (CPM, products, sponsors; the monetization-appeal lesson only if ever needed).

## Not for us, or only with care
- Rewriting rivals' scripts ("takla attırma" lessons and prompts): against our rule that every script is original and
  fact-checked, and close to YouTube's reused-content policy. Rival analysis is fine; copying their text is not.
- Automation/Boost between channels and communities: views or subscribers exchanged between channels count as fake
  engagement under YouTube policy; skip, so neither channel is put at risk.
- VPN/VDS, cleaning up after channels closed by spam strikes, CapCut/Premiere/Photoshop editing (our videos are built
  by code), live-stream setup.

## How we work through it
The user watches a lesson (or plays it while Claude cannot listen) and writes 3-5 lines of what it says. Claude turns
that into a gap table ("lesson says / we do / missing", per channel) in docs/course-notes/<lesson>.md and proposes
concrete changes to the guides, tools and skills; the user approves each change. Text lessons Claude reads directly
in the user's signed-in Chrome.

## Study order (approved by the user 2026-12-03)
~150 video lessons, ~53 h at 1x (live streams ~33 h); text lessons are read from the page, not recorded.
1. Foundations + packaging (~5 h): Beyaz Sayfa (all); Mastery "Kanalınızı Şampiyonlar Ligine Taşıyın" (8); Mastery Rakip Analizi (3).
2. Niche + audience (~6.5 h): Niş Sırları (all); YouTube'da Metin Yazarlığı (all).
3. Tools + income (~5 h): Mastery Ozillo (12), Yapay Zeka (3), Para Kazanma (8); Shorts course (all).
4. Live streams (~33 h): 21 Mastery lives, shortest and success stories first.
5. Last: CapCut/Premiere/Photoshop editing, Otomasyon/Boost, VPN, live-stream setup.
After each stage: per-lesson notes (our words), a stage summary and proposed changes for both channels; nothing applied without the user.

Capture (C:/Users/MONSTER/.course-notes): Chrome opened from the desktop shortcut "Chrome (ders kaydı)"
(--disable-features=CalculateNativeWinOcclusion); per lesson: open by URL, JS-focus the player.hotmart.com iframe,
k = play/pause, Left arrow = rewind (j, l, m, 0, Home do nothing), f = fullscreen on/off; check 00:00 + sound on;
record.py (WASAPI loopback + Windows Graphics Capture of the Chrome window, restores Chrome if minimised), verify.py,
process.py (Whisper large-v3-turbo on the RTX 2050, crops the video area). Windows can stay muted: the capture is pre-volume.
