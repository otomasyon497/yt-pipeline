"""ffmpeg helpers: normalise stock clips and mix the final audio."""
import json
import subprocess
from pathlib import Path

from config import FPS, HEIGHT, WIDTH


def run(cmd: list) -> None:
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg failed ({r.returncode}):\n{r.stderr[-1500:]}")


FRAMED_BELOW = 1.55  # width / height: a narrower film (4:3, the old films) is shown whole in a frame, never cropped to 16:9


def own_drawing(film: str | None) -> bool:
    """A film drawn by us (tools/pop_film.py, slab_film.py: its plan lies in films/<name>.json): a moving map, picture or
    number, not footage."""
    if not (film or "").startswith("repo:"):
        return False
    clip = Path(__file__).resolve().parent.parent / film[5:]
    return (clip.parent.parent / "films" / f"{clip.stem}.json").exists()


def film_size(src: Path, crop=None) -> tuple[int, int] | None:
    """(width, height) of a film that is shown whole in a frame, or None when it fills the screen."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,sample_aspect_ratio",
                        "-of", "json", str(src)], capture_output=True, text=True)
    s = (json.loads(r.stdout or "{}").get("streams") or [None])[0]
    if not s:
        raise RuntimeError(f"no picture in {src}: {r.stderr[-300:]}")
    n, d = (int(x) for x in (s.get("sample_aspect_ratio") or "1:1").split(":"))
    aspect = s["width"] * (n / d if n and d else 1) / s["height"]
    if crop:
        aspect *= (crop[2] - crop[0]) / (crop[3] - crop[1])
    return (2 * round(HEIGHT * aspect / 2), HEIGHT) if aspect < FRAMED_BELOW else None


def film_rim(src: Path, start: float, seconds: float) -> tuple[float, float, float, float]:
    """The part of an old film inside its scan's black rim, as a crop (left, top, right, bottom): rows and columns at the edges that
    stay black all through the shot, and one percent more (soft or unsteady edges)."""
    import numpy as np
    w, h = 240, 180
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{start:.3f}", "-t", f"{max(seconds, 1):.3f}", "-i", str(src), "-vf",
                        f"fps=2,scale={w}:{h},format=gray", "-f", "rawvideo", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8)
    if len(a) < w * h:
        return 0.0, 0.0, 1.0, 1.0
    top = a[:len(a) // (w * h) * w * h].reshape(-1, h, w).max(0).astype(float)  # the brightest each pixel ever gets
    dark = lambda line: np.percentile(line, 80) < 40  # noqa: E731

    def edge(lines, limit) -> int:
        n = 0
        while n < limit and dark(lines[n]):
            n += 1
        return n

    cols, rows = top.T, top
    l, r_ = edge(cols, w // 12) / w + 0.01, 1 - edge(cols[::-1], w // 12) / w - 0.01
    t, b = edge(rows, h // 12) / h + 0.01, 1 - edge(rows[::-1], h // 12) / h - 0.01
    return l, t, r_, b


def film_backdrop(clip: Path, dst: Path, seconds: float) -> None:
    """The dark, blurred picture behind a framed film: a still from the middle of its own clip (as behind framed photos)."""
    from PIL import Image, ImageEnhance, ImageFilter
    still = dst.with_suffix(".png")
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{seconds / 2:.3f}", "-i", clip, "-frames:v", "1", "-vf",
         "scale=480:270:force_original_aspect_ratio=increase,crop=480:270", still])
    with Image.open(still) as im:
        soft = im.convert("RGB").filter(ImageFilter.GaussianBlur(14))
    ImageEnhance.Brightness(soft).enhance(0.45).resize((WIDTH, HEIGHT), Image.BICUBIC).save(dst, "JPEG", quality=85)
    still.unlink()


def normalize_clip(src: Path, dst: Path, seconds: float, start: float = 0.0, crop=None, size=None) -> None:
    """Trim/loop `src` to exactly `seconds` (from `start` s in), cover-crop to 1920x1080 at project fps, strip audio.

    crop: (left, top, right, bottom) shares of the source frame to keep first (e.g. to leave out a burned-in logo).
    size: a framed film's own size (film_size): scaled to it whole, nothing cut off.
    Looping (-stream_loop) is only exercised when the clip is shorter than the scene.
    """
    dst.parent.mkdir(parents=True, exist_ok=True)
    pre = ""
    if crop:
        l, t, r, b = crop
        pre = f"crop=iw*{r - l:.4f}:ih*{b - t:.4f}:iw*{l:.4f}:ih*{t:.4f},"
    fit = (f"scale={size[0]}:{size[1]}:flags=lanczos" if size
           else f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,crop={WIDTH}:{HEIGHT}")
    vf = f"{pre}{fit},fps={FPS},setsar=1"
    seek = ["-ss", f"{start:.3f}"] if start > 0 else []
    run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", *seek, "-i", src, "-t", f"{seconds:.3f}",
         "-vf", vf, "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", "-pix_fmt", "yuv420p", dst])


def loudness(wav: Path) -> float:
    """Integrated loudness (LUFS) of a file, via ffmpeg's loudnorm analysis."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "loudnorm=print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("loudness analysis failed:\n" + r.stderr[-800:])
    return float(json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])["input_i"])


