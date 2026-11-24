#!/usr/bin/env python3
"""Step 1 page, outputs/1-cut.html: the raw take and Claude's cut side by side, the
raw sound wave with every removed part shaded, the Gemini review, the Premiere download.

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
.scale{display:flex;justify-content:space-between;font-size:12px;color:var(--muted-soft);margin-top:6px;font-variant-numeric:tabular-nums}
.key{display:flex;gap:18px;font-size:13px;color:var(--muted);margin-top:10px;flex-wrap:wrap}
.key i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.nums{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:28px;padding-top:24px;border-top:1px solid var(--line)}
.nums .big{font-size:48px;color:var(--accent)}
.nums .label{margin-top:6px;font-size:15px;color:var(--muted)}
.tag{display:inline-block;font-size:11px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;padding:2px 8px;border-radius:999px;white-space:nowrap}
.tag.keep{background:var(--good-soft);color:var(--good)}.tag.cut{background:var(--accent-soft);color:var(--accent-dark)}
tr.kept td{color:var(--ink)} tr.gone td.words{color:var(--muted-soft);text-decoration:line-through;text-decoration-color:var(--accent-line)}
td.words{font-size:14px;max-width:520px}
.joins{list-style:none;margin:0;padding:0}
.joins li{display:grid;grid-template-columns:130px 200px 1fr;gap:16px;align-items:baseline;padding:12px 0;border-top:1px solid var(--line)}
.joins li:first-child{border-top:0}
.joins .num{white-space:nowrap}.joins .pill{justify-self:start}
.prem .btn{text-decoration:none}
.joins .w{font-size:14px;color:var(--muted)}.joins .w b{color:var(--ink);font-weight:500}
.pill.a{background:#fbf0d9;border-color:#ecd6a6;color:#8a5a00}
.prem{display:flex;align-items:center;justify-content:space-between;gap:24px;flex-wrap:wrap}
.prem p{margin:6px 0 0;color:var(--muted)}
@media(max-width:860px){.joins li{grid-template-columns:1fr}}
@media(max-width:860px){.duo,.nums{grid-template-columns:1fr}.nums .big{font-size:40px}}
"""


def clock(t: float) -> str:
    """Whole seconds, rounded down like a video player shows them."""
    return f"{int(t // 60)}:{int(t % 60):02d}"


