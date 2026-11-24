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


def words(wav: Path) -> list:
    """[{text, start, end}] for the whole file, aligned word by word."""
    warnings.filterwarnings("ignore")
    import whisperx
    asr, (align_model, meta) = _models()
    audio = whisperx.load_audio(str(wav))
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
                out.append({"text": text, "start": round(float(w["start"]), 3),
                            "end": round(float(w["end"]), 3)})
            else:  # a number or symbol wav2vec2 cannot place: sit it after the last word
                t = out[-1]["end"] if out else float(seg["start"])
                out.append({"text": text, "start": round(t, 3), "end": round(t + 0.2, 3)})
    return out
