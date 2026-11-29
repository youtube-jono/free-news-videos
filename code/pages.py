"""Builds the glanceable chain pages: 0 (start here), 2 (before), 4 (after), 5 (animations), 6 (sound), 7 (post).
Page 1 is code/build_cut_page.py, page 3 is code/build_library_page.py.
Every page: a kicker, a serif h1 with one terracotta word, two plain lines (what it did, why), the main card, one dropdown.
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
.vs>.card,.grid-3>.card{margin-top:0}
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


REPO = "github.com/Panniantong/Agent-Reach"
STEPS = [
    ("Install + cut", "Install HyperFrames, then cut this raw recording with WhisperX, have Gemini review every cut, and open it in Premiere",
     "1-cut.html", "A 2-minute raw take becomes a clean cut, every join checked."),
    ("The before", "Turn the cut into a video with captions", "2-before.html", "The plain version one prompt gives you."),
    ("Library", "Download every motion graphic from prompt-motion.com so I can star the ones I love and build a library I can reuse",
     "http://127.0.0.1:8792/3-library.html", "240 motion graphics. Star the keepers."),
    ("The after", "Edit my short with the motion graphics I starred", "4-after.html", "Graphics on every line, nothing moving yet."),
    ("Animations", "Add animations on the key words: a circle, a hover and a highlight", "5-animations.html", "The moves that point at the key word."),
    ("Sound + music", "Write Suno prompts for this short, then add sound effects on every graphic and my Suno track under the edit", "6-sound.html", "Three Suno prompts, then a sound on every graphic and the track under it."),
    ("Post it", "Write the captions and schedule this short to TikTok, Instagram, X and YouTube Shorts with Postiz", "7-post.html", "One caption per platform, 11am, your go first."),
]


def vid(src, label, cls):
    return (f'<div class="card"><div class="lab {cls}">{label}</div><div class="phone">'
            f'<video src="media/{src}#t=1" controls playsinline preload="auto"></video></div></div>')


def pair(prev, prev_label, cur, cur_label, landscape_prev=False):
    left = (f'<div class="card"><div class="lab bad">{prev_label}</div><video src="media/{prev}#t=1" controls playsinline preload="auto"></video></div>'
            if landscape_prev else vid(prev, prev_label, "bad"))
    return f'<div class="vs">{left}{vid(cur, cur_label, "good")}</div>'


def details(title, items):
    return f'<details class="card" style="margin-top:24px"><summary>{title}</summary><ul>' + "".join(f"<li>{i}</li>" for i in items) + "</ul></details>"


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
    return page("Start here", "Start here · Free video editing with Claude Code", 'One short, seven <span class="hl">prompts</span>',
                "Seven plain prompts take one raw take to a finished, scheduled short.",
                "Each step builds on the last, so you can watch it get better.", body)


def before():
    body = pair("chain-1-cut.mp4", "Step 1 · the cut", "chain-2-before.mp4", "Step 2 · the before", landscape_prev=True)
    body += details("What one plain prompt gives you", [
        "The cut from step 1, cropped to 9:16, white captions three words at a time, a plain title.",
        "It works, but nobody stops scrolling for it. Every step after this makes it better.",
        "HyperFrames 0.9.72, rendered on this Mac, $0."])
    return page("The before", "Step 2 · The before", 'The plain <span class="hl">before</span>',
                "Turned the cut into a 9:16 video with captions, from one plain prompt.",
                "This is the generic version the next steps fix.", body)


def after():
    body = pair("chain-2-before.mp4", "Step 2 · before", "chain-4-after.mp4", "Step 4 · after")
    body += details("What changed", [
        "A graphic on every line: the real Agent Reach GitHub page, Apify's real prices, Reddit's block page, a CB Insights chart, Claude reading Reddit and X.",
        "Graphics on top, face below. Each graphic fades in. Nothing moves yet, and there is no sound.",
        "Plain white captions on the split. The look comes from the items starred in step 3.",
        f"Facts from the repo itself ({REPO}: free, MIT license, 114k stars)."])
    return page("Before vs after", "Step 4 · The after", 'Same footage, <span class="hl">after</span>',
                "Edited the before with graphics in the style of the starred library items.",
                "Clearly better, but nothing moves yet. The next step adds the motion.", body)


def animations():
    body = pair("chain-4-after.mp4", "Step 4 · after", "chain-5-animated.mp4", "Step 5 · animated")
    body += details("The moves, each on its word", [
        "Circle: red rings land round Apify's paid plans on \"pay\", then a strike through them on \"Apify\".",
        "Hover: the \"No market need\" row lifts out of the chart on \"nobody wants\" while the rest dims.",
        "Highlight: yellow markers on \"zero API fees\", \"No market need\", \"actually saying\" and the honest posts.",
        "Plus the stamps (BLOCKED, JUST GUESSING), glides between layouts and punchier captions."])
    return page("Animations", "Step 5 · Animations", 'Point at the <span class="hl">key word</span>',
                "Added a circle, a hover and a highlight, each landing on its key word.",
                "Movement on the word tells the eye where to look.", body)


def sound():
    body = pair("chain-5-animated.mp4", "Step 5 · animated", "chain-6-sound.mp4", "Step 6 · with sound")
    prompts = json.loads((MUSIC / "suno-prompts.json").read_text())
    tracks = [p for p in MUSIC.glob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a")]
    cards = "".join(f'<div class="card"><h2>{E(p["name"])}</h2><p class="muted">{E(p["why"])}</p><div class="post">{E(p["style"])}</div>'
                    f'<p><button class="btn" data-copy="{E(p["style"])}">Copy prompt</button></p></div>' for p in prompts)
    now = ("The music in this mix is your Suno track." if tracks else
           "The music in this mix is a library track until your Suno track is in the folder.")
    body = f"""<div class="card"><h2>Make the track in Suno</h2><ol>
