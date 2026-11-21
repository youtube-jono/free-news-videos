"""The before: what one plain prompt gives you. Full-frame face, white captions, a plain title. No library.
Run: python3 build.py, then npx hyperframes render."""
import json, html
from pathlib import Path

HERE = Path(__file__).parent
W, H = 1080, 1920
words = json.loads((HERE / "transcript.json").read_text())
DUR = round(words[-1]["end"] + 0.4, 2)

groups, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) == 3 or w["text"].endswith((".", ",", "?")):
        groups.append(cur); cur = []
if cur:
    groups.append(cur)

caps = []
for i, g in enumerate(groups):
    st = g[0]["start"]
    en = groups[i + 1][0]["start"] if i + 1 < len(groups) else DUR
    text = html.escape(" ".join(w["text"] for w in g))
    caps.append(f'<div class="clip cap" data-start="{st:.2f}" data-duration="{en - st:.2f}" data-track-index="3">{text}</div>')

page = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:#000; font-family:Arial, sans-serif; }}
#root {{ position:relative; width:100%; height:100%; }}
#face {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }}
.title {{ position:absolute; top:220px; left:60px; right:60px; text-align:center; color:#fff; font-size:72px; font-weight:700; text-shadow:0 2px 6px #000; }}
.cap {{ position:absolute; bottom:420px; left:60px; right:60px; text-align:center; color:#fff; font-size:64px; font-weight:700; text-shadow:0 2px 6px #000; }}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}" data-fps="30">
<video id="face" class="clip" src="assets/a-roll.mp4" data-start="0" data-duration="{DUR}" data-track-index="1" data-has-audio="true" playsinline></video>
<div class="clip title" data-start="0" data-duration="3" data-track-index="2">Motion Graphics in Claude Code</div>
{chr(10).join(caps)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.from(".title", {{ opacity: 0, duration: 0.5 }}, 0);
window.__timelines["main"] = tl;
</script>
</body></html>
"""
(HERE / "index.html").write_text(page)
print("wrote index.html,", len(caps), "captions,", DUR, "s")