def mix_audio(narration_wav: Path, music: Path | None, total_sec: float, out_m4a: Path, sfx_wav: Path | None = None,
              target_lufs: float = -14.0, music_gain_db: float = -6.9, music_fade: float = 2.0) -> None:
    """Narration (+ optional music ducked under it, + optional sound effects), fade-out, then one constant gain
    to about -14 LUFS with a -1.5 dBFS limiter (true peak about -1 dBTP after AAC; it was -0.6 at -1 dBFS,
    Texas 2026-12-07). (Single-pass dynamic loudnorm pumped quiet passages up, so
    effects on silent chapter cards ended up louder than the voice.)

    Input order: 0 = narration, 1 = sfx (if any), then music (looped). Effects are not ducked: they are
    short and placed on visual events, at a fixed level under the voice (see sfx.py). `music_gain_db` sets the
    bed before ducking (run.py derives it from measured loudness; the default matches the old fixed 0.9 x 0.5).
    """
    fade = f"afade=t=out:st={max(total_sec - 2.5, 0):.2f}:d=2.5"
    inputs = ["-i", narration_wav]
    # Everything as stereo so a stereo music bed is not folded down to the mono voice's layout by amix.
    parts = ["[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0[n0]"]
    voice = "[n0]"
    if sfx_wav is not None:
        inputs += ["-i", sfx_wav]
        stereo_fx = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                                        "stream=channels", "-of", "csv=p=0", str(sfx_wav)],
                                       capture_output=True, text=True).stdout.strip() or 1) == 2
        parts.append("[1:a]aresample=48000" + ("" if stereo_fx else ",pan=stereo|c0=c0|c1=c0") + "[fx]")
    if music is not None:
        m = 2 if sfx_wav is not None else 1
        inputs += ["-stream_loop", "-1", "-i", music]
        parts += [
            f"[{m}:a]aresample=48000,volume={music_gain_db:.2f}dB,afade=t=in:d={music_fade:g}[m0]",
            "[n0]asplit=2[n][sc]",
            "[m0][sc]sidechaincompress=threshold=0.02:ratio=10:attack=30:release=600[mv]",
        ]
        voice = "[n]"
    beds = ([voice] + (["[fx]"] if sfx_wav is not None else []) + (["[mv]"] if music is not None else []))
    if len(beds) > 1:
        parts.append(f"{''.join(beds)}amix=inputs={len(beds)}:duration=first:dropout_transition=0:normalize=0[mx]")
        parts.append(f"[mx]{fade}[out]")
    else:
        parts.append(f"{voice}{fade}[out]")
    raw = out_m4a.with_name(out_m4a.stem + "_raw.wav")
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(parts), "-map", "[out]",
         "-t", f"{total_sec:.3f}", "-ar", 48000, "-c:a", "pcm_s16le", raw])
    gain = target_lufs - loudness(raw)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.841:level=false",
         "-ar", 48000, "-c:a", "aac", "-b:a", "192k", out_m4a])
    raw.unlink()
    print(f"  audio: {gain:+.1f} dB to {target_lufs} LUFS (linear gain + -1.5 dBFS limiter)")


def mux(video: Path, audio: Path, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", audio, "-map", "0:v:0", "-map", "1:a:0",
         "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", out])
