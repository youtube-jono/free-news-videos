"""Build outputs/3-library.html from library/prompt-motion/manifest.json.

Usage: python3 code/build_library_page.py
Open it through the server so stars save to disk:
  python3 code/serve.py   ->   http://127.0.0.1:8792/3-library.html
Without the server the page still works and keeps picks in the browser only.
"""
import html, json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "library" / "prompt-motion" / "manifest.json"
OUT = ROOT / "outputs" / "3-library.html"
STATE = ROOT / "library" / "prompt-motion" / "state.json"
POSTERS = "../library/prompt-motion/posters"  # resolves to /library/... when served, and on disk from outputs/
E = html.escape

MARK = '<svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 1.5c.5 5.6 4.9 10 10.5 10.5-5.6.5-10 4.9-10.5 10.5-.5-5.6-4.9-10-10.5-10.5C7.1 11.5 11.5 7.1 12 1.5z" fill="#c96442"/></svg>'
STAR = '<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8l2.8 5.9 6.4.8-4.7 4.4 1.2 6.4L12 17.2l-5.7 3.1 1.2-6.4-4.7-4.4 6.4-.8z" fill="currentColor"/></svg>'
PLAY = '<svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12-7.5z" fill="currentColor"/></svg>'
STEPS = [("1-cut.html", "Cut"), ("2-before.html", "Before"), ("3-library.html", "Library"), ("4-after.html", "After"),
         ("5-animations.html", "Animations"), ("6-sound.html", "Sound"), ("7-post.html", "Post")]
# Why each item was starred for the demo short (Agent Reach: a free GitHub repo that lets Claude read Reddit and X)
WHY = {
    "sab8a-364a5a": "A talking-head edit with graphics over the face: the shape of this short.",
    "palashbagchi11-0a4b6b": "One big money line on a plain ground: the \"never pay\" hook.",
    "hqmank-7c61f1": "An agent tool launch in bold type: the GitHub repo beat.",
    "anthonyriera-9b1b2a": "A Reddit tool launch: the Reddit posts Claude reads.",
    "charlesmendez-73b6e4": "A statement with one coloured word: the \"nobody wants\" beat.",
}

