#!/usr/bin/env python3
"""Cut a raw talking-head take by itself, from the sound wave and the transcript.

usage: .venv/bin/python code/cut_raw.py <raw video> [--out DIR] [--compare clips.json --compare-offset S]

1. Transcribe with word timings: WhisperX (small.en + forced alignment) when installed,
   else whisper small.en piece by piece so times don't drift. NO_WHISPERX=1 forces whisper.
2. Find every silence with ffmpeg silencedetect (threshold = room noise + 10 dB).
3. Pick the words to keep (code/cut_takes.py): last take of every line, no false
   starts, stutters, fumbles, or stray words before the start or after the end.
4. Snap every cut to a real silence, shrink pauses over --max-pause to --air.
5. Render cut.mp4: tiny audio crossfade at every join (no clicks), -14 LUFS.
6. Re-transcribe the render and check no word was clipped or doubled.
Writes <out>/cut.mp4 and <out>/cuts.json (kept ranges, why each removed range went).
"""
import argparse
import difflib
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import cut_audio  # noqa: E402
import cut_edges  # noqa: E402
import cut_takes  # noqa: E402

XFADE_S = 0.012     # audio crossfade at each join
MAX_ROUNDS = 5      # render, check, move failing cuts, again
VOICE_DB = 8.0      # a kept piece must peak this far above room noise


def load_words(src: Path, work: Path) -> tuple:
    cache = work / "words.json"
    stamp = f"{src.stat().st_size}:{int(src.stat().st_mtime)}"
    if cache.exists():
        saved = json.loads(cache.read_text())
        if saved.get("stamp") == stamp and saved.get("engine") == cut_audio.engine():
            if "dips" in saved:
                return saved["words"], saved["silences"], saved["dips"], saved["threshold"]
    words, gaps, thr = cut_audio.transcribe(src, work)
    dips = cut_audio.silences(work / "audio.wav", thr + 5, 0.04)
    cache.write_text(json.dumps({"stamp": stamp, "engine": cut_audio.engine(), "words": words, "silences": gaps,
                                 "dips": dips, "threshold": thr}))
    return words, gaps, dips, thr


def runs(keep: list) -> list:
    """[(first, last), ...] word indexes of each stretch of kept words."""
    out, start = [], None
    for i, k in enumerate(keep + [False]):
        if k and start is None:
            start = i
        elif not k and start is not None:
            out.append((start, i - 1))
            start = None
    return out


def shrink_pauses(ranges: list, gaps: list, max_pause: float, air: float) -> tuple:
    out, removed = [], []
    for a, b in ranges:
        cur = a
        for g0, g1 in gaps:
            if g0 > cur + 0.01 and g1 < b - 0.01 and g1 - g0 > max_pause:
                out.append([cur, g0 + air / 2])
                removed.append([g0 + air / 2, g1 - air / 2])
                cur = g1 - air / 2
        out.append([cur, b])
    return out, removed


def build_ranges(edges, gaps, max_pause, air, fps, db, thr) -> tuple:
    """Kept ranges from the edges, pauses shrunk. Each range knows its run.
    A piece with no voice in it (a breath, a sigh) is left out."""
    grid = lambda t: round(round(t * fps) / fps, 4)
    ranges, owners, pauses, prev_end = [], [], [], 0.0
    for run, (start, end) in enumerate(edges):
        a, b = max(start.time, prev_end), end.time
        if b - a < 0.05:
            continue
        parts, removed = shrink_pauses([[a, b]], gaps, max_pause, air)
        for x, y in parts:
            if grid(y) - grid(x) > 0.05 and voiced(db, x, y, thr):
                ranges.append([grid(x), grid(y)])
                owners.append(run)
        pauses += [[grid(x), grid(y)] for x, y in removed]
        prev_end = b
    return ranges, owners, pauses


def voiced(db, a: float, b: float, thr: float) -> bool:
    """True when the loudest tenth of the piece is clearly above room noise."""
    seg = db[int(a / cut_audio.FRAME_S):int(b / cut_audio.FRAME_S)]
    return len(seg) > 0 and float(np.percentile(seg, 90)) > thr + VOICE_DB


def stamp(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:05.2f}"


