"""Sound helpers for cut_raw.py: probe, silences, word timings, render.

Whisper's word times drift by up to a second over a long file and stretch into
silence, so the file is cut at its real pauses into pieces under 14 s and each
piece is transcribed on its own, then every word is pulled out of any silence.
"""
import difflib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np

import cut_whisperx

RATE = 16000
FRAME_S = 0.01
PIECE_S = 14.0         # longest piece whisper hears at once
SPLIT_PAUSE_S = 0.2
MODEL = Path.home() / ".cache/hyperframes/whisper/models/ggml-small.en.bin"
# A disfluent prompt keeps whisper verbatim: without it, it quietly drops false
# starts ("we have a pi-, at A tier") and the cut keeps both.
VERBATIM = "Umm, so, so we- we have a, I mean, at, at the- the thing is- the thing is that, uh, yeah."


def run(cmd: list, **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def probe(path: Path) -> dict:
    info = json.loads(run(["ffprobe", "-v", "error", "-show_entries",
                           "format=duration:stream=codec_type,r_frame_rate",
                           "-of", "json", str(path)]).stdout)
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    num, den = (int(x) for x in video["r_frame_rate"].split("/"))
    return {"duration": float(info["format"]["duration"]), "fps": num / den}


def extract_wav(src: Path, wav: Path) -> np.ndarray:
    run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vn", "-ac", "1",
         "-ar", str(RATE), "-c:a", "pcm_s16le", str(wav)])
    data = wav.read_bytes()[44:]
    return np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768


def silence_threshold(samples: np.ndarray) -> float:
    """Room noise floor (10th percentile of 10 ms loudness) plus 10 dB."""
    f = int(RATE * FRAME_S)
    n = len(samples) // f
    rms = np.sqrt((samples[: n * f].reshape(n, f) ** 2).mean(axis=1)) + 1e-9
    floor = float(np.percentile(20 * np.log10(rms), 10))
    return round(min(-35.0, max(-60.0, floor + 10.0)), 1)