# Copied from cold-email-agent/code/shell.py (cream paper, ink, terracotta, serif headings), trimmed to what this page uses.
CSS = r"""
:root {
  --cream: #f5f4ed; --paper: #faf9f5; --ink: #141413;
  --accent: #c96442; --accent-dark: #b05538; --accent-soft: #f6e6dc; --accent-line: #ecc9b8;
  --muted: #5e5d59; --muted-soft: #87867f; --soft: #e8e6dc; --line: #e8e6dc; --ring: #d1cfc5;
  --serif: "Tiempos Text", Georgia, "Times New Roman", serif;
  --sans: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", "Helvetica Neue", Helvetica, Arial, sans-serif;
  --mono: ui-monospace, "SF Mono", Menlo, monospace;
  --shadow: 0 1px 2px rgba(20,20,19,.04), 0 14px 36px rgba(20,20,19,.07);
  --radius: 16px; --top-h: 76px; --gutter: 48px;
}
* { box-sizing: border-box; }
html, body { margin: 0; }
body { background: var(--cream); color: var(--ink); font-family: var(--sans); font-size: 16px; line-height: 1.5; -webkit-font-smoothing: antialiased; overflow-x: hidden; }
button { font: inherit; color: inherit; cursor: pointer; }
a { color: var(--accent-dark); }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
.top { position: sticky; top: 0; z-index: 30; min-height: var(--top-h); display: flex; align-items: center; gap: 28px; padding: 0 var(--gutter); background: rgba(245,244,237,.9); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); border-bottom: 1px solid var(--line); }
.brand { display: flex; align-items: center; gap: 12px; min-width: 0; }
.brand-name { font-family: var(--serif); font-weight: 500; font-size: 24px; letter-spacing: -0.01em; line-height: 1.1; white-space: nowrap; }
.brand-sub { font-size: 13px; color: var(--muted-soft); white-space: nowrap; }
.tabs { display: flex; gap: 6px; margin-left: auto; overflow-x: auto; scrollbar-width: none; }
.tab { flex: none; display: flex; align-items: center; gap: 10px; height: 42px; padding: 0 16px 0 7px; border: 1px solid transparent; border-radius: 10px; font-weight: 500; font-size: 15px; color: var(--ink); text-decoration: none; }
.tab:hover { background: var(--paper); border-color: var(--line); }
.tab-n { width: 28px; height: 28px; border-radius: 50%; display: grid; place-items: center; background: var(--soft); font-size: 13px; font-weight: 600; color: var(--muted); }
.tab[aria-current="page"] { background: var(--accent); border-color: var(--accent); color: #fff; }
.tab[aria-current="page"] .tab-n { background: rgba(255,255,255,.22); color: #fff; }
.view { padding: 0 var(--gutter) 80px; max-width: 1400px; margin: 0 auto; }
.view-head { display: flex; align-items: flex-end; justify-content: space-between; gap: 32px; padding: 40px 0 28px; }
.view-head h1 { margin: 0; font-family: var(--serif); font-size: 58px; font-weight: 500; letter-spacing: -0.015em; line-height: 1.05; }
.view-head p { margin: 12px 0 0; font-size: 18px; color: var(--muted); max-width: 760px; }
.view-head p + p { margin-top: 2px; }
.hl { color: var(--accent); }
.kicker { font-size: 12px; font-weight: 500; letter-spacing: .14em; text-transform: uppercase; color: var(--muted-soft); }
.card { background: var(--paper); border: 1px solid var(--line); border-radius: var(--radius); box-shadow: var(--shadow); padding: 26px 30px; min-width: 0; }
.card + .card { margin-top: 24px; }
.small { font-size: 13px; color: var(--muted-soft); }
.seg { display: inline-flex; border: 1px solid var(--line); border-radius: 10px; background: var(--paper); padding: 3px; gap: 2px; }
.seg button { border: 0; background: none; height: 34px; padding: 0 16px; font-weight: 500; font-size: 14px; border-radius: 7px; display: inline-flex; align-items: center; gap: 8px; }
.seg button .n { font-weight: 400; color: var(--muted-soft); font-variant-numeric: tabular-nums; }
.seg button[aria-pressed="true"] { background: var(--ink); color: var(--paper); }
.seg button[aria-pressed="true"] .n { color: rgba(250,249,245,.65); }
.btn { height: 34px; padding: 0 12px; display: inline-flex; align-items: center; gap: 7px; border: 1px solid var(--line); border-radius: 10px; background: var(--paper); font-weight: 500; font-size: 13.5px; white-space: nowrap; }
.btn:hover { border-color: var(--ring); }
.big { font-family: var(--serif); font-size: 56px; font-weight: 500; line-height: 1; letter-spacing: -0.02em; color: var(--accent); font-variant-numeric: lining-nums tabular-nums; }
@media (max-width: 860px) {
  :root { --gutter: 16px; --top-h: auto; }
  .top { flex-wrap: wrap; gap: 10px; padding-block: 12px; }
  .brand-sub { display: none; }
  .tabs { margin-left: 0; width: 100%; }
  .view-head { flex-direction: column; align-items: flex-start; padding: 28px 0 20px; gap: 14px; }
  .view-head h1 { font-size: 40px; }
  .card { padding: 20px; }
  .big { font-size: 44px; }
}
"""

