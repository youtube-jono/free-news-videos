"""Builds the glanceable chain pages: 0 (start here), 2 (before), 4 (after), 5 (animations), 6 (sound) and the Suno prompts.
Page 1 is code/build_cut_page.py, page 3 is code/build_library_page.py.
Every step page is on camera: a kicker, a short h1 and the before and after videos. No steps, notes, prompts or dropdowns (Jono, 2026-11-29).
Run: python3 code/pages.py   Every video is outputs/media/chain-*.mp4 (projects/chain/build.py makes them)."""
import html, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
MUSIC = ROOT / "projects" / "chain" / "music"
CSS = (ROOT / "code" / "kit.css").read_text()
E = html.escape
EXTRA = """
.wrap{max-width:1180px;margin:0 auto;padding:0 var(--gutter) 80px}
video{width:100%;border-radius:14px;background:#000;display:block}
.phone{max-width:380px;margin:0 auto}
.vs{display:grid;grid-template-columns:1fr 1fr;gap:24px;align-items:start}
.lab{font-size:12px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;margin-bottom:10px}
.lab.bad{color:#b3261e}.lab.good{color:var(--good)}
.steps{display:grid;gap:12px;margin:0;padding:0;list-style:none}
.steps li{display:grid;grid-template-columns:44px 1fr auto;gap:14px;align-items:center;padding:14px 0;border-top:1px solid var(--line)}
.steps li:first-child{border-top:0}
.steps .n{font-family:var(--serif);font-size:28px;color:var(--accent)}
.steps .t{font-weight:600}.steps .d{color:var(--muted);font-size:15px}
.prompt{font-family:var(--mono);font-size:14px;background:var(--cream);border:1px solid var(--line);border-radius:10px;padding:10px 12px;margin-top:6px}
.post{white-space:pre-wrap;font-size:15px;line-height:1.6;background:var(--cream);border:1px solid var(--line);border-radius:12px;padding:16px 18px}
details.card summary{cursor:pointer;font-family:var(--serif);font-size:22px}
details.card[open] summary{margin-bottom:14px}
.stills{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.stills figure{margin:0}.stills img{width:100%;border-radius:12px;display:block;border:1px solid var(--line)}
.stills figcaption{font-size:13px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin-top:8px;text-align:center}
.vs>.card,.grid-3>.card{margin-top:0}
.grid-3{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:24px}
.vs.wide{grid-template-columns:400px 1fr}
.strip{width:100%;display:block;border-radius:12px;border:1px solid var(--line)}
@media(max-width:860px){.vs,.vs.wide{grid-template-columns:1fr}.steps li{grid-template-columns:36px 1fr}}
"""