def silences(wav: Path, threshold_db: float, min_s: float = 0.12) -> list:
    """[[start, end], ...] from ffmpeg silencedetect."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af",
                          f"silencedetect=noise={threshold_db}dB:d={min_s}",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    out, start = [], None
    for line in err.splitlines():
        if "silence_start:" in line:
            start = float(line.split("silence_start:")[1].split()[0])
        elif "silence_end:" in line and start is not None:
            end = float(line.split("silence_end:")[1].split()[0])
            out.append([round(max(0.0, start), 3), round(end, 3)])
            start = None
    return out


def frame_db(samples: np.ndarray) -> np.ndarray:
    """Loudness per 10 ms frame, smoothed over 50 ms."""
    f = int(RATE * FRAME_S)
    n = len(samples) // f
    rms = np.sqrt((samples[: n * f].reshape(n, f) ** 2).mean(axis=1)) + 1e-9
    return np.convolve(20 * np.log10(rms), np.ones(5) / 5, mode="same")


def split_long(a: float, b: float, db: np.ndarray) -> list:
    """Whisper drifts inside long unbroken speech, so any span over PIECE_S is
    split at its quietest moment (between two words), again and again."""
    if b - a <= PIECE_S:
        return [(a, b)]
    lo, hi = int((a + (b - a) * 0.25) / FRAME_S), int((a + (b - a) * 0.75) / FRAME_S)
    cut = (lo + int(np.argmin(db[lo:hi]))) * FRAME_S
    return split_long(a, cut, db) + split_long(cut, b, db)


def pieces(gaps: list, total: float, db: np.ndarray) -> list:
    """Speech spans split at every pause of SPLIT_PAUSE_S, none over PIECE_S."""
    speech, cur = [], 0.0
    for s, e in gaps:
        if e - s >= SPLIT_PAUSE_S:
            if s > cur:
                speech.append([cur, s])
            cur = e
    if total > cur:
        speech.append([cur, total])
    out = [p for a, b in speech for p in split_long(a, b, db)]
    return [(a, b) for a, b in out if b - a >= 0.25]


def spoken(words: list) -> list:
    """Drops whisper's sound labels ('[clears throat]', '*chuckles*', '(laughs)'),
    which -ml 1 splits across several words."""
    out, inside = [], None
    pairs = {"[": "]", "(": ")", "*": "*"}
    for w in words:
        t = w["text"]
        if inside is None and t[:1] in pairs:
            inside = pairs[t[0]]
            t = t[1:]
        if inside is not None:
            if t.endswith(inside):
                inside = None
            continue
        if t.endswith(("]", ")", "*")):  # its opener fell in the piece before
            continue
        out.append(w)
    return out


def _whisper_cli(files: list, prompt: str) -> list:
    cmd = ["whisper-cli", "-m", str(MODEL), "-ml", "1", "-sow", "-oj", "-t", "8", "-np"]
    if prompt:
        cmd += ["--prompt", prompt]
    for f in files:
        cmd += ["-f", str(f)]
    run(cmd)
    out = []
    for f in files:
        js = Path(f"{f}.json")
        data = json.loads(js.read_text(errors="replace"))
        out.append(spoken([{"text": s["text"].strip(), "start": s["offsets"]["from"] / 1000,
                            "end": s["offsets"]["to"] / 1000}
                           for s in data.get("transcription", []) if s["text"].strip()]))
        js.unlink()
    return out


def _agree(a: list, b: list) -> float:
    """Share of words the plain and verbatim transcripts have in common."""
    key = lambda ws: [re.sub(r"[^a-z0-9]", "", w["text"].lower()) for w in ws]
    plain, verb = key(a), key(b)
    if not plain and not verb:
        return 1.0
    sm = difflib.SequenceMatcher(a=plain, b=verb, autojunk=False)
    return sum(m.size for m in sm.get_matching_blocks()) / max(len(plain), len(verb))


def _whisper_pieces(files: list) -> list:
    """Transcribe each piece wav; returns [[{text,start,end}...] per piece].
    Each piece is heard twice: plain, and with the verbatim prompt (keeps false
    starts). The prompt sometimes makes whisper invent a sign-off ('I hope you
    enjoyed this video'), so a verbatim piece that disagrees with the plain one
    loses."""
    if shutil.which("whisper-cli") and MODEL.exists():
        plain = _whisper_cli(files, "")
        verbatim = _whisper_cli(files, VERBATIM)
        return [v if _agree(p, v) >= 0.6 else p for p, v in zip(plain, verbatim)]
    out = []  # fallback: the HyperFrames CLI, one piece at a time
    for f in files:
        d = f.parent / f"{f.stem}.hf"
        d.mkdir(exist_ok=True)
        run(["npx", "hyperframes", "transcribe", str(f), "--model", "small.en",
             "--engine", "whisper", "-d", str(d)], env={**os.environ})
        out.append(json.loads((d / "transcript.json").read_text()))
    return out


def engine() -> str:
    """'whisperx' when it is installed (word times aligned to the sound), else 'whisper'."""
    return "whisperx" if cut_whisperx.available() and not os.environ.get("NO_WHISPERX") else "whisper"


def transcribe(src: Path, work: Path) -> tuple:
    """Returns (words, silences, threshold) for src, with drift-free timings.
    WhisperX first (forced alignment, whole file at once); whisper in short
    pieces as the fallback."""
    work.mkdir(parents=True, exist_ok=True)
    wav = work / "audio.wav"
    samples = extract_wav(src, wav)
    thr = silence_threshold(samples)
    gaps = silences(wav, thr)
    if engine() == "whisperx":
        return pull_out_of_silence(dedupe(cut_whisperx.words(wav)), gaps), gaps, thr
    spans = pieces(gaps, len(samples) / RATE, frame_db(samples))
    files, offsets = [], []
    for i, (a, b) in enumerate(spans):
        lo, hi = max(0, int((a - 0.15) * RATE)), min(len(samples), int((b + 0.15) * RATE))
        f = work / f"piece{i:03d}.wav"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{lo / RATE:.3f}", "-t",
             f"{(hi - lo) / RATE:.3f}", "-i", str(wav), "-c:a", "pcm_s16le", str(f)])
        files.append(f)
        offsets.append(lo / RATE)
    words = []
    for off, piece in zip(offsets, _whisper_pieces(files)):
        for w in piece:
            words.append({"text": w["text"], "start": round(off + w["start"], 3),
                          "end": round(off + w["end"], 3)})
    for f in files:
        f.unlink(missing_ok=True)
    return pull_out_of_silence(dedupe(words), gaps), gaps, thr


def dedupe(words: list) -> list:
    """Pieces overlap by a few hundred ms, so a word on the seam can be heard
    twice: drop the second copy when it starts before the first one ends."""
    out = []
    for w in words:
        key = re.sub(r"[^a-z0-9]", "", w["text"].lower())
        dup = any(re.sub(r"[^a-z0-9]", "", p["text"].lower()) == key and w["start"] < p["end"] + 0.05
                  for p in out[-3:])
        if not dup:
            out.append(w)
    return out


def pull_out_of_silence(words: list, gaps: list) -> list:
    """Whisper stretches words into the pause beside them: trim them back."""
    out = []
    for w in words:
        s, e = w["start"], w["end"]
        for g0, g1 in gaps:
            if g1 - g0 < 0.2:
                continue
            if s < g0 < e and e - g0 > 0.05:
                e = max(s + 0.05, g0 + 0.03)
            if s < g1 < e and g1 - s > 0.05:
                s = min(e - 0.05, g1 - 0.03)
        out.append({**w, "start": round(s, 3), "end": round(e, 3)})
    return out


def render(src: Path, ranges: list, out: Path, work: Path, lufs: float, xfade: float) -> None:
    """Join ranges with tiny audio crossfades (no clicks), level to `lufs`."""
    half = xfade / 2
    n = len(ranges)
    parts, chain = [], []
    for i, (a, b) in enumerate(ranges):
        a2 = a - (half if i > 0 else 0)
        b2 = b + (half if i < n - 1 else 0)
        parts.append(f"[0:a]atrim=start={a2:.4f}:end={b2:.4f},asetpts=PTS-STARTPTS[a{i}]")
    last = "a0"
    for i in range(1, n):
        chain.append(f"[{last}][a{i}]acrossfade=d={xfade:.4f}:c1=tri:c2=tri[x{i}]")
        last = f"x{i}"
    graph = ";".join(parts + chain)
    raw_wav = work / "cut_raw.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-filter_complex", graph,
         "-map", f"[{last}]", "-ar", "48000", "-c:a", "pcm_s24le", str(raw_wav)])
    stats = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(raw_wav), "-af",
                            f"loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json",
                            "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(stats[stats.rindex("{"):stats.rindex("}") + 1])
    norm = (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={m['input_i']}:"
            f"measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
            f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    vparts = [f"[0:v]trim=start={a:.4f}:end={b:.4f},setpts=PTS-STARTPTS[v{i}]"
              for i, (a, b) in enumerate(ranges)]
    vgraph = ";".join(vparts) + ";" + "".join(f"[v{i}]" for i in range(n)) + \
        f"concat=n={n}:v=1:a=0[v];[1:a]{norm},aresample=48000[a]"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-i", str(raw_wav),
         "-filter_complex", vgraph, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])
    raw_wav.unlink(missing_ok=True)


def loudness(path: Path) -> float:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                          "loudnorm=print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(json.loads(err[err.rindex("{"):err.rindex("}") + 1])["input_i"])