<li>Open <a href="https://suno.com/create">suno.com/create</a>. Turn Instrumental on.</li>
<li>Paste one prompt into Styles. Create.</li>
<li>Download it into <span class="var">projects/chain/music/</span>. Claude puts it under the edit.</li></ol>
<p class="muted" style="margin:0">{now} Suno's free plan can't be monetized and limits downloads. Pro adds commercial rights and 20 downloads a month.</p></div>
<div class="grid-3" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:24px;margin:24px 0">{cards}</div>""" + body
    body += details("What's in the mix", [
        "34 effects, one on each graphic and move: whooshes, pops, a pen on the circle, a marker on each highlight, a slam on each stamp.",
        "A quiet music bed about 19 dB under your voice, fading out at the end.",
        "Same frames as step 5: only the sound is new. Whole mix at -14 LUFS, the level TikTok and YouTube play at."])
    return page("Sound and music", "Step 6 · Sound + music", 'Every graphic gets a <span class="hl">sound</span>',
                "Wrote three Suno prompts, then put a sound on every graphic and the track under the voice.",
                "Sound makes each move land, and music keeps people watching.", body)


POSTS = [
    ("TikTok", "You never have to pay for X, LinkedIn or Reddit scraping again.\n\nAgent Reach is a free GitHub repo that lets Claude read the sites that usually block bots. Use it to hear what your customers say when they're being brutally honest.\n\nComment \"REACH\" and I'll send you the GitHub link."),
    ("Instagram", "Stop paying for scraping tools.\n\nAgent Reach is a free, open-source repo (MIT, 114k stars on GitHub). It gives Claude a built-in scraper for Reddit, X and YouTube, with zero API fees.\n\nMost people build things nobody wants because they guess. Now Claude can read what your customers actually say.\n\nComment \"REACH\" and I'll DM you the link."),
    ("X", "This free GitHub repo lets Claude read Reddit, X and YouTube with zero API fees.\n\nIt's called Agent Reach (MIT, 114k stars). Point it at your market and read what customers actually complain about.\n\nReply \"REACH\" and I'll send you the link."),
    ("YouTube Shorts", "Free GitHub repo: Claude reads Reddit and X for you\n\nAgent Reach gives Claude a built-in scraper for sites that normally block it, so you don't pay for tools like Apify. Comment \"REACH\" and I'll send you the GitHub link."),
]


def post():
    cards = "".join(f'<div class="card"><h2>{E(n)} <small>11:00 am</small></h2><div class="post">{E(t)}</div>'
                    f'<p><button class="btn" data-copy="{E(t)}">Copy caption</button></p></div>' for n, t in POSTS)
    body = f"""<div class="vs wide"><div class="card"><div class="lab good">The final short</div><div class="phone">
<video src="media/chain-6-sound.mp4#t=1" controls playsinline preload="auto"></video></div></div>
<div class="grid-2">{cards}</div></div>"""
    body += details("How it posts", [
        "I schedule mine with Blotato. Postiz does the same job: connect your accounts once, then schedule all four.",
        "Postiz is free when you self-host it (open source, AGPL) and $29 a month hosted.",
        f"Every claim in the captions is from the repo ({REPO})."])
    return page("Post plan", "Step 7 · Post it", 'Post it <span class="hl">everywhere</span>',
                "Wrote a caption for TikTok, Instagram, X and YouTube Shorts and lined them up for 11am in Postiz.",
                "One prompt, four platforms. You press go.", body)


PAGES = [("0-start-here", start_here), ("2-before", before), ("4-after", after), ("5-animations", animations),
         ("6-sound", sound), ("7-post", post)]

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, fn in PAGES:
        (OUT / f"{name}.html").write_text(fn())
    print(f"wrote {len(PAGES)} pages")
