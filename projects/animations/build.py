"""Prompt 5 (and 6): one graphic card on the top half, three moves on the key words.
circle -> "longest name", hover -> "replaces", highlight -> "Adobe After Effects". One move at a time.
Run: python3 build.py            (writes this folder's index.html)
     python3 build.py --sound    (writes ../sound/index.html with SFX and a music bed: prompt 6)
Then: npx --yes hyperframes@0.9.72 render  (in the folder it wrote)."""
import html, json, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
KIT = Path.home() / ".claude/skills/shorts-editing/kit"
W, H, DUR = 1080, 1920, 14.56          # slice 0.00-14.56 s of the a-roll, ends after "So check this out."
SRC = ROOT / "projects/before/assets/a-roll.mp4"
WORDS = json.loads((ROOT / "projects/before/transcript.json").read_text())

# The moves, timed to the word that triggers them (transcript start times).
T_SWAP, T_CIRCLE, T_HOVER, T_HL = 4.96, 8.88, 11.27, 12.44

# Prompt 6: one sound per graphic or move, on its first frame (kit/assets/sfx, volumes from SOUNDS.md).
SFX = [
    (0.00, "pop-card.mp3", 0.29, 0.22),        # card pops in
    (T_SWAP, "whoosh-short.mp3", 0.57, 0.2),   # card content swaps to the library
    (T_CIRCLE, "draw-circle.mp3", 0.62, 0.2),  # pen circles "longest name"
    (T_HOVER, "card-rise.mp3", 0.54, 0.22),    # card lifts
    (T_HL, "hl-sweep-long.mp3", 0.74, 0.22),   # highlighter sweeps "Adobe After Effects"
]
MUSIC = KIT / "sounds/music/lf-bed-lofi-warm.mp3"   # Mixkit free license, -24 LUFS
MUSIC_GAIN_DB = -9.5    # voice -14.2 LUFS, bed -23.7 LUFS -> bed sits about 19 dB under the voice
FONTS = ["inter-100-900.woff2", "poppins-700.woff2", "instrument-serif-400-italic.woff2"]


def prep_assets(out: Path, sound: bool):
    a = out / "assets"
    (a / "fonts").mkdir(parents=True, exist_ok=True)
    for f in FONTS:
        if not (a / "fonts" / f).exists():
            shutil.copy(KIT / "assets/fonts" / f, a / "fonts" / f)
    if not (a / "a-roll.mp4").exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-t", str(DUR), "-c:v", "libx264", "-crf", "16",
                        "-preset", "fast", "-c:a", "aac", "-b:a", "192k", str(a / "a-roll.mp4")], check=True)
    if sound:
        (a / "sfx").mkdir(exist_ok=True)
        for _, f, _, _ in SFX:
            shutil.copy(KIT / "assets/sfx" / f, a / "sfx" / f)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(MUSIC), "-t", str(DUR), "-af",
                        f"volume={MUSIC_GAIN_DB}dB,afade=t=in:d=0.3,afade=t=out:st={DUR - 1.2}:d=1.2",
                        "-c:a", "libmp3lame", "-b:a", "192k", str(a / "music-bed.mp3")], check=True)


def captions():
    words = [w for w in WORDS if w["start"] < DUR]
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w["text"].endswith((".", ",", "?")):
            groups.append(cur); cur = []
    if cur:
        groups.append(cur)
    out = []
    for i, g in enumerate(groups):
        st = g[0]["start"]
        en = groups[i + 1][0]["start"] if i + 1 < len(groups) else DUR
        text = html.escape(" ".join(w["text"].rstrip(",.") for w in g))
        out.append(f'<div class="clip cap" data-start="{st:.2f}" data-duration="{en - st:.2f}" data-track-index="4"><span>{text}</span></div>')
    return "\n".join(out)


def audio_tags():
    tags = [f'<audio id="music" class="clip" src="assets/music-bed.mp3" data-start="0" data-duration="{DUR}" '
            f'data-track-index="10" data-volume="1"></audio>']
    for i, (t, f, d, v) in enumerate(SFX):
        tags.append(f'<audio id="sfx{i}" class="clip" src="assets/sfx/{f}" data-start="{t:.2f}" data-duration="{d}" '
                    f'data-track-index="{11 + i % 2}" data-audio-group="sfx" data-volume="{v}"></audio>')
    return "\n".join(tags)