def describe_removed(words, why, later, ranges, pauses, total) -> list:
    out = []
    holes = list(zip([0.0] + [b for _, b in ranges], [a for a, _ in ranges] + [total]))
    for n, (a, b) in enumerate(holes):
        if b - a < 0.02:
            continue
        inside = [i for i, w in enumerate(words) if a <= (w["start"] + w["end"]) / 2 < b]
        dropped = [i for i in inside if why[i]]
        if n == 0:
            reason = "start trim: everything before the first good line"
        elif n == len(holes) - 1:
            reason = "end trim: everything after the last good line"
        elif not dropped:
            reason = f"pause {b - a:.2f} s shortened" if any(
                abs(p[0] - a) < 0.02 for p in pauses) else "dead air"
        else:
            kinds = sorted({why[i] for i in dropped})
            redo = [later[i] for i in dropped if i in later]
            reason = " + ".join(kinds)
            if redo:
                reason += f" (said again at {stamp(words[max(redo)]['start'])}, that take kept)"
        out.append({"start": round(a, 3), "end": round(b, 3), "length": round(b - a, 2),
                    "reason": reason, "text": " ".join(words[i]["text"] for i in dropped)})
    return out


def check_render(cut: Path, work: Path, expected: list, owners: list, ranges: list,
                 neighbours: dict) -> dict:
    """Re-transcribe the render and blame every word clipped or let in on a join.
    expected: [(text, run)] for the kept words, in order. neighbours[(run, edge)]:
    the dropped words just outside that edge, the only words that can leak in."""
    heard_words, _, _ = cut_audio.transcribe(cut, work / "check")
    got = [(cut_takes.norm(w["text"]), (w["start"] + w["end"]) / 2) for w in heard_words]
    got = [g for g in got if g[0]]
    want = [(cut_takes.norm(t), r) for t, r in expected if cut_takes.norm(t)]
    a, b = [w for w, _ in want], [g for g, _ in got]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    diffs, problems = [], []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        diffs.append({"op": op, "expected": " ".join(a[i1:i2]), "heard": " ".join(b[j1:j2])})
        if op == "replace" and difflib.SequenceMatcher(
                a="".join(a[i1:i2]), b="".join(b[j1:j2])).ratio() >= 0.75:
            continue  # 'show reel' heard as 'showreel': the same sounds
        problems += _blame(op, i1, i2, j1, j2, want, got, neighbours)
    doubled = [" ".join(b[i:i + n]) for n in (1, 2, 3) for i in range(len(b) - 2 * n + 1)
               if b[i:i + n] == b[i + n:i + 2 * n] and cut_takes.has_content(b[i:i + n])]
    return {"match": round(sm.ratio(), 3), "differences": diffs, "doubled": doubled,
            "problems": sorted(set(problems)), "transcript": " ".join(w["text"] for w in heard_words)}


def _blame(op, i1, i2, j1, j2, want, got, neighbours) -> list:
    """Which edge a difference belongs to: [(run, 'start'|'end', 'clipped'|'leftover')].
    Extra words count only on a join (or before the first / after the last kept
    word); missing words only when they are the first or last word of a run.
    Mid-run mishearings blame nothing."""
    runs_of = [r for _, r in want]
    n = len(want)
    first = lambda k: k == 0 or runs_of[k - 1] != runs_of[k]
    last = lambda k: k == n - 1 or runs_of[k + 1] != runs_of[k]
    extra = (j2 - j1) - (i2 - i1)
    heard = {g for g, _ in got[j1:j2]}
    leaks = lambda run, edge: bool(heard & neighbours.get((run, edge), set()))
    out = []
    if op == "insert":
        if i1 == 0:
            return [(runs_of[0], "start", "leftover")]
        if i1 >= n:
            return [(runs_of[-1], "end", "leftover")]
        if runs_of[i1 - 1] == runs_of[i1]:
            return []
        if leaks(runs_of[i1], "start"):
            out.append((runs_of[i1], "start", "leftover"))
        if leaks(runs_of[i1 - 1], "end"):
            out.append((runs_of[i1 - 1], "end", "leftover"))
        return out
    for x in range(i1, i2):
        if op == "replace" and extra > 0:
            if first(x) and leaks(runs_of[x], "start"):
                out.append((runs_of[x], "start", "leftover"))
            if last(x) and leaks(runs_of[x], "end"):
                out.append((runs_of[x], "end", "leftover"))
        elif op == "delete" or extra < 0:
            if first(x):
                out.append((runs_of[x], "start", "clipped"))
            if last(x):
                out.append((runs_of[x], "end", "clipped"))
    return out


