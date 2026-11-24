"""Builds the glanceable output pages for stages 0, 1, 4, 5 (post), 5-animations and 6-sound (2 and 3 have their own builders).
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
.stills{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.stills figure{margin:0}.stills img{width:100%;border-radius:12px;display:block;border:1px solid var(--line)}
.stills figcaption{font-size:13px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin-top:8px;text-align:center}
.vs.wide{grid-template-columns:400px 1fr}
.strip{width:100%;display:block;border-radius:12px;border:1px solid var(--line)}
@media(max-width:860px){.vs,.vs.wide{grid-template-columns:1fr}.steps li{grid-template-columns:36px 1fr}}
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
    ("Animations", "Add animations on the key words: a circle, a hover and a highlight", "5-animations.html", "Three effects that point at the key word."),
    ("Sound + music", "Add sound effects on every graphic and a Suno music track under the edit", "6-sound.html", "Whooshes, pops and one music track."),
    ("Post it", "Write the captions and schedule this short to TikTok, Instagram, X and YouTube Shorts with Postiz", "5-post.html", "Captions per platform, your go first."),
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
    body = """<div class="vs"><div class="card"><div class="lab bad">The before</div><div class="phone"><video src="media/before-heygen-9x16.mp4" controls playsinline preload="metadata"></video></div></div>
<div class="card"><h2>What one plain prompt gives you</h2><p class="muted">Your face, white captions, a title. It works, but nobody stops scrolling for it.</p>
<p class="muted">This is the baseline. Every step after this makes it better.</p>
<p class="small">HyperFrames 0.9.72 · rendered on this Mac · $0</p></div></div>"""
    return page("The before", "Step 1 · Install + the before", 'The <span class="hl">before</span>',
                "Installed HyperFrames and turned your HeyGen Avatar 6 short into a captioned video with one plain prompt.",
                "This is the AI slop version we're about to fix.", body)


def after():
    body = """<div class="vs"><div class="card"><div class="lab bad">Before</div><div class="phone"><video src="media/before-heygen-9x16.mp4" controls playsinline preload="metadata"></video></div></div>
<div class="card"><div class="lab good">After</div><div class="phone"><video src="media/after-heygen-9x16.mp4" controls playsinline preload="metadata"></video></div></div></div>
<details class="card" style="margin-top:24px"><summary>What changed</summary><ul>
<li>Every line has a graphic that shows what you're saying: the real HeyGen research page, the avatar side by side, the key words marked.</li>
<li>Prompt Motion style: one moving thing at a time, a marker on the key word.</li>
<li>Captions in your style, every cut covered, a comment call to action at the end.</li>
<li>Same footage and the same free tools. Made with HyperFrames on 24 Nov.</li></ul></details>"""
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
<li>Postiz (open source, free when you self-host it) schedules all four at 11am, each with its own render.</li>
<li>Nothing goes out until you say go. This short already went live on 14 Nov.</li></ul></details>"""
    return page("Post plan", "Step 7 · Post it", 'Post it <span class="hl">everywhere</span>',
                "Wrote a caption for TikTok, Instagram, X and YouTube Shorts and lined up the schedule in Postiz.",
                "One prompt, four platforms. You press go.", body)


def animations():
    stills = "".join(f'<figure><img src="media/anim-{k}.jpg" alt="{k} frame"><figcaption>{k}</figcaption></figure>'
                     for k in ("circle", "hover", "highlight"))
    body = f"""<div class="vs wide"><div class="card"><div class="lab good">The video</div><div class="phone"><video src="media/animations-9x16.mp4" poster="media/anim-highlight.jpg" controls playsinline preload="metadata"></video></div></div>
<div class="card"><h2>The three moves</h2><div class="stills">{stills}</div>
<p class="small" style="margin-top:14px">Circle on "longest name" at 8.9 s, hover on "replaces" at 11.3 s, highlight on "Adobe After Effects" at 12.4 s.</p></div></div>
<details class="card" style="margin-top:24px"><summary>How it's built</summary><ul>
<li>One card on the top half, your face below, a 14.6 s slice of the short.</li>
<li>Each move starts on the exact word, read from the transcript timings.</li>
<li>One move at a time, sharp ease-outs, no bounce (the Prompt Motion style).</li>
<li>Rebuild: <span class="var">python3 projects/animations/build.py</span>, then render.</li></ul></details>"""
    return page("Animations", "Step 5 · Animations", 'Point at the <span class="hl">key word</span>',
                "Added a hand-drawn circle, a card hover and a yellow highlight, each on its key word.",
                "Movement on the word tells the eye where to look.", body)


def sound():
    body = """<div class="vs wide"><div class="card"><div class="lab good">The video, with sound</div><div class="phone"><video src="media/sound-9x16.mp4" poster="media/anim-highlight.jpg" controls playsinline preload="metadata"></video></div></div>
<div class="card"><h2>The tracks</h2><img class="strip" src="media/sound-tracks.svg" alt="Track strip: graphics, SFX, music bed, voice">
<p class="muted" style="margin-top:14px">Music here is from the library. On camera, Suno makes the track (free plan can't be monetized).</p></div></div>
<details class="card" style="margin-top:24px"><summary>What's in the mix</summary><ul>
<li>A pop when the card lands and a whoosh when it swaps, then a pen, a lift and a marker sound on each move.</li>
<li>Music bed: "Lo-Fi 04" (Mixkit free license), about 19 dB under your voice.</li>
<li>Whole mix normalised to about -14 LUFS, the level TikTok and YouTube play at.</li>
<li>Rebuild: <span class="var">python3 projects/animations/build.py --sound</span>, render, then <span class="var">python3 code/sound_strip.py</span>.</li></ul></details>"""
    return page("Sound and music", "Step 6 · Sound + music", 'Every graphic gets a <span class="hl">sound</span>',
                "Added a sound on the first frame of every graphic and a quiet music bed under your voice.",
                "Sound makes each move land, and music keeps people watching.", body)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, fn in [("0-start-here", start_here), ("1-before", before), ("4-after", after), ("5-animations", animations), ("6-sound", sound), ("5-post", post)]:
        (OUT / f"{name}.html").write_text(fn())
    print("wrote 6 pages")
