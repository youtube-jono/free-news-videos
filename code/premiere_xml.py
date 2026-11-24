#!/usr/bin/env python3
"""Write the cut as a Premiere Pro sequence (FCP 7 XML).

usage: .venv/bin/python code/premiere_xml.py [projects/chain] [--out outputs/media/chain-cut-premiere.xml]

Every kept range in cuts.json becomes one clip on V1 and A1, back to back,
pointing at the raw file itself (nothing re-encoded), so every cut can still
be slid in Premiere. In Premiere: File > Import, pick the .xml, open the
sequence. The XML writer is the one /youtube-editing uses (build_xml.py).
"""
import json
import sys
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).parent))
import cut_audio  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def media_info(path: Path) -> dict:
    info = json.loads(cut_audio.run(["ffprobe", "-v", "error", "-show_entries",
                                     "format=duration:stream=codec_type,width,height,r_frame_rate,sample_rate,channels",
                                     "-of", "json", str(path)]).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), {})
    num, den = (int(x) for x in v["r_frame_rate"].split("/"))
    return {"path": str(path), "name": path.name, "duration": float(info["format"]["duration"]),
            "fps": num / den, "width": v["width"], "height": v["height"],
            "audio_channels": int(a.get("channels", 0)), "audio_rate": int(a.get("sample_rate", 48000))}


def rate_xml(fps: float) -> str:
    base = round(fps)
    ntsc = "TRUE" if abs(fps - base) > 0.01 else "FALSE"
    return f"<rate><timebase>{base}</timebase><ntsc>{ntsc}</ntsc></rate>"


def file_xml(m: dict, defined: set) -> str:
    if "f" in defined:
        return '<file id="file-1"/>'
    defined.add("f")
    url = "file://localhost" + quote(m["path"])
    audio = ""
    if m["audio_channels"]:
        audio = (f"<audio><samplecharacteristics><depth>16</depth><samplerate>{m['audio_rate']}"
                 f"</samplerate></samplecharacteristics><channelcount>{m['audio_channels']}"
                 f"</channelcount></audio>")
    return (f'<file id="file-1"><name>{escape(m["name"])}</name><pathurl>{escape(url)}</pathurl>'
            f'{rate_xml(m["fps"])}<duration>{round(m["duration"] * m["fps"])}</duration>'
            f'<timecode>{rate_xml(m["fps"])}<string>00:00:00:00</string><frame>0</frame>'
            f'<displayformat>NDF</displayformat></timecode>'
            f'<media><video><samplecharacteristics>{rate_xml(m["fps"])}<width>{m["width"]}</width>'
            f'<height>{m["height"]}</height><pixelaspectratio>square</pixelaspectratio>'
            f'<fielddominance>none</fielddominance></samplecharacteristics></video>{audio}</media></file>')


def clipitem(cid: str, kind: str, c: dict, m: dict, defined: set, links: str, track: int) -> str:
    src = (f"<sourcetrack><mediatype>audio</mediatype><trackindex>{track}</trackindex></sourcetrack>"
           if kind == "audio" else "")
    return (f'<clipitem id="{cid}"><masterclipid>masterclip-1</masterclipid>'
            f'<name>{escape(m["name"])}</name><enabled>TRUE</enabled>'
            f'<duration>{round(m["duration"] * m["fps"])}</duration>{rate_xml(m["fps"])}'
            f'<start>{c["start"]}</start><end>{c["end"]}</end><in>{c["in"]}</in><out>{c["out"]}</out>'
            f'{file_xml(m, defined)}{src}{links}</clipitem>')


def sequence_xml(name: str, clips: list, m: dict) -> str:
    defined, vtrack, atrack = set(), [], []
    for i, c in enumerate(clips, 1):
        vid, aid = f"v{i}", f"a{i}"
        links = (f"<link><linkclipref>{vid}</linkclipref><mediatype>video</mediatype>"
                 f"<trackindex>1</trackindex><clipindex>{i}</clipindex></link>"
                 f"<link><linkclipref>{aid}</linkclipref><mediatype>audio</mediatype>"
                 f"<trackindex>1</trackindex><clipindex>{i}</clipindex><groupindex>1</groupindex></link>")
        vtrack.append(clipitem(vid, "video", c, m, defined, links, 1))
        if m["audio_channels"]:
            atrack.append(clipitem(aid, "audio", c, m, defined, links, 1))
    fps = m["fps"]
    return (f'<sequence id="sequence-1"><name>{escape(name)}</name>'
            f'<duration>{clips[-1]["end"]}</duration>{rate_xml(fps)}'
            f'<timecode>{rate_xml(fps)}<string>00:00:00:00</string><frame>0</frame>'
            f'<displayformat>NDF</displayformat></timecode><media>'
            f'<video><format><samplecharacteristics>{rate_xml(fps)}<width>{m["width"]}</width>'
            f'<height>{m["height"]}</height><pixelaspectratio>square</pixelaspectratio>'
            f'<fielddominance>none</fielddominance></samplecharacteristics></format>'
            f'<track>{"".join(vtrack)}</track></video>'
            f'<audio><numOutputChannels>2</numOutputChannels><format><samplecharacteristics>'
            f'<depth>16</depth><samplerate>{m["audio_rate"]}</samplerate>'
            f'</samplecharacteristics></format><track>{"".join(atrack)}</track></audio></media></sequence>')


def build(project: Path, out: Path) -> Path:
    cuts = json.loads((project / "cuts.json").read_text())
    raw = Path(cuts["source"])
    m = media_info(raw)
    fps, pos, clips = m["fps"], 0, []
    for k in cuts["kept"]:
        a, b = round(k["start"] * fps), round(k["end"] * fps)
        clips.append({"in": a, "out": b, "start": pos, "end": pos + b - a})
        pos += b - a
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4">'
           f'{sequence_xml("Claude cut", clips, m)}</xmeml>\n')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(xml)
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    dst = ROOT / "outputs" / "media" / "chain-cut-premiere.xml"
    if "--out" in args:
        i = args.index("--out")
        dst = Path(args[i + 1])
        del args[i:i + 2]
    proj = Path(args[0]) if args else ROOT / "projects" / "chain"
    print(build(proj.resolve(), dst.resolve()))