PAGE_CSS = r"""
.count { text-align: right; flex: none; }
.count .big { font-family: var(--sans); font-weight: 600; letter-spacing: -0.04em; }
.count .label { margin-top: 8px; font-size: 15px; color: var(--muted); }
.bar-top { display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap; margin-bottom: 22px; }
.search { height: 40px; min-width: 260px; padding: 0 14px; border: 1px solid var(--line); border-radius: 10px; background: var(--cream); font: inherit; font-size: 14px; color: var(--ink); }
.search:focus { outline: 2px solid var(--accent); outline-offset: 1px; }
.note { display: none; margin: -6px 0 18px; padding: 10px 14px; border: 1px dashed var(--accent-line); border-radius: 10px; background: var(--accent-soft); color: var(--accent-dark); font-size: 13.5px; }
.note.on { display: block; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 22px; align-items: start; }
.item { background: var(--paper); border: 1px solid var(--line); border-radius: 14px; overflow: hidden; display: flex; flex-direction: column; transition: border-color .15s, box-shadow .15s; }
.item:hover { box-shadow: var(--shadow); border-color: var(--ring); }
.item[hidden] { display: none; }
.item.fav { border-color: var(--accent-line); box-shadow: 0 0 0 1px var(--accent-line), var(--shadow); }
.media { position: relative; aspect-ratio: 16 / 9; background: var(--ink); overflow: hidden; }
.media img, .media video { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; display: block; }
.media video { opacity: 0; transition: opacity .2s; }
.media.playing video { opacity: 1; }
.media .badge { position: absolute; left: 10px; bottom: 10px; display: inline-flex; align-items: center; gap: 6px; height: 24px; padding: 0 9px; border-radius: 999px; background: rgba(20,20,19,.62); color: #fff; font-size: 11.5px; font-weight: 500; letter-spacing: .04em; backdrop-filter: blur(6px); transition: opacity .2s; }
.media.playing .badge { opacity: 0; }
.media .starred-mark { position: absolute; right: 10px; top: 10px; width: 28px; height: 28px; border-radius: 50%; display: none; place-items: center; background: var(--accent); color: #fff; }
.item.fav .starred-mark { display: grid; }
.body { padding: 14px 16px 16px; display: flex; flex-direction: column; gap: 10px; }
.name { margin: 0; font-family: var(--serif); font-size: 19px; font-weight: 500; line-height: 1.25; letter-spacing: -0.005em; min-height: 2.5em; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.meta { font-size: 13px; color: var(--muted-soft); margin-top: 3px; }
.meta a { color: var(--muted); text-decoration: none; }
.meta a:hover { text-decoration: underline; }
.actions { display: flex; gap: 8px; }
.btn.star[aria-pressed="true"] { background: var(--accent); border-color: var(--accent); color: #fff; }
.btn.remove { color: var(--muted); }
.btn.remove[aria-pressed="true"] { background: var(--ink); border-color: var(--ink); color: var(--paper); }
details.prompt { border-top: 1px solid var(--line); padding-top: 10px; }
details.prompt summary { cursor: pointer; list-style: none; display: flex; align-items: center; justify-content: space-between; font-size: 12px; font-weight: 500; letter-spacing: .12em; text-transform: uppercase; color: var(--muted-soft); }
details.prompt summary::-webkit-details-marker { display: none; }
details.prompt summary::after { content: "+"; font-size: 18px; letter-spacing: 0; color: var(--muted-soft); }
details.prompt[open] summary::after { content: "\2212"; }
.prompt-text { margin: 10px 0 10px; max-height: 280px; overflow: auto; white-space: pre-wrap; font-size: 13.5px; line-height: 1.6; background: var(--cream); border: 1px solid var(--line); border-radius: 10px; padding: 12px 14px; }
.empty { display: none; padding: 48px 12px; text-align: center; color: var(--muted); font-family: var(--serif); font-size: 20px; }
.empty.on { display: block; }
details.card summary { cursor: pointer; font-family: var(--serif); font-size: 22px; font-weight: 500; }
.models { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
.chip { display: inline-flex; align-items: center; gap: 8px; min-height: 34px; padding: 6px 14px; border: 1px solid var(--line); border-radius: 999px; background: var(--cream); font-size: 14px; font-weight: 500; }
.chip .n { font-weight: 400; color: var(--muted-soft); font-size: 13px; }
.picks { margin-bottom: 24px; } .picks h2 { margin: 0 0 14px; font-family: var(--serif); font-weight: 500; font-size: 26px; }
.picks ul { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(330px, 1fr)); gap: 14px; }
.picks li { display: flex; gap: 14px; align-items: center; }
.picks img { width: 128px; height: 72px; object-fit: cover; border-radius: 10px; flex: none; background: var(--ink); }
.picks b { display: block; font-weight: 600; font-size: 15px; } .picks span { display: block; font-size: 14px; color: var(--muted); line-height: 1.4; }
@media (max-width: 860px) { .search { min-width: 0; width: 100%; } .seg { width: 100%; } .seg button { flex: 1; justify-content: center; padding: 0 8px; } .count { text-align: left; } }
"""

