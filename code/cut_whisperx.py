"""WhisperX word timings for cut_audio.py: faster-whisper small.en on the CPU
(int8), then wav2vec2 forced alignment, so every word's start and end comes
from the sound itself instead of whisper's guess. Returns None when WhisperX
is not installed, and cut_audio falls back to whisper.cpp / HyperFrames.
"""
import os
import warnings
from pathlib import Path

MODEL = os.environ.get("WHISPERX_MODEL", "small.en")
# A disfluent prompt keeps it verbatim. Without it, WhisperX drops false starts
# ("at A tier we have a pi-, at A tier this is...") and the cut keeps both.
VERBATIM = "Umm, so, so we- we have a, I mean, at, at the- the thing is- the thing is that, uh, yeah."
_cache = {}


def available() -> bool:
    try:
        import whisperx  # noqa: F401
        return True
    except Exception:
        return False


def _models():
    import whisperx
    if "asr" not in _cache:
        _cache["asr"] = whisperx.load_model(MODEL, "cpu", compute_type="int8",
                                            language="en", vad_method="silero",
                                            asr_options={"initial_prompt": VERBATIM})
        _cache["align"] = whisperx.load_align_model(language_code="en", device="cpu")
    return _cache["asr"], _cache["align"]


HOLE_S = 6.0      # a gap this long inside a take is re-heard on its own
REHEAR_TAIL_S = 15.0  # ...together with this much after it (the whole-file pass can
                      # drop a stretch and smear the next words into it)


def words(wav: Path) -> list:
    """[{text, start, end}] for the whole file, aligned word by word. Long holes
    are transcribed again on their own: on a 2-minute take the whole-file pass
    once dropped the last line and put later words in its place."""
    warnings.filterwarnings("ignore")
    import whisperx
    audio = whisperx.load_audio(str(wav))
    out = _words(audio, 0.0)
    total = len(audio) / 16000
    holes = [(a["end"], b["start"]) for a, b in zip(out, out[1:]) if b["start"] - a["end"] > HOLE_S]
    for a, b in holes:
        hi = min(total, b + REHEAR_TAIL_S)
        lo = _first_voice(audio, a, hi)  # starting on silence makes whisper invent words
        again = _words(audio[int(lo * 16000):int(hi * 16000)], lo)
        before = [w for w in out if lo <= w["start"] < hi]
        if len(again) > len(before):
            out = sorted([w for w in out if not lo <= w["start"] < hi] + again, key=lambda w: w["start"])
    return out


def _first_voice(audio, lo: float, hi: float) -> float:
    """Just before the first loud stretch (0.2 s at 15 dB over the room) in [lo, hi]."""
    import numpy as np
    seg = audio[int(lo * 16000):int(hi * 16000)]
    n = len(seg) // 320
    if n < 10:
        return lo
    db = 20 * np.log10(np.sqrt((seg[:n * 320].reshape(n, 320) ** 2).mean(axis=1)) + 1e-9)
    loud = db > np.percentile(db, 10) + 15
    for i in range(n - 10):
        if loud[i:i + 10].all():
            return max(lo, lo + i * 0.02 - 0.3)
    return lo


def _words(audio, offset: float) -> list:
    import whisperx
    asr, (align_model, meta) = _models()
    segs = asr.transcribe(audio, batch_size=8, language="en")["segments"]
    aligned = whisperx.align(segs, align_model, meta, audio, "cpu",
                             return_char_alignments=False)["segments"]
    out = []
    for seg in aligned:
        for w in seg.get("words", []):
            text = w.get("word", "").strip()
            if not text:
                continue
            if "start" in w and "end" in w:
                out.append({"text": text, "start": round(float(w["start"]) + offset, 3),
                            "end": round(float(w["end"]) + offset, 3)})
            else:  # a number or symbol wav2vec2 cannot place: sit it after the last word
                t = out[-1]["end"] if out else float(seg["start"]) + offset
                out.append({"text": text, "start": round(t, 3), "end": round(t + 0.2, 3)})
    return out
