"""Writes index.html for the Gemini 4 Neon short (1080x1920) from transcript.json.

Scenes follow the script beats; captions are written as static HTML groups so
every timed element lives in the file (HyperFrames editability rule).
Run: python3 build.py  (then npx hyperframes check / render)
"""
import json, html
from pathlib import Path

HERE = Path(__file__).parent
W, H = 1080, 1920
DUR = 40.0
words = json.loads((HERE / "transcript.json").read_text())

# ---- scenes: (id, start, end) ------------------------------------------
SCENES = [("hook", 0, 4.95), ("frontier", 4.95, 10.45), ("price", 10.45, 14.05),
          ("cheaper", 14.05, 19.55), ("context", 19.55, 25.95), ("fab", 25.95, 29.55),
          ("live", 29.55, 35.25), ("payoff", 35.25, DUR)]
S = {k: (a, b) for k, a, b in SCENES}


def mount(id_, src, start, dur, box, vars_):
    x, y, w, h = box
    v = html.escape(json.dumps(vars_), quote=True)
    return (f'<div id="{id_}" class="clip" data-start="{start}" data-duration="{dur:.2f}" '
            f'data-track-index="2" data-track-kind="graphics" data-composition-src="{src}" '
            f'data-composition-id="{Path(src).stem}" '
            f"data-variable-values='{v}' style=\"position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px\"></div>")


def card(id_, img, start, dur, top, width=980, cls="shot", hl=None):
    hls = "left:%s;top:%s;width:%s;height:%s" % hl if hl else "display:none"
    from PIL import Image
    iw, ih = Image.open(HERE / "assets" / img).size
    height = round(width * ih / iw)
    return (f'<div id="{id_}" class="clip {cls}" data-start="{start}" data-duration="{dur:.2f}" data-track-index="1" '
            f'style="top:{top}px;width:{width}px;height:{height}px;left:{(W-width)//2}px"><img src="assets/{img}" alt="" />'
            f'<div class="hl" id="{id_}-hl" style="{hls}"></div></div>')


def chip(id_, text, start, end, top, left):
    return (f'<div id="{id_}" class="clip chip" data-start="{start:.2f}" data-duration="{end-start:.2f}" '
            f'data-track-index="3" style="top:{top}px;left:{left}px">{text}</div>')


els, tweens = [], []

# hook: headline + neon sign
a, b = S["hook"]
els.append(f'<div id="hook-title" class="clip slam" data-start="{a}" data-duration="{b-a:.2f}" data-track-index="3" style="top:190px">Google just dropped<br><span class="accent">Gemini 4 Neon</span></div>')
els.append(card("hook-sign", "neon-sign.png", a, b - a, 560))
tweens.append('tl.fromTo("#hook-sign img",{scale:1.0},{scale:1.12,duration:%.2f,ease:"none"},%.2f);' % (b - a, a))

# frontier: article header card, highlight sweeps the subtitle
a, b = S["frontier"]
els.append(f'<div id="frontier-kicker" class="clip kicker" data-start="{a}" data-duration="{b-a:.2f}" data-track-index="3" style="top:300px">Google says</div>')
els.append(card("frontier-card", "crop-article.png", a, b - a, 420, hl=("14%", "50%", "50%", "14%")))
tweens.append('tl.fromTo("#frontier-card-hl",{scaleX:0},{scaleX:1,duration:0.6,ease:"power3.out"},%.2f);' % 6.4)

# price: count-up + price sentence card
a, b = S["price"]
els.append(mount("price-count", "compositions/components/count-up.html", a, b - a, (0, 120, 1080, 560),
                 {"start": 0, "end": 3, "prefix": "$", "suffix": "", "accent": "blue", "exit": "none"}))
els.append(f'<div id="price-unit" class="clip kicker" data-start="{a}" data-duration="{b-a:.2f}" data-track-index="3" style="top:640px">per million input tokens</div>')
els.append(card("price-card", "crop-price.png", a, b - a, 760, hl=("20%", "4%", "52%", "46%")))
tweens.append('tl.fromTo("#price-card-hl",{scaleX:0},{scaleX:1,duration:0.5,ease:"power3.out"},%.2f);' % 11.3)