def page(title, kicker, h1, body):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><style>{CSS}{EXTRA}</style></head><body><main class="wrap">
<div class="view-head" style="display:block"><div class="kicker">{E(kicker)}</div><h1>{h1}</h1></div>
{body}
</main><script>document.querySelectorAll("[data-copy]").forEach(b=>b.addEventListener("click",async()=>{{const l=b.textContent;try{{await navigator.clipboard.writeText(b.dataset.copy);b.textContent="Copied"}}catch(e){{b.textContent="Select and copy"}}setTimeout(()=>b.textContent=l,1400)}}));</script></body></html>"""


STEPS = [
    ("Install + cut", "Install HyperFrames, cut this to my best takes with WhisperX, check every cut with Gemini and open it in Premiere",
     "1-cut.html", "A 2-minute raw take becomes a clean cut, every join checked."),
    ("The before", "Turn the cut into a vertical 9:16 short with white captions, three words at a time", "2-before.html", "The plain version one prompt gives you."),
    ("Library", "Download every motion graphic from prompt-motion.com so I can star the ones I love and build a library I can reuse",
     "http://127.0.0.1:8792/3-library.html", "240 motion graphics. Star the keepers."),
    ("The after", "Add a graphic in the style of my starred ones above my face, on every line I say", "4-after.html", "Graphics on every line, nothing moving yet."),
    ("Animations", "Circle the Apify prices, lift the No market need row and highlight the honest Reddit lines, each on the word I say", "5-animations.html", "The moves that point at the key word."),
    ("Sound + music", "Write 3 Suno prompts for this short, then add a sound effect on every graphic and my Suno track quietly under my voice", "6-sound.html", "Three Suno prompts, then a sound on every graphic and the track under it."),
    ("Post it", "Write the captions and schedule this short to TikTok, Instagram, X and YouTube Shorts with Postiz", "https://github.com/gitroomhq/postiz-app", "Connect Postiz or Blotato once, then post everywhere."),
]


def vid(src, label, cls):
    return (f'<div class="card"><div class="lab {cls}">{label}</div><div class="phone">'
            f'<video src="media/{src}#t=1" controls playsinline preload="auto"></video></div></div>')


def pair(prev, prev_label, cur, cur_label, landscape_prev=False):
    left = (f'<div class="card"><div class="lab bad">{prev_label}</div><video src="media/{prev}#t=1" controls playsinline preload="auto"></video></div>'
            if landscape_prev else vid(prev, prev_label, "bad"))
    return f'<div class="vs">{left}{vid(cur, cur_label, "good")}</div>'


def start_here():
    rows = "".join(
        f'<li><div class="n">{i}</div><div><div class="t">{E(t)}</div><div class="prompt">{E(p)}</div><div class="d">{E(d)}</div></div>'
        f'<a class="btn" href="{E(href)}">Open</a></li>' for i, (t, p, href, d) in enumerate(STEPS, 1))
    body = f"""<div class="card"><h2>The seven prompts</h2><ol class="steps">{rows}</ol></div>
<details class="card"><summary>Install in one minute</summary>
<ol><li>Install Node 22 and ffmpeg (<span class="var">brew install node ffmpeg</span>).</li>
<li>Open this folder in Claude Code and type prompt 1. Claude installs HyperFrames and cuts your take.</li>
<li>For the library page, run <span class="var">python3 code/serve.py</span> once.</li></ol>
<p class="small">Every step builds on the one before, on the same footage. Everything runs free on your computer except Gemini's join review (about two cents).</p></details>"""
    return page("Start here", "Start here · Free video editing with Claude Code", 'One short, seven <span class="hl">prompts</span>', body)


def before():
    return page("The before", "Step 2 · The before", 'The plain <span class="hl">before</span>',
                pair("chain-1-cut.mp4", "Cut", "chain-2-before.mp4", "Before", landscape_prev=True))


def after():
    return page("Before vs after", "Step 4 · The after", 'Same footage, <span class="hl">after</span>',
                pair("chain-2-before.mp4", "Before", "chain-4-after.mp4", "After"))


def animations():
    return page("Animations", "Step 5 · Animations", 'Point at the <span class="hl">key word</span>',
                pair("chain-4-after.mp4", "Before", "chain-5-animated.mp4", "After"))


def sound():
    return page("Sound and music", "Step 6 · Sound + music", 'Every graphic gets a <span class="hl">sound</span>',
                pair("chain-5-animated.mp4", "Before", "chain-6-sound.mp4", "After"))


def suno():
    prompts = json.loads((MUSIC / "suno-prompts.json").read_text())
    cards = "".join(f'<div class="card"><h2>{E(p["name"])}</h2><div class="post">{E(p["style"])}</div>'
                    f'<p><button class="btn" data-copy="{E(p["style"])}">Copy prompt</button></p></div>' for p in prompts)
    return page("Suno prompts", "Copy and paste", 'Suno <span class="hl">prompts</span>', f'<div class="grid-3">{cards}</div>')


PAGES = [("0-start-here", start_here), ("2-before", before), ("4-after", after), ("5-animations", animations),
         ("6-sound", sound), ("suno-prompts", suno)]

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, fn in PAGES:
        (OUT / f"{name}.html").write_text(fn())
    print(f"wrote {len(PAGES)} pages")