SCRIPT = r"""
(() => {
const KEY = "pm-library-state";
const grid = document.getElementById("grid");
const cards = [...grid.querySelectorAll(".item")];
const note = document.getElementById("note");
const empty = document.getElementById("empty");
const search = document.getElementById("search");
let state = {};
let filter = "all";
let online = true;

function loadLocal() { try { return JSON.parse(localStorage.getItem(KEY) || "{}").items || {}; } catch (e) { return {}; } }
function saveLocal() { try { localStorage.setItem(KEY, JSON.stringify({ items: state })); } catch (e) {} }
function offline() {
  online = false;
  note.classList.add("on");
}

function paint() {
  const q = search.value.trim().toLowerCase();
  let shown = 0;
  const counts = { all: 0, favourite: 0, removed: 0 };
  cards.forEach(c => {
    const s = state[c.dataset.id] || "normal";
    if (s !== "removed") counts.all++;
    if (s === "favourite") counts.favourite++;
    if (s === "removed") counts.removed++;
    c.classList.toggle("fav", s === "favourite");
    const star = c.querySelector(".star"), rem = c.querySelector(".remove");
    star.setAttribute("aria-pressed", s === "favourite");
    star.lastChild.textContent = s === "favourite" ? "Starred" : "Star";
    rem.setAttribute("aria-pressed", s === "removed");
    rem.textContent = s === "removed" ? "Restore" : "Remove";
    const inTab = filter === "all" ? s !== "removed" : s === filter;
    const match = !q || c.dataset.search.includes(q);
    c.hidden = !(inTab && match);
    if (!c.hidden) shown++;
  });
  document.querySelectorAll("[data-count]").forEach(el => { el.textContent = counts[el.dataset.count]; });
  empty.textContent = q ? "Nothing matches that search." : filter === "favourite" ? "Nothing starred yet. Star the ones you like on All." : filter === "removed" ? "Nothing removed." : "Everything is removed.";
  empty.classList.toggle("on", shown === 0);
}

async function save(id, status) {
  if (status === "normal") delete state[id]; else state[id] = status;
  paint();
  if (!online) return saveLocal();
  try {
    const r = await fetch("/api/state", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ id, status }) });
    if (!r.ok) throw new Error(await r.text());
    state = (await r.json()).items || {};
    paint();
  } catch (e) { offline(); saveLocal(); }
}

grid.addEventListener("click", e => {
  const b = e.target.closest("button");
  if (!b) return;
  const card = b.closest(".item"), id = card.dataset.id, cur = state[id] || "normal";
  if (b.classList.contains("star")) save(id, cur === "favourite" ? "normal" : "favourite");
  else if (b.classList.contains("remove")) save(id, cur === "removed" ? "normal" : "removed");
  else if (b.classList.contains("copy")) {
    const text = card.querySelector(".prompt-text").textContent;
    navigator.clipboard.writeText(text).then(() => { b.textContent = "Copied"; }, () => { b.textContent = "Select and copy"; });
    setTimeout(() => { b.textContent = "Copy prompt"; }, 1400);
  }
});

document.querySelectorAll(".seg button").forEach(b => b.addEventListener("click", () => {
  filter = b.dataset.filter;
  document.querySelectorAll(".seg button").forEach(x => x.setAttribute("aria-pressed", x === b));
  paint();
}));
search.addEventListener("input", paint);

grid.querySelectorAll(".media").forEach(m => {
  const start = () => {
    let v = m.querySelector("video");
    if (!v) {
      v = document.createElement("video");
      Object.assign(v, { muted: true, loop: true, playsInline: true, preload: "none" });
      v.setAttribute("muted", ""); v.setAttribute("playsinline", "");
      v.src = m.dataset.video;
      m.appendChild(v);
    }
    m.classList.add("playing");
    v.play().catch(() => m.classList.remove("playing"));
  };
  const stop = () => { const v = m.querySelector("video"); if (v) v.pause(); m.classList.remove("playing"); };
  m.addEventListener("mouseenter", start);
  m.addEventListener("mouseleave", stop);
  m.addEventListener("focusin", start);
  m.addEventListener("focusout", stop);
});

paint();
if (location.protocol === "file:") { state = loadLocal(); offline(); paint(); }
else fetch("/api/state").then(r => { if (!r.ok) throw 0; return r.json(); })
  .then(d => { state = d.items || {}; paint(); })
  .catch(() => { state = loadLocal(); offline(); paint(); });
})();
"""


def card(item: dict) -> str:
    iid = item["id"]
    author = item.get("author") or "unknown"
    meta = f'<a href="{E(item["page"])}" target="_blank" rel="noopener">@{E(author)}</a>'
    if item.get("model"):
        meta += f' · {E(item["model"])}'
    prompt = item.get("prompt") or "No prompt was published with this one."
    search = " ".join([item.get("name", ""), author, item.get("model", ""), item.get("prompt", "")]).lower()
    return f"""<article class="item" data-id="{E(iid)}" data-search="{E(search)}">
<div class="media" tabindex="0" data-video="{E(item.get("video", ""))}" aria-label="Play {E(item.get("name", ""))}">
<img src="{POSTERS}/{E(iid)}.webp" alt="" loading="lazy" decoding="async" width="480" height="270">
<span class="badge">{PLAY}Hover to play</span><span class="starred-mark">{STAR}</span></div>
<div class="body"><div><h3 class="name">{E(item.get("name") or iid)}</h3><div class="meta">{meta}</div></div>
<div class="actions"><button class="btn star" type="button" aria-pressed="false">{STAR}<span>Star</span></button><button class="btn remove" type="button" aria-pressed="false">Remove</button></div>
<details class="prompt"><summary>Prompt</summary><div class="prompt-text">{E(prompt)}</div><button class="btn copy" type="button">Copy prompt</button></details>
</div></article>"""