def spoken_length(t: float) -> str:
    m, s = int(t // 60), int(t % 60)
    parts = ([f"{m} minute{'s' if m != 1 else ''}"] if m else []) + ([f"{s} seconds"] if s else [])
    return " ".join(parts) or "0 seconds"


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


def cut_list(cuts: dict) -> str:
    rows = [(k["start"], k["end"], True, "Kept", k["text"]) for k in cuts["kept"]]
    rows += [(r["start"], r["end"], False, r["reason"], r["text"]) for r in cuts["removed"]]
    rows.sort()
    body = "".join(
        f'<tr class="{"kept" if keep else "gone"}"><td class="num">{clock(a)}-{clock(b)}</td>'
        f'<td class="num">{b - a:.1f} s</td>'
        f'<td><span class="tag {"keep" if keep else "cut"}">{"kept" if keep else "cut"}</span></td>'
        f'<td>{E(why if not keep else "Last good take")}</td><td class="words">{E(words) or "&mdash;"}</td></tr>'
        for a, b, keep, why, words in rows)
    check = cuts.get("check", {})
    note = (f"Checked by re-transcribing the cut: {len(check.get('problems', []))} clipped or doubled "
            f"words at the joins, {check.get('round', 1)} render round(s).") if check else ""
    cmp = cuts.get("compare")
    if cmp:
        note += (f" A human editor's cut of the same take runs {cmp['reference_length']:.1f} s;"
                 f" {cmp['shared_seconds']:.1f} s of it is the same footage as this cut.")
    return f"""<details class="card" style="margin-top:24px"><summary>The cut list ({cuts['removed_count']} cuts)</summary>
<div class="table-scroll"><table><thead><tr><th>Raw time</th><th>Length</th><th></th><th>Why</th><th>Words</th></tr></thead>
<tbody>{body}</tbody></table></div>
<p class="small">{E(note)} Loudness {cuts.get('cut_lufs', -14):.1f} LUFS. Pauses over {cuts['settings']['max_pause']} s
shrunk to {cuts['settings']['air']} s of air, a {int(cuts['settings']['crossfade'] * 1000)} ms crossfade at every join.</p></details>"""


def review_card(project: Path) -> str:
    path = project / "review.json"
    if not path.exists():
        return ""
    rv = fix_text(project, json.loads(path.read_text()))
    rows = []
    for j in rv["joins"]:
        last = j.get("second") or j["first"]
        if j["status"] == "clean":
            pill = '<span class="pill g">Clean</span>'
        elif j["status"] == "fixed":
            pill = f'<span class="pill a">Fixed: {E(j["first"]["verdict"])}</span>'
        else:
            pill = f'<span class="pill y">Check: {E(last["verdict"])}</span>'
        rows.append(f'<li><span class="num">Join {j["join"]} · {clock(j["cut_time"])}</span>{pill}'
                    f'<span class="w">...{E(j["before"])} <b>|</b> {E(j["after"])}... '
                    f'<br>{E(last.get("note", ""))}</span></li>')
    fixed = f", {rv['fixed']} nudged and fixed" if rv["fixed"] else ""
    flagged = f", {rv['flagged']} to check by ear" if rv["flagged"] else ""
    return f"""<div class="card"><h2>Gemini review <small>{rv['clean']} of {len(rv['joins'])} joins clean{fixed}{flagged}</small></h2>
<ul class="joins">{''.join(rows)}</ul>
<p class="small">Gemini Flash listened to 3 seconds around every join: clipped word, double word or audible jump. About ${rv['cost_usd']:.2f} for the whole review.</p></div>"""


def premiere_card() -> str:
    return """<div class="card prem"><div><h2 style="margin:0">Open in Premiere</h2>
<p>In Premiere: File, Import, pick chain-cut-premiere.xml. Every cut sits on the raw file, so you can still slide it.</p></div>
<a class="btn primary" href="media/chain-cut-premiere.xml" download>Download chain-cut-premiere.xml</a></div>"""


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
    ticks = "".join(f"<span>{clock(raw_len * i / 6)}</span>" for i in range(7))
    body = f"""<div class="card">
<div class="duo">
<div><div class="lab bad">Raw take · {clock(raw_len)}</div><video src="media/chain-raw.mp4" controls playsinline preload="auto"></video></div>
<div><div class="lab good">Claude's cut · {clock(cut_len)}</div><video src="media/chain-1-cut.mp4" controls playsinline preload="auto"></video></div>
</div>
<div class="wave"><img src="media/chain-waveform.png" alt="Sound wave of the raw take with the removed parts shaded">
<div class="scale">{ticks}</div>
<div class="key"><span><i style="background:#3a3935"></i>Kept</span><span><i style="background:#c96442"></i>Cut: retakes, false starts, dead air</span></div></div>
<div class="nums">
<div><div class="big">{clock(raw_len)}</div><div class="label">raw take</div></div>
<div><div class="big">{clock(cut_len)}</div><div class="label">after the cut</div></div>
<div><div class="big">{cuts['removed_count']}</div><div class="label">pieces cut out</div></div>
</div></div>
{review_card(project)}
{premiere_card()}
{cut_list(cuts)}"""
    out = OUT / "1-cut.html"
    html_page = page("Raw take cut", "Step 1 · Install + cut", 'Cut, checked, in <span class="hl">Premiere</span>',
                     f"Installed HyperFrames. {cuts.get('transcriber', 'Whisper').split()[0]} timed every word, Claude cut the retakes, Gemini listened to every join.",
                     f"{spoken_length(raw_len)} became {spoken_length(cut_len)}, and it opens in Premiere so you keep control.", body)
    out.write_text(html_page.replace("</style>", EXTRA + "</style>", 1))
    return out


if __name__ == "__main__":
    proj = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "projects" / "chain"
    print(build(proj.resolve()))
