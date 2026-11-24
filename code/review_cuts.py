#!/usr/bin/env python3
"""Have Gemini listen to every join in the cut and judge it.

usage: .venv/bin/python code/review_cuts.py [projects/chain]

For each join in cut.mp4: export 3 s of sound around it (1.5 s each side) and
ask Gemini Flash: clean, clipped word, double word, or audible jump? A join
that fails is nudged with the edge logic in code/cut_edges.py (to the next real
silence or loudness dip, outward for a clipped word, inward for a double word
or leftover), the cut is rendered again, and that join is reviewed once more.
Writes <project>/review.json. Reads GEMINI_API_KEY from the environment or the
.env file named by GEMINI_ENV (default: the business .env). Audio only, about
100 tokens a clip: a full review costs well under one cent.
"""
import base64
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cut_audio  # noqa: E402
import cut_edges  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
# gemini-2.5-flash is closed to new keys; the API points new users to 3.8 Flash.
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
ENV = Path(os.environ.get("GEMINI_ENV", Path.home() / "Documents/Personal Workspace/Jono Catliff Business/.env"))
SIDE_S = 1.5
# USD per million tokens, a deliberately high estimate for a Flash model
# (audio in, text in, text and thinking out), so the reported cost is a ceiling
PRICE = {"audio": 2.00, "text": 1.00, "out": 6.00}
VERDICTS = ("clean", "clipped word", "double word", "audible jump")

PROMPT = """You are checking one edit in a talking-head video. This clip is 3 seconds of sound.
At exactly 1.5 s two pieces of the recording were joined (everything between them was cut out).
Words expected just before the join: "{before}"
Words expected just after the join: "{after}"
Listen to the join only. Judge it as one of:
- "clean": sounds like natural speech, no word cut off, nothing said twice
- "clipped word": a word right at the join is cut off (missing its start or its end)
- "double word": a word or phrase is said twice across the join, or a stray extra word leaks in
- "audible jump": a click, pop, breath fragment or sudden change in room sound at the join
A normal short pause between sentences is clean. Reply with JSON only:
{{"verdict": "...", "side": "before" or "after" or "none", "time": seconds into the clip, "note": "max 12 words"}}"""


def api_key() -> str:
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key and ENV.exists():
        for line in ENV.read_text().splitlines():
            if line.startswith("GEMINI_API_KEY="):
                key = line.split("=", 1)[1].strip().strip("'\"")
    if not key:
        sys.exit("GEMINI_API_KEY not found")
    return key


def clip(cut: Path, at: float, dst: Path) -> bytes:
    start = max(0.0, at - SIDE_S)
    cut_audio.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{2 * SIDE_S:.3f}",
                   "-i", str(cut), "-vn", "-ac", "1", "-ar", "16000", "-b:a", "48k", str(dst)])
    data = dst.read_bytes()
    dst.unlink()
    return data


