"""Writes index.html for the Gemini 4 Neon 16:9 cut (1920x1080) from transcript.json.

Uses library blocks: ui-focus-zoom (real page push-in), count-up, chart-story,
news-ticker and lower-third-bild. Captions are static HTML groups.
Run: python3 build.py  (then npx hyperframes check / render)
"""
import json, html
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
W, H, DUR = 1920, 1080, 40.0
words = json.loads((HERE / "transcript.json").read_text())
S = {"hook": (0, 4.95), "frontier": (4.95, 10.45), "price": (10.45, 14.05), "cheaper": (14.05, 19.55),
     "context": (19.55, 25.95), "fab": (25.95, 29.55), "live": (29.55, 35.25), "payoff": (35.25, DUR)}
els, tweens = [], []


def mount(id_, src, start, dur, box, vars_=None):
    x, y, w, h = box
    v = html.escape(json.dumps(vars_ or {}), quote=True)
    return (f'<div id="{id_}" class="clip" data-start="{start}" data-duration="{dur:.2f}" data-track-index="2" '
            f'data-track-kind="graphics" data-composition-src="{src}" data-composition-id="{Path(src).stem}" '
            f"data-variable-values='{v}' style=\"position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px\"></div>")


def card(id_, img, start, dur, left, top, width, hl=None):
    iw, ih = Image.open(HERE / "assets" / img).size
    hls = "left:%s;top:%s;width:%s;height:%s" % hl if hl else "display:none"
    return (f'<div id="{id_}" class="clip shot" data-start="{start}" data-duration="{dur:.2f}" data-track-index="1" '
            f'style="left:{left}px;top:{top}px;width:{width}px;height:{round(width*ih/iw)}px"><img src="assets/{img}" alt="" />'
            f'<div class="hl" id="{id_}-hl" style="{hls}"></div></div>')


def text(id_, cls, start, end, style, body, track=3):
    return f'<div id="{id_}" class="clip {cls}" data-start="{start:.2f}" data-duration="{end-start:.2f}" data-track-index="{track}" style="{style}">{body}</div>'


def rise(sel, t, y=50):
    tweens.append('tl.from("%s",{opacity:0,y:%d,duration:0.45,ease:"expo.out"},%.2f);' % (sel, y, t))


# hook: neon sign full frame, title, lower third
a, b = S["hook"]
els.append(f'<div id="hook-bg" class="clip bg" data-start="{a}" data-duration="{b-a:.2f}" data-track-index="1"><img src="assets/neon-sign.png" alt="" /></div>')
tweens.append('tl.fromTo("#hook-bg img",{scale:1.0},{scale:1.1,duration:%.2f,ease:"none"},0);' % (b - a))
els.append(text("hook-title", "slam", a, b, "left:120px;top:110px;text-align:left", 'Google just dropped<br><span class="accent">Gemini 4 Neon</span>'))
tweens.append('tl.from("#hook-title",{opacity:0,scale:1.3,transformOrigin:"left top",duration:0.4,ease:"expo.out"},0.05);')
els.append(mount("hook-lt", "compositions/lower-third-bild.html", 1.2, b - 1.2, (0, 0, W, H),
                 {"TXT_MAIN_1_Line": "GOOGLE DEEPMIND", "TXT_SUB": "Announced Nov 18, 2026"}))

# frontier: real page push-in
a, b = S["frontier"]
els.append(mount("frontier-zoom", "compositions/components/ui-focus-zoom.html", a, b - a, (0, 0, W, H),
                 {"anchor_x": 50, "anchor_y": 27, "zoom": 1.9, "zoom_at": 1.0, "halo": "show", "accent": "blue", "exit": "none"}))

# price
a, b = S["price"]
els.append(mount("price-count", "compositions/components/count-up.html", a, b - a, (40, 120, 820, 600),
                 {"start": 0, "end": 3, "prefix": "$", "suffix": "", "accent": "blue", "exit": "none"}))
els.append(text("price-unit", "kicker", a, b, "left:40px;top:690px;width:820px", "per million input tokens"))
els.append(card("price-card", "crop-price.png", a, b - a, 860, 440, 980, hl=("20%", "4%", "52%", "46%")))
rise("#price-unit", 10.8); rise("#price-card", 10.7)
tweens.append('tl.fromTo("#price-card-hl",{scaleX:0},{scaleX:1,duration:0.5,ease:"power3.out"},11.3);')

# cheaper
a, b = S["cheaper"]
els.append(text("cheaper-title", "big", a, b, "left:120px;top:300px;width:760px;text-align:left", '<span class="accent">32%</span><br>cheaper'))
els.append(text("cheaper-sub", "kicker", a, b, "left:120px;top:640px;width:760px;text-align:left", "cost per task vs Gemini 4 Carbon"))
els.append(mount("cheaper-chart", "compositions/components/chart-story.html", a + 0.3, b - a - 0.3, (900, 140, 920, 760),
                 {"type": "bars", "data": "100, 68", "labels": "Carbon, Neon", "emphasize": "1", "unit": "", "accent": "blue", "exit": "none"}))
rise("#cheaper-title", 14.1); rise("#cheaper-sub", 14.3)

# context
a, b = S["context"]
els.append(text("ctx-big", "big", a, b, "left:0;top:170px;width:1920px", '<span class="accent">1,000,000</span> tokens'))
els.append(text("ctx-sub", "kicker", a, b, "left:0;top:350px;width:1920px", "read at once"))
rise("#ctx-big", 19.6); rise("#ctx-sub", 19.9)
for i, (t, s0) in enumerate([("Spreadsheets", 22.5), ("PDFs", 23.65), ("Video", 24.5)]):
    els.append(text(f"ctx-chip{i}", "chip", s0, b, f"left:{180+i*540}px;top:480px", t))
    rise(f"#ctx-chip{i}", s0, 60)