CSS = """
@font-face{font-family:"Inter";font-weight:100 900;font-display:block;src:url("assets/fonts/inter-100-900.woff2") format("woff2")}
@font-face{font-family:"Poppins";font-weight:700;font-display:block;src:url("assets/fonts/poppins-700.woff2") format("woff2")}
@font-face{font-family:"Instrument Serif";font-style:italic;font-weight:400;font-display:block;src:url("assets/fonts/instrument-serif-400-italic.woff2") format("woff2")}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#f7f7f7;font-family:Inter,sans-serif;color:#111}
#root{position:relative;width:100%;height:100%;background:#f7f7f7}
#face{position:absolute;left:0;top:960px;width:1080px;height:960px;object-fit:cover;object-position:50% 40%}
#card{position:absolute;left:54px;top:250px;width:972px;height:600px;background:#fff;border-radius:28px;
  box-shadow:0 20px 50px rgba(0,0,0,.08);overflow:visible}
.pane{position:absolute;inset:0;padding:64px 64px 0}
.kick{font-size:28px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#f7512f}
.title{margin-top:22px;font-size:88px;font-weight:800;line-height:1;letter-spacing:-.035em}
.title em{font-family:"Instrument Serif",serif;font-style:italic;font-weight:400;color:#f7512f;letter-spacing:-.01em}
.line{margin-top:34px;font-size:46px;font-weight:500;color:#444;letter-spacing:-.01em}
.row{position:absolute;left:64px;right:64px;bottom:64px;display:flex;align-items:center;gap:22px}
.pill{font-size:28px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:#6b6b6b;border:2px solid #e5e5e5;border-radius:999px;padding:10px 22px}
.big{font-size:56px;font-weight:800;letter-spacing:-.02em}
.chip{font-size:44px;font-weight:700;background:#f7f7f7;border-radius:999px;padding:14px 30px}
.mark{position:relative;display:inline-block;isolation:isolate}
#circle{margin:0 20px}
.mark svg{position:absolute;left:-30px;top:-22px;width:calc(100% + 60px);height:calc(100% + 44px);overflow:visible}
.mark path{fill:none;stroke:#f7512f;stroke-width:7;stroke-linecap:round;stroke-dasharray:1 2;stroke-dashoffset:1;opacity:0}
.hlbar{position:absolute;left:-10px;right:-10px;top:12%;bottom:2%;background:#ffe14d;border-radius:8px;z-index:-1;
  transform:scaleX(0);transform-origin:0 50%}
.cap{position:absolute;left:0;right:0;top:922px;text-align:center;z-index:5}
.cap span{display:inline-block;font-family:Poppins,sans-serif;font-weight:700;font-size:56px;line-height:1;color:#111;
  background:#fff;border-radius:18px;padding:14px 26px;box-shadow:0 10px 30px rgba(0,0,0,.12)}
"""

TIMELINE = f"""
const tl = gsap.timeline({{ paused: true }});
// graphic 1: the card rises in (frame 0 already moving)
tl.fromTo("#card", {{ y: 70, opacity: 0, scale: .96 }}, {{ y: 0, opacity: 1, scale: 1, duration: .5, ease: "expo.out" }}, 0);
// graphic 2: same card, content swaps to the library (things transform, they don't cut)
tl.to("#paneA", {{ y: -40, opacity: 0, duration: .25, ease: "power2.in" }}, {T_SWAP});
tl.fromTo("#paneB", {{ y: 50, opacity: 0 }}, {{ y: 0, opacity: 1, duration: .45, ease: "expo.out" }}, {T_SWAP + 0.18});
// move 1: hand-drawn circle round "longest name"
tl.set("#circle path", {{ opacity: 1 }}, {T_CIRCLE});
tl.to("#circle path", {{ strokeDashoffset: 0, duration: .6, ease: "power2.inOut" }}, {T_CIRCLE});
// move 2: hover - the card lifts toward camera and its shadow grows
tl.to("#card", {{ y: -34, scale: 1.03, boxShadow: "0 60px 110px rgba(0,0,0,.24)", duration: .55, ease: "expo.out" }}, {T_HOVER});
// move 3: yellow highlighter sweeps "Adobe After Effects"
tl.to("#hl .hlbar", {{ scaleX: 1, duration: .75, ease: "power2.inOut" }}, {T_HL});
window.__timelines["main"] = tl;
"""


def page(sound: bool):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}" data-fps="30">
<video id="face" class="clip" src="assets/a-roll.mp4" data-start="0" data-duration="{DUR}" data-track-index="1" data-has-audio="true" playsinline></video>
<div id="card" class="clip" data-start="0" data-duration="{DUR}" data-track-index="2">
  <div id="paneA" class="pane">
    <div class="kick">Claude Code</div>
    <div class="title">Insane motion <em>graphics</em></div>
    <div class="row"><span class="chip">2 minutes</span><span class="chip">Free</span></div>
  </div>
  <div id="paneB" class="pane" style="opacity:0">
    <div class="kick">The library</div>
    <div class="title">Awesome Opus 5.5 <em>Videos</em></div>
    <div class="line">The <span id="circle" class="mark">longest name<svg viewBox="0 0 370 110" preserveAspectRatio="none">
      <path pathLength="1" d="M 300 10 C 220 -2 60 2 18 34 C -8 56 20 96 120 104 C 220 112 350 98 362 60 C 372 26 320 6 240 6 C 215 6 200 8 188 11"/></svg></span> in history</div>
    <div class="row"><span class="pill">Replaces</span><span id="hl" class="mark big"><span class="hlbar"></span>Adobe After Effects</span></div>
  </div>
</div>
{captions()}
{audio_tags() if sound else ""}
</div>
<script>{TIMELINE}</script>
</body></html>
"""


def main():
    sound = "--sound" in sys.argv
    out = HERE.parent / "sound" if sound else HERE
    out.mkdir(exist_ok=True)
    for f in ["hyperframes.json", "package.json"]:
        if not (out / f).exists():
            shutil.copy(ROOT / "projects/before" / f, out / f)
    prep_assets(out, sound)
    (out / "index.html").write_text(page(sound))
    print("wrote", out / "index.html", f"{DUR}s", "with sound" if sound else "")


if __name__ == "__main__":
    main()