def source_dropdown(items: list) -> str:
    models = Counter(it.get("model") or "Unknown" for it in items)
    authors = len({it.get("author") for it in items if it.get("author")})
    chips = "".join(f'<span class="chip">{E(m)}<span class="n">{n} items</span></span>' for m, n in models.most_common())
    return f"""<details class="card"><summary>Where these come from</summary>
<p class="small" style="font-size:15px;color:var(--muted);margin:14px 0 0">All {len(items)} items are from the public library at <a href="https://prompt-motion.com" target="_blank" rel="noopener">prompt-motion.com</a>, made by {authors} creators. Videos and prompts belong to their creators; each card links to the original. Posters are saved here, videos play from their own address only when you hover. Rebuild with <code>python3 -I code/scrape_prompt_motion.py</code> then <code>python3 code/build_library_page.py</code>.</p>
<div class="models">{chips}</div></details>"""


def starred_card(items: list) -> str:
    try:
        picks = [k for k, v in json.loads(STATE.read_text())["items"].items() if v == "favourite"]
    except (OSError, ValueError, KeyError):
        picks = []
    by_id = {it["id"]: it for it in items}
    rows = "".join(f'<li><img src="{POSTERS}/{E(i)}.webp" alt="" width="160" height="90"><div><b>{E(by_id[i].get("name", i))}</b>'
                   f'<span>{E(WHY.get(i, ""))}</span></div></li>' for i in picks if i in by_id)
    if not rows:
        return ""
    return f"""<section class="card picks"><h2>Starred for this short</h2><ul>{rows}</ul>
<p class="small">The edit in step 4 takes its look from these. Star or remove any item below to change the picks.</p></section>"""


def build(items: list) -> str:
    nav = "".join(f'<a class="tab" href="{href}"{" aria-current=page" if href == "3-library.html" else ""}><span class="tab-n">{i}</span>{label}</a>'
                  for i, (href, label) in enumerate(STEPS, 1))
    total = len(items)
    head = f"""<div class="view-head"><div><div class="kicker">Step 3 · Library</div>
<h1>Your motion <span class="hl">library</span></h1>
<p>Downloaded all {total} motion graphics from Prompt Motion, each with the prompt behind it.</p>
<p>Star the ones you like. The edit only uses your starred ones.</p></div>
<div class="count"><div class="big" data-count="favourite">0</div><div class="label">starred of {total}</div></div></div>"""
    main = f"""<section class="card">
<div class="bar-top"><div class="seg" role="group" aria-label="Filter">
<button type="button" data-filter="all" aria-pressed="true">All <span class="n" data-count="all">{total}</span></button>
<button type="button" data-filter="favourite" aria-pressed="false">Starred <span class="n" data-count="favourite">0</span></button>
<button type="button" data-filter="removed" aria-pressed="false">Removed <span class="n" data-count="removed">0</span></button></div>
<input id="search" class="search" type="search" placeholder="Search names, creators, prompts" aria-label="Search"></div>
<div id="note" class="note" role="status">Not connected to the library server, so picks are saved in this browser only. Run <code>python3 code/serve.py</code> and open http://127.0.0.1:8792/3-library.html to save them for the edit.</div>
<div id="grid" class="grid">{"".join(card(it) for it in items)}</div>
<div id="empty" class="empty"></div></section>"""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Motion library</title>
<style>{CSS}{PAGE_CSS}</style>
</head>
<body>
<header class="top">
  <a class="brand" href="0-start-here.html" style="color:inherit;text-decoration:none">{MARK}<div><div class="brand-name">Free Video Editing</div><div class="brand-sub">Motion graphics from Prompt Motion</div></div></a>
  <nav class="tabs" aria-label="Steps">{nav}</nav>
</header>
<main class="view">{head}{starred_card(items)}{main}{source_dropdown(items)}</main>
<script>{SCRIPT}</script>
</body>
</html>
"""


def main() -> None:
    items = json.loads(MANIFEST.read_text())
    OUT.write_text(build(items))
    print(f"wrote {OUT.relative_to(ROOT)} with {len(items)} items")


if __name__ == "__main__":
    main()