# fab
a, b = S["fab"]
els.append(text("fab-title", "slam", a, b, "left:120px;top:250px;width:800px;text-align:left",
                'Its <span id="fab-word" class="mark">lowest</span><br>fabrication<br>rate yet'))
els.append(card("fab-card", "crop-fab.png", a, b - a, 900, 430, 940))
rise("#fab-title", 26.0); rise("#fab-card", 26.4)
tweens.append('tl.fromTo("#fab-word",{backgroundSize:"0% 100%"},{backgroundSize:"100% 100%",duration:0.5,ease:"power3.out"},27.4);')

# live: page + news ticker
a, b = S["live"]
els.append(f'<div id="live-bg" class="clip bg" data-start="{a}" data-duration="{b-a:.2f}" data-track-index="1"><img src="assets/neon-blog-2.png" alt="" /></div>')
tweens.append('tl.fromTo("#live-bg img",{scale:1.25,yPercent:-6},{scale:1.35,yPercent:-8,duration:%.2f,ease:"none"},%.2f);' % (b - a, a))
els.append(mount("live-ticker", "compositions/news-ticker.html", a, b - a, (0, -240, W, H)))

# payoff
a, b = S["payoff"]
els.append(text("payoff-title", "slam", a, b, "left:0;top:250px;width:1920px;font-size:150px", 'Your AI bill just got<br><span class="accent">smaller</span>'))
tweens.append('tl.from("#payoff-title",{opacity:0,scale:1.4,duration:0.4,ease:"expo.out"},35.3);')

# captions
groups, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) == 4 or w["text"].endswith((".", ",")):
        groups.append(cur); cur = []
if cur:
    groups.append(cur)
cap = []
for gi, g in enumerate(groups):
    st = g[0]["start"]
    nxt = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else DUR
    en = min(g[-1]["end"] + 0.6, nxt)
    spans = " ".join(f'<span id="w{gi}_{j}">{html.escape(w["text"])}</span>' for j, w in enumerate(g))
    cap.append(f'<div id="cap{gi}" class="clip cap" data-start="{st:.2f}" data-duration="{en-st:.2f}" data-track-index="5">{spans}</div>')
    tweens.append('tl.from("#cap%d",{opacity:0,y:16,duration:0.16,ease:"expo.out"},%.2f);' % (gi, st))
    for j, w in enumerate(g):
        tweens.append('tl.to("#w%d_%d",{backgroundColor:"#3b6ffd",duration:0.06},%.2f);' % (gi, j, w["start"]))
        tweens.append('tl.to("#w%d_%d",{backgroundColor:"rgba(59,111,253,0)",duration:0.08},%.2f);' % (gi, j, w["end"] + 0.01))

page = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
:root {{ --ground:#0b0b0f; --accent:#3b6ffd; --font-display:Inter, sans-serif; --fg:#ffffff; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:var(--ground); font-family:Inter, sans-serif; }}
#root {{ position:relative; width:100%; height:100%; background:radial-gradient(1400px 800px at 50% 35%, #13204a 0%, var(--ground) 65%); }}
.bg {{ position:absolute; inset:0; overflow:hidden; }}
.bg img {{ width:100%; height:100%; object-fit:cover; }}
#hook-bg::after, #live-bg::after {{ content:""; position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,11,15,.85) 0%, rgba(11,11,15,.2) 45%, rgba(11,11,15,.7) 100%); }}
.shot {{ position:absolute; border-radius:24px; overflow:hidden; box-shadow:0 30px 90px rgba(0,0,0,.55); background:#fff; }}
.shot img {{ display:block; width:100%; }}
.hl {{ position:absolute; background:rgba(59,111,253,.28); border-bottom:5px solid #3b6ffd; transform-origin:left center; transform:scaleX(0); mix-blend-mode:multiply; }}
.kicker {{ position:absolute; text-align:center; color:#c9d4ff; font-size:44px; font-weight:700; }}
.big {{ position:absolute; text-align:center; color:#fff; font-size:150px; font-weight:900; line-height:1; letter-spacing:-.045em; }}
.slam {{ position:absolute; color:#fff; font-size:120px; font-weight:900; line-height:1.02; letter-spacing:-.045em; text-align:center; }}
.accent {{ color:var(--accent); }}
.mark {{ background-image:linear-gradient(#3b6ffd,#3b6ffd); background-repeat:no-repeat; background-size:0% 100%; padding:0 14px; border-radius:16px; }}
.chip {{ position:absolute; width:480px; padding:30px 36px; border-radius:24px; background:#fff; color:#1b1b1b; font-size:56px; font-weight:900; letter-spacing:-.02em; box-shadow:0 20px 60px rgba(0,0,0,.4); border-left:14px solid #3b6ffd; }}
.cap {{ position:absolute; left:160px; width:1600px; top:930px; text-align:center; color:#fff; font-size:58px; font-weight:900; letter-spacing:-.02em; text-shadow:0 4px 18px rgba(0,0,0,.7); }}
.cap span {{ padding:0 8px; border-radius:12px; }}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}" data-fps="30">
<audio id="vo" class="clip" data-start="0" data-duration="{DUR}" data-track-index="0" src="assets/voice.wav"></audio>
{chr(10).join(els)}
{chr(10).join(cap)}
</div>
<template data-slot="ui-focus-zoom-screen"><img src="assets/neon-blog.png" alt="" /></template>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tweens)}
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body></html>
"""
(HERE / "index.html").write_text(page)
print("wrote index.html,", len(els), "elements,", len(cap), "caption groups")