# cheaper: bar chart
a, b = S["cheaper"]
els.append(f'<div id="cheaper-kicker" class="clip big" data-start="{a}" data-duration="{b-a:.2f}" data-track-index="3" style="top:200px"><span class="accent">32%</span> cheaper</div>')
els.append(f'<div id="cheaper-sub" class="clip kicker" data-start="{a}" data-duration="{b-a:.2f}" data-track-index="3" style="top:350px">cost per task vs Gemini 4 Carbon</div>')
els.append(mount("cheaper-chart", "compositions/components/chart-story.html", a + 0.3, b - a - 0.3, (40, 430, 1000, 780),
                 {"type": "bars", "data": "100, 68", "labels": "Carbon, Neon", "emphasize": "1", "unit": "", "accent": "blue", "exit": "none"}))

# context: 1M tokens + chips
a, b = S["context"]
els.append(f'<div id="ctx-big" class="clip big" data-start="{a}" data-duration="{b-a:.2f}" data-track-index="3" style="top:260px"><span class="accent">1,000,000</span></div>')
els.append(f'<div id="ctx-sub" class="clip kicker" data-start="{a}" data-duration="{b-a:.2f}" data-track-index="3" style="top:420px">tokens at once</div>')
for i, (t, s0) in enumerate([("Spreadsheets", 22.5), ("PDFs", 23.65), ("Video", 24.5)]):
    els.append(chip(f"ctx-chip{i}", t, s0, b, 560 + i * 150, 270))

# fab: marker highlight on light card + source line
a, b = S["fab"]
els.append(f'<div id="fab-title" class="clip slam" data-start="{a}" data-duration="{b-a:.2f}" data-track-index="3" style="top:260px;font-size:120px">Its <span id="fab-word" class="mark">lowest</span><br>fabrication<br>rate yet</div>')
els.append(card("fab-card", "crop-fab.png", a, b - a, 800))

# live: rollout sentence + pills
a, b = S["live"]
els.append(f'<div id="live-kicker" class="clip big" data-start="{a}" data-duration="{b-a:.2f}" data-track-index="3" style="top:220px">Live <span class="accent">today</span></div>')
els.append(card("live-card", "crop-live.png", a, b - a, 400))
for i, (t, s0) in enumerate([("Gemini API", 31.3), ("AI Studio", 32.5), ("Antigravity", 33.75)]):
    els.append(chip(f"live-chip{i}", t, s0, b, 640 + i * 150, 270))

# payoff
a, b = S["payoff"]
els.append(f'<div id="payoff-title" class="clip slam" data-start="{a}" data-duration="{b-a:.2f}" data-track-index="3" style="top:420px;font-size:150px">Your AI bill<br>just got<br><span class="accent">smaller</span></div>')

# scene entrances (cards, kickers, chips)
tweens.append('tl.from("#hook-title",{opacity:0,scale:1.5,duration:0.4,ease:"expo.out"},0.05);')
tweens.append('tl.from("#payoff-title",{opacity:0,scale:1.5,duration:0.4,ease:"expo.out"},35.3);')
tweens.append('tl.from("#fab-title",{opacity:0,y:60,duration:0.45,ease:"expo.out"},26.0);')
tweens.append('tl.fromTo("#fab-word",{backgroundSize:"0% 100%"},{backgroundSize:"100% 100%",duration:0.5,ease:"power3.out"},27.4);')
for sel, t in [("#hook-sign", 0.3), ("#frontier-card", 5.1), ("#frontier-kicker", 5.0), ("#price-unit", 10.9),
               ("#price-card", 10.7), ("#cheaper-kicker", 14.1), ("#cheaper-sub", 14.3), ("#ctx-big", 19.6),
               ("#ctx-sub", 19.9), ("#fab-card", 26.4), ("#live-kicker", 29.6), ("#live-card", 29.9)]:
    tweens.append('tl.from("%s",{opacity:0,y:50,duration:0.45,ease:"expo.out"},%.2f);' % (sel, t))
for i, t in enumerate([22.5, 23.65, 24.5]):
    tweens.append('tl.from("#ctx-chip%d",{opacity:0,x:-80,duration:0.35,ease:"expo.out"},%.2f);' % (i, t))
