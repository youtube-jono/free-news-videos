"""Render every library element to its own preview clip, then build the gallery page.

Usage: python3 code/render_library.py [element ...]
Reads library/elements.json (name -> file, duration, variables, background).
Writes outputs/library/<name>.mp4 and outputs/2-library.html.
"""
import json, subprocess, sys, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "library"
OUT = ROOT / "outputs" / "library"

HOST = """<!doctype html><html lang="en"><head><meta charset="UTF-8" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>html,body{{font-family:Inter,sans-serif;margin:0;width:{w}px;height:{h}px;overflow:hidden;background:{bg}}}
#root{{position:relative;width:100%;height:100%;--font-display:Inter,sans-serif;--fg:#ffffff}}
#bgimg{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}</style></head>
<body><div id="root" data-composition-id="preview" data-start="0" data-duration="{d}" data-width="{w}" data-height="{h}">
{bgimg}
<div id="el" class="clip" data-start="0" data-duration="{d}" data-track-index="1" data-track-kind="graphics"
 data-composition-src="{src}" data-variable-values='{vars}' style="position:absolute;inset:0"></div>
</div>{slot}<div style="position:absolute;opacity:0;font-family:Inter;font-weight:900">Aa<b>Aa</b><span style="font-weight:400">Aa</span></div><script>const tl=gsap.timeline({{paused:true}});window.__timelines["preview"]=tl;</script></body></html>"""


def render(name, spec):
    w, h = spec.get("size", [1920, 1080])
    bgimg = ""
    if spec.get("bg_image"):
        bgimg = f'<img id="bgimg" class="clip" data-start="0" data-duration="{spec["duration"]}" data-track-index="0" src="{spec["bg_image"]}" />'
    host = LIB / f"preview-{name}.html"
    host.write_text(HOST.format(w=w, h=h, d=spec["duration"], src=spec["file"],
                                bg=spec.get("bg", "#0b0b0f"), bgimg=bgimg,
                                vars=html.escape(json.dumps(spec.get("vars", {})), quote=True),
                                slot=spec.get("slot", "")))
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{name}.mp4"
    r = subprocess.run(["npx", "hyperframes", "render", "-c", host.name, "--quality", "draft",
                        "-o", str(out)], cwd=LIB, capture_output=True, text=True)
    host.unlink(missing_ok=True)
    ok = r.returncode == 0 and out.exists() and out.stat().st_size > 10_000
    print(("OK  " if ok else "FAIL") + f" {name}" + ("" if ok else "\n" + r.stdout[-800:] + r.stderr[-800:]))
    return ok


def gallery(elements):
    cards = "\n".join(
        f'<div class="card"><video src="library/{n}.mp4" autoplay muted loop playsinline></video>'
        f'<h3>{html.escape(s["label"])}</h3><p>{html.escape(s["use"])}</p></div>'
        for n, s in elements.items() if (OUT / f"{n}.mp4").exists())
    page = f"""<!doctype html><html><head><meta charset="utf-8"><title>News video library</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{{font-family:Figtree,system-ui,sans-serif;background:#f8f9fb;color:#1b1b1b;margin:0;padding:48px 24px}}
h1{{font-size:52px;letter-spacing:-.03em;margin:0 0 6px}} .sub{{color:#555;margin:0 0 32px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:24px}}
.card{{background:#fff;border-radius:24px;box-shadow:0 20px 60px rgba(0,0,0,.08);padding:14px}}
video{{width:100%;border-radius:14px;background:#000;aspect-ratio:16/9;object-fit:contain}}
h3{{margin:12px 6px 4px;font-size:20px}} p{{margin:0 6px 8px;color:#555;font-size:15px}}</style></head>
<body><h1>Your news video library</h1><p class="sub">{len(elements)} reusable elements. Free, rendered on this computer. /edit picks from these.</p>
<div class="grid">{cards}</div></body></html>"""
    (ROOT / "outputs" / "2-library.html").write_text(page)


if __name__ == "__main__":
    elements = json.loads((LIB / "elements.json").read_text())
    names = sys.argv[1:] or list(elements)
    results = [render(n, elements[n]) for n in names]
    gallery(elements)
    sys.exit(0 if all(results) else 1)