def compare(ref_path: Path, offset: float, ranges: list) -> dict:
    ref = [[c["src"][0] - offset, c["src"][1] - offset] for c in json.loads(ref_path.read_text())]
    overlap = sum(max(0.0, min(b, d) - max(a, c)) for a, b in ranges for c, d in ref)
    mine = sum(b - a for a, b in ranges)
    theirs = sum(d - c for c, d in ref)
    return {"reference": str(ref_path), "reference_ranges": [[round(a, 2), round(b, 2)] for a, b in ref],
            "reference_length": round(theirs, 2), "cut_length": round(mine, 2),
            "shared_seconds": round(overlap, 2),
            "only_in_cut": round(mine - overlap, 2), "only_in_reference": round(theirs - overlap, 2)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("raw", type=Path)
    ap.add_argument("--out", type=Path, help="output folder (default: beside the raw file)")
    ap.add_argument("--max-pause", type=float, default=0.35)
    ap.add_argument("--air", type=float, default=0.12, help="air left where a pause or cut was")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--compare", type=Path, help="a human cut's clips.json to measure against")
    ap.add_argument("--compare-offset", type=float, default=0.0,
                    help="seconds to subtract from the reference's source times")
    ap.add_argument("--no-render", action="store_true")
    args = ap.parse_args()
    src = args.raw.resolve()
    if not src.exists():
        sys.exit(f"No such file: {src}")
    out = (args.out or src.parent).resolve()
    work = out / ".work"
    work.mkdir(parents=True, exist_ok=True)
    info = cut_audio.probe(src)

    print("1/3 transcribing and finding silences...")
    words, gaps, dips, thr = load_words(src, work)
    db = cut_audio.frame_db(cut_audio.extract_wav(src, work / "audio.wav"))
    why, later = cut_takes.choose(words)
    keep = [r is None for r in why]
    keep_runs = runs(keep)
    edges = cut_edges.edges_for(words, gaps, dips, keep_runs, args.air, info["duration"])
    expected = [(w["text"], r) for r, (f, l) in enumerate(keep_runs) for w in words[f:l + 1]]
    tokens = lambda ws: {cut_takes.norm(w["text"]) for w in ws} - {""}
    neighbours = {}
    for r, (f, l) in enumerate(keep_runs):
        neighbours[(r, "start")] = tokens(words[max(0, f - 5):f])
        neighbours[(r, "end")] = tokens(words[l + 1:l + 6])
    result = {"source": str(src), "raw_length": round(info["duration"], 2),
              "transcriber": "WhisperX small.en + wav2vec2 alignment" if cut_audio.engine() == "whisperx"
              else "whisper small.en (whisper.cpp)"}
    cut = out / "cut.mp4"
    rounds = 1 if args.no_render else MAX_ROUNDS
    for n in range(1, rounds + 1):
        ranges, owners, pauses = build_ranges(edges, gaps, args.max_pause, args.air,
                                              info["fps"], db, thr)
        if args.no_render:
            break
        print(f"2/3 round {n}: rendering {len(ranges)} pieces, then re-transcribing to check every join...")
        cut_audio.render(src, ranges, cut, work, args.lufs, XFADE_S)
        check = check_render(cut, work, expected, owners, ranges, neighbours)
        check["round"] = n
        print(f"    {len(check['problems'])} join problem(s): {check['problems']}")
        if not check["problems"] or not cut_edges.repair(edges, check["problems"]):
            break
    removed = describe_removed(words, why, later, ranges, pauses, info["duration"])
    kept = [{"start": a, "end": b, "length": round(b - a, 2),
             "text": " ".join(w["text"] for w in words[keep_runs[r][0]:keep_runs[r][1] + 1]
                              if owners.count(r) == 1 or a - 0.3 <= (w["start"] + w["end"]) / 2 < b + 0.3)}
            for (a, b), r in zip(ranges, owners)]
    result.update({
        "cut_length": round(sum(b - a for a, b in ranges), 2),
        "cuts": len(ranges) - 1, "removed_count": len(removed),
        "settings": {"max_pause": args.max_pause, "air": args.air, "lufs": args.lufs,
                     "crossfade": XFADE_S, "silence_threshold_db": thr},
        "kept": kept, "removed": removed,
    })
    if args.compare:
        result["compare"] = compare(args.compare, args.compare_offset, ranges)
    if not args.no_render:
        result["cut_lufs"] = cut_audio.loudness(cut)
        result["cut_file_length"] = round(cut_audio.probe(cut)["duration"], 2)
        result["check"] = check
    (out / "cuts.json").write_text(json.dumps(result, indent=1))
    print(f"3/3 done: {result['raw_length']} s -> {result['cut_length']} s, "
          f"{result['cuts']} cuts. {out / 'cuts.json'}")


if __name__ == "__main__":
    main()
