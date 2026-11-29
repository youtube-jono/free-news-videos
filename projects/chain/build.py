#!/usr/bin/env python3
"""The prompt chain: one short gets better step by step, every step built from the one before.

  .venv/bin/python projects/chain/build.py cut        step 1: level the reviewed cut to -14 LUFS, time every word
  python3 projects/chain/build.py before              step 2: write 2-before/ (the cut, full frame, plain captions)
  python3 projects/chain/build.py after               step 4: write 4-after/ (the before's face + the starred-style graphics)
  python3 projects/chain/build.py animated            step 5: write 5-animated/ (the after + its moves and captions)
  python3 projects/chain/build.py sound               step 6: mix SFX + music onto chain-5-animated.mp4
  python3 projects/chain/build.py render <step>       render one HyperFrames step (one render at a time)

Step 1 runs code/cut_raw.py and code/review_cuts.py first (see README). Steps 4-6 recreate a finished edit of
this short (the "target" folder below) one layer at a time, retimed to this chain's own cut.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MEDIA = ROOT / "outputs" / "media"
CUT = MEDIA / "chain-1-cut.mp4"
WORDS = HERE / "transcript.json"
HF = ["npx", "--yes", "hyperframes@0.9.72"]
FIXES = {"cloud": "Claude", "agentreach": "Agent Reach", "appify": "Apify", "come": "Comment"}


def sh(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


# ---------- step 1 ----------
def step_cut():
    sys.path.insert(0, str(ROOT / "code"))
    import cut_audio
    src = HERE / "cut.mp4"
    MEDIA.mkdir(parents=True, exist_ok=True)
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af",
                          "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
    norm = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
            f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
    sh(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-c:v", "copy", "-af", f"{norm},aresample=48000",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(CUT)])
    cuts_path = HERE / "cuts.json"
    cuts = json.loads(cuts_path.read_text())
    cuts["cut_lufs"] = cut_audio.loudness(CUT)
    cuts_path.write_text(json.dumps(cuts, indent=1))
    words, _, _ = cut_audio.transcribe(CUT, HERE / ".work" / "cut-words")
    for w in words:
        w["text"] = w["text"].strip()
    fix_words(words)
    WORDS.write_text(json.dumps(words, indent=0))
    print(f"chain-1-cut.mp4 {duration(CUT):.2f} s at {cuts['cut_lufs']} LUFS, {len(words)} words")


def fix_words(words: list):
    """Product names Whisper mishears, and the CTA it hears as 'Come and reach'."""
    for i, w in enumerate(words):
        key = re.sub(r"[^a-z]", "", w["text"].lower())
        nxt = words[i + 1]["text"].lower() if i + 1 < len(words) else ""
        if key == "come" and nxt.startswith("and") and i + 2 < len(words) and "reach" in words[i + 2]["text"].lower():
            w["text"], words[i + 1]["text"] = "Comment", ""
            words[i + 2]["text"] = "REACH" + words[i + 2]["text"].lower().split("reach", 1)[1]
        elif key in ("cloud", "agentreach", "appify"):
            punct = re.sub(r"[A-Za-z']", "", w["text"])
            w["text"] = FIXES[key] + punct
        elif key == "freaking" and nxt.startswith("hub"):
            w["text"], words[i + 1]["text"] = "free", "GitHub" + words[i + 1]["text"][3:]
    words[:] = [w for w in words if w["text"]]


# ---------- step 2 ----------
BEFORE_HTML = """<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; font-family:Arial, Helvetica, sans-serif; }}
#root {{ position:relative; width:100%; height:100%; }}
#face {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:57% 50%; }}
.title {{ position:absolute; top:220px; left:60px; right:60px; text-align:center; color:#fff; font-size:72px; font-weight:700; text-shadow:0 2px 6px #000; }}
.cap {{ position:absolute; top:1380px; left:60px; right:60px; text-align:center; color:#fff; font-size:64px; font-weight:700; text-shadow:0 2px 6px #000; }}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="1080" data-height="1920" data-fps="30">
<video id="face" class="clip" src="assets/a-roll.mp4" data-start="0" data-duration="{dur}" data-track-index="1" data-has-audio="true" playsinline></video>
<div class="clip title" data-start="0" data-duration="3" data-track-index="2">Agent Reach</div>
{caps}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.from(".title", {{ opacity: 0, duration: 0.5 }}, 0);
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
</script>
</body></html>
"""


def step_before():
    """The cut, full frame, plain white captions three words at a time, a plain title: the generic version."""
    import html as H
    out = HERE / "2-before"
    (out / "assets").mkdir(parents=True, exist_ok=True)
    a = out / "assets" / "a-roll.mp4"
    a.unlink(missing_ok=True)
    os.link(CUT, a)
    words = json.loads(WORDS.read_text())
    dur = round(duration(CUT), 2)
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w["text"].endswith((".", ",", "?")):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    caps = []
    for i, g in enumerate(groups):
        st = g[0]["start"]
        en = groups[i + 1][0]["start"] if i + 1 < len(groups) else dur
        caps.append(f'<div class="clip cap" data-start="{st:.2f}" data-duration="{en - st:.2f}" data-track-index="3">'
                    f'{H.escape(" ".join(w["text"] for w in g))}</div>')
    (out / "index.html").write_text(BEFORE_HTML.format(dur=dur, caps="\n".join(caps)))
    write_package(out, "chain-before")
    print("wrote", out / "index.html", len(caps), "captions", dur, "s")


def write_package(out: Path, name: str):
    shutil.copy(ROOT / "projects/before/hyperframes.json", out / "hyperframes.json")
    (out / "package.json").write_text(json.dumps({"name": name, "private": True, "type": "module",
                                                  "scripts": {"check": "npx --yes hyperframes@0.9.72 check",
                                                              "render": "npx --yes hyperframes@0.9.72 render"}}, indent=2))


# ---------- steps 4 and 5 ----------
def step_recreate(mode: str):
    import recreate
    words = json.loads(WORDS.read_text())
    info = recreate.build(HERE / ("4-after" if mode == "after" else "5-animated"), mode, CUT, words, duration(CUT))
    (HERE / f"timing-{mode}.json").write_text(json.dumps(info, indent=1))
    print(f"wrote {mode}: {info['total']:.2f} s")


def level(path: Path, target: float = -14.0):
    """Two-pass loudnorm of a video's sound to `target` LUFS, picture copied untouched."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                          f"loudnorm=I={target}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
    norm = (f"loudnorm=I={target}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
            f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
    tmp = path.with_suffix(".tmp.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-c:v", "copy", "-af", f"{norm},aresample=48000",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(tmp)])
    tmp.replace(path)


# ---------- rendering, one at a time ----------
RENDERS = {"before": ("2-before", "chain-2-before.mp4"), "after": ("4-after", "chain-4-after.mp4"),
           "animated": ("5-animated", "chain-5-animated.mp4")}


def step_render(which: str):
    folder, name = RENDERS[which]
    while subprocess.run(["pgrep", "-f", "hyperframes render"], capture_output=True).stdout.strip():
        print("another render is running, waiting...", flush=True)
        time.sleep(20)
    out = MEDIA / name
    sh(HF + ["render", "--quiet", "-o", str(out)], cwd=HERE / folder)
    level(out)
    print(out, f"{duration(out):.2f} s")


# ---------- step 6 ----------
MUSIC_UNDER_DB = 19.0   # the bed sits this far under the voice (brief: 18-20 dB)
MUSIC_DIR = HERE / "music"   # drop the Suno track here; the newest one is used


def own_track():
    """The person's own track (Suno), or None for the library bed."""
    files = [p for p in MUSIC_DIR.glob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a")]
    return max(files, key=lambda p: p.stat().st_mtime) if files else None


def lufs(path: Path, extra=()) -> float:
    err = subprocess.run(["ffmpeg", "-hide_banner", *extra, "-i", str(path), "-af", "loudnorm=print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(json.loads(err[err.rindex("{"):err.rindex("}") + 1])["input_i"])


def step_sound():
    """Step 5's render, frame for frame, plus every effect from the target's cue sheet and its music bed."""
    src = MEDIA / "chain-5-animated.mp4"
    out = MEDIA / "chain-6-sound.mp4"
    cues = json.loads((HERE / "sound-cues.json").read_text())
    assets = HERE / "_assets"
    total = duration(src)
    voice = lufs(src)
    inputs, chains, labels = ["-i", str(src)], [], []
    for n, c in enumerate(cues, 1):
        path = assets / c["src"].replace("assets/", "", 1)
        music = "music" in c["src"]
        track = own_track() if music else None
        if track:
            path, c = track, {**c, "media_start": 0.0}
        inputs += [*(["-stream_loop", "-1"] if music else []), "-i", str(path)]
        if music:
            bed = lufs(path)
            gain = f"volume={voice - MUSIC_UNDER_DB - bed:.2f}dB"
            dur = total
        else:
            gain, dur = f"volume={c['vol']}", c["dur"]
        fx = [f"atrim=start={c['media_start']}:duration={dur:.3f}", "asetpts=PTS-STARTPTS", gain]
        if c["fade_in"]:
            fx.append(f"afade=t=in:d={c['fade_in']}")
        if c["fade_out"]:
            fx.append(f"afade=t=out:st={max(0, dur - c['fade_out']):.3f}:d={c['fade_out']}")
        fx += ["aresample=48000", "aformat=channel_layouts=stereo", f"adelay={int(c['at'] * 1000)}:all=1"]
        chains.append(f"[{n}:a]{','.join(fx)}[c{n}]")
        labels.append(f"[c{n}]")
    chains.append(f"[0:a]aresample=48000,aformat=channel_layouts=stereo[v]")
    mix = f"[v]{''.join(labels)}amix=inputs={len(labels) + 1}:normalize=0:duration=first,alimiter=limit=0.89[a]"
    sh(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chains + [mix]),
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])
    level(out)
    stem = HERE / ".work" / "sfx-stem.wav"     # effects + music alone, for checking every cue is there
    stem.parent.mkdir(exist_ok=True)
    sh(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex",
        ";".join(chains[:-1] + [f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0,apad=whole_dur={total:.3f}[a]"]),
        "-map", "[a]", "-ac", "1", "-ar", "16000", str(stem)])
    print(out, f"{duration(out):.2f} s, {len(cues) - 1} effects + music, {lufs(out):.1f} LUFS")


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    cmd = sys.argv[1]
    if cmd == "render":
        step_render(sys.argv[2])
    elif cmd in ("after", "animated"):
        step_recreate(cmd)
    else:
        {"cut": step_cut, "before": step_before, "sound": step_sound}[cmd]()
