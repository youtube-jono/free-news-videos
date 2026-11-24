"""Builds the glanceable output pages for stages 0, 1, 4 and 5 (2 and 3 have their own builders).
Every page: a kicker, a serif h1 with one terracotta word, two plain lines (what it did, why), the main card, one dropdown.
Run: python3 code/pages.py   Reads context/channel.md for nothing secret; posts come from library/publish.json if present."""
import html, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
CSS = (ROOT / "code" / "kit.css").read_text()
E = html.escape
EXTRA = """
.wrap{max-width:1180px;margin:0 auto;padding:0 var(--gutter) 80px}
video{width:100%;border-radius:14px;background:#000;display:block}
.phone{max-width:340px;margin:0 auto}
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
@media(max-width:860px){.vs{grid-template-columns:1fr}.steps li{grid-template-columns:36px 1fr}}
"""


def page(title, kicker, h1, what, why, body):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><style>{CSS}{EXTRA}</style></head><body><main class="wrap">
<div class="view-head" style="display:block"><div class="kicker">{E(kicker)}</div><h1>{h1}</h1>
<p>{E(what)}<br>{E(why)}</p></div>
{body}
</main><script>document.querySelectorAll("[data-copy]").forEach(b=>b.addEventListener("click",async()=>{{const l=b.textContent;try{{await navigator.clipboard.writeText(b.dataset.copy);b.textContent="Copied"}}catch(e){{b.textContent="Select and copy"}}setTimeout(()=>b.textContent=l,1400)}}));</script></body></html>"""


STAGES = [
    ("Install + the before", "Install HyperFrames and turn my short into a video with captions", "1-before.html", "The plain version, before any style."),
    ("Library", "Download every motion graphic from prompt-motion.com into a library I can star and remove", "http://127.0.0.1:8792/2-library.html", "240 motion graphics. You star the keepers."),
    ("Cut the raw take", "Cut this raw recording with WhisperX, have Gemini review every cut, then open it in Premiere", "3-cut.html", "Claude cuts from the words and the sound wave."),
    ("The after", "Edit my short with the motion graphics I starred", "4-after.html", "Same footage, with the library."),
    ("Animations", "Add animations on the key words: a circle, a hover and a highlight", "4-after.html", "Three effects that point at the key word."),
    ("Sound + music", "Add sound effects on every graphic and a Suno music track under the edit", "4-after.html", "Whooshes, pops and one music track."),
    ("Post it", "Write the captions and schedule this short to TikTok, Instagram, X and YouTube Shorts with Blotato", "5-post.html", "Captions per platform, your go first."),
]


def start_here():
    rows = "".join(
        f'<li><div class="n">{i}</div><div><div class="t">{E(t)}</div><div class="prompt">{E(p)}</div><div class="d">{E(d)}</div></div>'
        f'<a class="btn" href="{E(href)}">Open</a></li>' for i, (t, p, href, d) in enumerate(STAGES, 1))
    body = f"""<div class="card"><h2>The seven prompts</h2><ol class="steps">{rows}</ol></div>
<details class="card"><summary>Install in one minute</summary>
<ol><li>Install Node 22 and ffmpeg (<span class="var">brew install node ffmpeg</span>).</li>
<li>Open this folder in Claude Code.</li><li>Type prompt 1. Claude installs HyperFrames and renders your first video.</li>
<li>For the library page, run <span class="var">python3 code/serve.py</span> once.</li></ol>
<p class="small">Everything runs free on your computer. The AI avatar (HeyGen) is the only paid, optional step.</p></details>"""
    return page("Start here", "Start here · Free video editing with Claude Code", 'Edit your shorts <span class="hl">free</span>',
                "Seven plain prompts take a raw talking-head take to a finished, posted short.",
                "Open each step below to see what it made.", body)


def before():
    body = """<div class="vs"><div class="card"><div class="lab bad">The before</div><div class="phone"><video src="media/before-9x16.mp4" controls playsinline preload="metadata"></video></div></div>
<div class="card"><h2>What one plain prompt gives you</h2><p class="muted">Your face, white captions, a title. It works, but nobody stops scrolling for it.</p>
<p class="muted">This is the baseline. Every step after this makes it better.</p>
<p class="small">HyperFrames 0.9.72 · rendered on this Mac in 38 seconds · $0</p></div></div>"""
    return page("The before", "Step 1 · Install + the before", 'The <span class="hl">before</span>',
                "Installed HyperFrames and turned your short into a captioned video with one plain prompt.",
                "This is the AI slop version we're about to fix.", body)


def after():
    body = """<div class="vs"><div class="card"><div class="lab bad">Before</div><div class="phone"><video src="media/before-9x16.mp4" controls playsinline preload="metadata"></video></div></div>
<div class="card"><div class="lab good">After</div><div class="phone"><video src="media/after-9x16.mp4" controls playsinline preload="metadata"></video></div></div></div>
<details class="card" style="margin-top:24px"><summary>What changed</summary><ul>
<li>Every line has a graphic that shows what you're saying: a 3D ring of real examples, a tier board, the repo card.</li>
<li>Prompt Motion style: one moving thing at a time, a marker on the key word.</li>
<li>Captions in your style, every cut covered, a comment call to action at the end.</li>
<li>Same footage and the same free tools. Made with HyperFrames on 14 Nov.</li></ul></details>"""
    return page("Before vs after", "Step 4 · The after", 'Same footage, <span class="hl">after</span>',
                "Edited your short with the motion graphics you starred from the library.",
                "Play both. Same face, same words, same $0.", body)


def post():
    f = ROOT / "library" / "publish.json"
    posts = json.loads(f.read_text())["posts"] if f.exists() else []
    names = {"tiktok": "TikTok", "instagram": "Instagram", "youtube": "YouTube Shorts", "twitter": "X"}
    cards = "".join(
        f'<div class="card"><h2>{E(names.get(p["platform"], p["platform"]))}'
        + (f' <small><a href="{E(p["submission"]["publicUrl"])}">live post</a></small>' if p.get("submission", {}).get("publicUrl") else "")
        + "</h2>" + (f'<p class="t"><b>{E(p["title"])}</b></p>' if p.get("title") else "")
        + f'<div class="post">{E(p["text"])}</div><p><button class="btn" data-copy="{E(p["text"])}">Copy caption</button></p></div>'
        for p in posts)
    body = f"""<div class="grid-2">{cards or '<div class="card">No captions yet.</div>'}</div>
<details class="card" style="margin-top:24px"><summary>How it posts</summary><ul>
<li>One caption per platform, written for how each one works.</li>
<li>Blotato schedules all four at 11am Toronto, each with its own render.</li>
<li>Nothing goes out until you say go. This short already went live on 14 Nov.</li></ul></details>"""
    return page("Post plan", "Step 5 · Post it", 'Post it <span class="hl">everywhere</span>',
                "Wrote a caption for TikTok, Instagram, X and YouTube Shorts and lined up the schedule in Blotato.",
                "One prompt, four platforms. You press go.", body)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, fn in [("0-start-here", start_here), ("1-before", before), ("4-after", after), ("5-post", post)]:
        (OUT / f"{name}.html").write_text(fn())
    print("wrote 4 pages")
