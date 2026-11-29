#!/usr/bin/env python3
"""Step 1 page, outputs/1-cut.html: the raw take and Claude's cut side by side, the
raw sound wave with every removed part shaded. Nothing else: the page is on camera.

usage: python3 code/build_cut_page.py [projects/chain]
Reads <project>/cuts.json and raw.mp4 (from code/cut_raw.py), review.json (from
code/review_cuts.py) and outputs/media/chain-1-cut.mp4 (the cut at -14 LUFS, made by
projects/chain/build.py cut). Writes outputs/1-cut.html and outputs/media/chain-raw.mp4,
chain-waveform.png, chain-cut-premiere.xml and review.json.
"""
import html
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from pages import OUT, page  # noqa: E402
import premiere_xml  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MEDIA = OUT / "media"
E = html.escape
WAVE_W, WAVE_H = 2000, 260
INK, CUT = "#3a3935", (201, 100, 66)

EXTRA = """
.view-head p{max-width:980px}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:24px}
.duo video{aspect-ratio:16/9;object-fit:cover}
.wave{margin-top:28px}
.wave img{width:100%;display:block;border-radius:12px;background:var(--cream);border:1px solid var(--line)}
@media(max-width:860px){.duo,"""


def clock(t: float) -> str:
    """Whole seconds, rounded down like a video player shows them."""
    return f"{int(t // 60)}:{int(t % 60):02d}"


def web_copy(src: Path, dst: Path) -> None:
    """720p copy that starts playing at once in a browser."""
    if dst.exists() and dst.stat().st_mtime > src.stat().st_mtime:
        return
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vf", "scale=-2:720",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(dst)], check=True)


def waveform(raw: Path, removed: list, length: float, dst: Path) -> None:
    """The raw take's sound wave, every removed stretch shaded terracotta."""
    tmp = dst.with_name("wave_raw.png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-filter_complex",
                    f"aformat=channel_layouts=mono,compand=gain=6,showwavespic=s={WAVE_W}x{WAVE_H}:colors={INK}",
                    "-frames:v", "1", str(tmp)], check=True)
    wave = Image.open(tmp).convert("RGBA")
    base = Image.new("RGBA", wave.size, (245, 244, 237, 255))
    shade = Image.new("RGBA", wave.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(shade)
    for r in removed:
        x0, x1 = r["start"] / length * WAVE_W, r["end"] / length * WAVE_W
        draw.rectangle([x0, 0, x1, WAVE_H], fill=CUT + (70,))
    out = Image.alpha_composite(Image.alpha_composite(base, shade), wave)
    # recolour the wave inside removed stretches so cut speech reads as gone
    px, sh = out.load(), shade.load()
    for x in range(WAVE_W):
        if sh[x, 0][3]:
            for y in range(WAVE_H):
                r, g, b, _ = px[x, y]
                if r < 120:
                    px[x, y] = CUT + (255,)
    out.convert("RGB").save(dst, optimize=True)
    tmp.unlink(missing_ok=True)


def fix_text(project: Path, data):
    """Misheard names fixed for display (<project>/fixes.json: {"heard": "said"})."""
    path = project / "fixes.json"
    if not path.exists():
        return data
    text = json.dumps(data)
    for wrong, right in json.loads(path.read_text()).items():
        text = text.replace(wrong, right)
    return json.loads(text)


def build(project: Path) -> Path:
    cuts = fix_text(project, json.loads((project / "cuts.json").read_text()))
    MEDIA.mkdir(parents=True, exist_ok=True)
    web_copy(project / "raw.mp4", MEDIA / "chain-raw.mp4")
    if (project / "review.json").exists():
        shutil.copy(project / "review.json", MEDIA / "review.json")
    raw_len, cut_len = cuts["raw_length"], cuts["cut_length"]
    waveform(project / "raw.mp4", cuts["removed"], raw_len, MEDIA / "chain-waveform.png")
    premiere_xml.build(project, MEDIA / "chain-cut-premiere.xml")
    body = f"""<div class="card">
<div class="duo">
<div><div class="lab bad">Raw take · {clock(raw_len)}</div><video src="media/chain-raw.mp4" controls playsinline preload="auto"></video></div>
<div><div class="lab good">Claude's cut · {clock(cut_len)}</div><video src="media/chain-1-cut.mp4" controls playsinline preload="auto"></video></div>
</div>
<div class="wave"><img src="media/chain-waveform.png" alt="Sound wave of the raw take with the removed parts shaded"></div></div>"""
    out = OUT / "1-cut.html"
    html_page = page("Raw take cut", "Step 1 · Install + cut", 'Cut, checked, in <span class="hl">Premiere</span>',
                     body)
    out.write_text(html_page.replace("</style>", EXTRA + "</style>", 1))
    return out


if __name__ == "__main__":
    proj = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "projects" / "chain"
    print(build(proj.resolve()))