for i, t in enumerate([31.3, 32.5, 33.75]):
    tweens.append('tl.from("#live-chip%d",{opacity:0,x:-80,duration:0.35,ease:"expo.out"},%.2f);' % (i, t))

# ---- captions: groups of up to 3 words, active word turns blue -----------
groups, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) == 3 or w["text"].endswith((".", ",")):
        groups.append(cur); cur = []
if cur:
    groups.append(cur)
cap = []
for gi, g in enumerate(groups):
    start = g[0]["start"]
    nxt = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else DUR
    end = min(g[-1]["end"] + 0.6, nxt)
    spans = "".join(f'<span id="w{gi}_{j}">{html.escape(w["text"])}</span> ' for j, w in enumerate(g))
    cap.append(f'<div id="cap{gi}" class="clip cap" data-start="{start:.2f}" data-duration="{end-start:.2f}" data-track-index="5">{spans.strip()}</div>')
    tweens.append('tl.from("#cap%d",{opacity:0,y:24,scale:0.92,duration:0.18,ease:"expo.out"},%.2f);' % (gi, start))
    for j, w in enumerate(g):
        tweens.append('tl.to("#w%d_%d",{color:"#ffffff",backgroundColor:"#3b6ffd",duration:0.06},%.2f);' % (gi, j, w["start"]))
        tweens.append('tl.to("#w%d_%d",{backgroundColor:"rgba(59,111,253,0)",duration:0.08},%.2f);' % (gi, j, w["end"]))

page = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
:root {{ --ground:#0b0b0f; --ink:#ffffff; --accent:#3b6ffd; --font-display:Inter, sans-serif; --fg:#ffffff; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:var(--ground); font-family:Inter, sans-serif; }}
#root {{ position:relative; width:100%; height:100%; background:radial-gradient(1200px 900px at 50% 30%, #13204a 0%, var(--ground) 60%); }}
.shot {{ position:absolute; border-radius:28px; overflow:hidden; box-shadow:0 30px 90px rgba(0,0,0,.55); background:#fff; }}
.shot img {{ display:block; width:100%; }}
.hl {{ position:absolute; background:rgba(59,111,253,.28); border-bottom:6px solid #3b6ffd; transform-origin:left center; transform:scaleX(0); mix-blend-mode:multiply; }}
.kicker {{ position:absolute; left:0; width:100%; text-align:center; color:#c9d4ff; font-size:46px; font-weight:700; letter-spacing:-.01em; }}
.big {{ position:absolute; left:0; width:100%; text-align:center; color:#fff; font-size:128px; font-weight:900; letter-spacing:-.04em; }}
.accent {{ color:var(--accent); }}
.slam {{ position:absolute; left:40px; width:1000px; text-align:center; color:#fff; font-size:104px; font-weight:900; line-height:1.02; letter-spacing:-.045em; }}
.mark {{ background-image:linear-gradient(#3b6ffd,#3b6ffd); background-repeat:no-repeat; background-size:0% 100%; padding:0 14px; border-radius:16px; }}
.chip {{ position:absolute; width:540px; padding:28px 36px; border-radius:24px; background:#ffffff; color:#1b1b1b; font-size:54px; font-weight:900; letter-spacing:-.02em; box-shadow:0 20px 60px rgba(0,0,0,.4); border-left:14px solid #3b6ffd; }}
.panel {{ position:absolute; left:40px; top:200px; width:1000px; height:540px; border-radius:32px; background:#f8f9fb; }}
.cap {{ position:absolute; left:90px; width:900px; top:1180px; text-align:center; color:#fff; font-size:78px; font-weight:900; line-height:1.15; letter-spacing:-.02em; text-shadow:0 6px 24px rgba(0,0,0,.6); }}
.cap span {{ padding:0 10px; border-radius:14px; }}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}" data-fps="30">
<audio id="vo" class="clip" data-start="0" data-duration="{DUR}" data-track-index="0" src="assets/voice.wav"></audio>
{chr(10).join(els)}
{chr(10).join(cap)}
</div>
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