def ask(key: str, audio: bytes, before: str, after: str) -> tuple:
    body = {"contents": [{"parts": [
        {"inline_data": {"mime_type": "audio/mp3", "data": base64.b64encode(audio).decode()}},
        {"text": PROMPT.format(before=before, after=after)}]}],
        "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
        data=json.dumps(body).encode(), headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.loads(r.read() or b"{}")
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            break
        except (urllib.error.HTTPError, KeyError, IndexError, json.JSONDecodeError) as err:
            if attempt == 2:
                raise RuntimeError(f"Gemini gave no answer: {err}") from err
            time.sleep(3 * (attempt + 1))
    verdict = json.loads(text[text.find("{"):text.rfind("}") + 1])
    if verdict.get("verdict") not in VERDICTS:
        verdict["verdict"] = "audible jump"
    return verdict, data.get("usageMetadata", {})


def cost(usage: dict) -> float:
    audio = sum(d.get("tokenCount", 0) for d in usage.get("promptTokensDetails", [])
                if d.get("modality") == "AUDIO")
    text = usage.get("promptTokenCount", 0) - audio
    out = usage.get("candidatesTokenCount", 0) + usage.get("thoughtsTokenCount", 0)
    return (audio * PRICE["audio"] + text * PRICE["text"] + out * PRICE["out"]) / 1e6


def joins(kept: list) -> list:
    """Cut-time position of each join and the words either side."""
    out, t = [], 0.0
    for i in range(len(kept) - 1):
        t += kept[i]["end"] - kept[i]["start"]
        out.append({"join": i + 1, "cut_time": round(t, 3), "raw_out": kept[i]["end"],
                    "raw_in": kept[i + 1]["start"],
                    "before": " ".join(kept[i]["text"].split()[-6:]),
                    "after": " ".join(kept[i + 1]["text"].split()[:6])})
    return out


def nudge(kept: list, j: int, verdict: dict, work: Path, air: float) -> bool:
    """Move one side of join j to the next silence or dip, via cut_edges."""
    words = json.loads((work / "words.json").read_text())
    gaps, dips = words["silences"], words["dips"]
    side = verdict.get("side")
    side = side if side in ("before", "after") else "after"
    k = j - 1 if side == "before" else j          # which kept range moves
    kind = "end" if side == "before" else "start"
    a, b = kept[k]["start"], kept[k]["end"]
    t = b if kind == "end" else a
    lo = kept[k - 1]["end"] if kind == "start" and k > 0 else a
    hi = kept[k + 1]["start"] if kind == "end" and k + 1 < len(kept) else b
    edge = cut_edges._edge(kind, gaps, dips, t, min(lo, t) if kind == "start" else a,
                           max(hi, t) if kind == "end" else b, air, t)
    edge.pos = min(range(len(edge.cands)), key=lambda i: abs(edge.cands[i] - t))
    clipped = verdict["verdict"] == "clipped word"
    later = (kind == "end") == clipped                # clipped opens up, double closes in
    inside = [w for w in words["words"] if a <= (w["start"] + w["end"]) / 2 < b]
    # never move an edge into a kept word: an end stays after the last word, a start before the first
    safe = (lambda x: x >= inside[-1]["end"] + 0.03) if kind == "end" else (lambda x: x <= inside[0]["start"] - 0.03)
    while True:
        if not edge.move(later) or abs(edge.time - t) < 0.01:
            return False
        if not inside or safe(edge.time):
            break
    kept[k] = {**kept[k], kind: round(edge.time, 4)}
    kept[k]["length"] = round(kept[k]["end"] - kept[k]["start"], 2)
    return True


def main() -> None:
    project = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "projects" / "chain").resolve()
    cuts_path = project / "cuts.json"
    cuts = json.loads(cuts_path.read_text())
    work = project / ".work"
    key, cut = api_key(), project / "cut.mp4"
    kept = [dict(k) for k in cuts["kept"]]
    spent, results = 0.0, []
    for jn in joins(kept):
        verdict, usage = ask(key, clip(cut, jn["cut_time"], work / f"join{jn['join']}.mp3"),
                             jn["before"], jn["after"])
        spent += cost(usage)
        print(f"join {jn['join']} at {jn['cut_time']:.2f} s: {verdict['verdict']} - {verdict.get('note', '')}")
        results.append({**jn, "first": verdict, "status": "clean" if verdict["verdict"] == "clean" else "failed"})
    failed = [r for r in results if r["status"] == "failed"]
    nudged = [r for r in failed if nudge(kept, r["join"], r["first"], work, cuts["settings"]["air"])]
    if nudged:
        print(f"nudging {len(nudged)} join(s) and rendering again...")
        cut_audio.render(Path(cuts["source"]), [[k["start"], k["end"]] for k in kept],
                         cut, work, cuts["settings"]["lufs"], cuts["settings"]["crossfade"])
        positions = {jn["join"]: jn for jn in joins(kept)}
        for r in nudged:
            jn = positions[r["join"]]
            verdict, usage = ask(key, clip(cut, jn["cut_time"], work / f"join{r['join']}b.mp3"),
                                 jn["before"], jn["after"])
            spent += cost(usage)
            r.update({"cut_time": jn["cut_time"], "raw_out": jn["raw_out"], "raw_in": jn["raw_in"],
                      "second": verdict, "status": "fixed" if verdict["verdict"] == "clean" else "flagged"})
            print(f"join {r['join']} after nudge: {verdict['verdict']} - {verdict.get('note', '')}")
        cuts["kept"] = kept
        cuts["cut_length"] = round(sum(k["end"] - k["start"] for k in kept), 2)
        cuts["cut_file_length"] = round(cut_audio.probe(cut)["duration"], 2)
        cuts_path.write_text(json.dumps(cuts, indent=1))
    for r in failed:
        if r not in nudged:
            r["status"] = "flagged"   # no candidate left to move to: a person should listen
    review = {"model": MODEL, "clip_seconds": 2 * SIDE_S, "joins": results,
              "clean": sum(r["status"] == "clean" for r in results),
              "fixed": sum(r["status"] == "fixed" for r in results),
              "flagged": sum(r["status"] == "flagged" for r in results),
              "cost_usd": round(spent, 5)}
    (project / "review.json").write_text(json.dumps(review, indent=1))
    print(f"{review['clean']} clean, {review['fixed']} fixed, {review['flagged']} flagged. "
          f"Gemini cost about ${spent:.4f}. {project / 'review.json'}")


if __name__ == "__main__":
    main()
