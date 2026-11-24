"""Steps 4-5 of the chain: rebuild a finished edit of this short one layer at a time, on this chain's own cut.

The target is a finished HyperFrames build of the same short (TARGET). Its A-roll was cut by hand, so every
time in it is moved onto this chain's cut with a word-to-word map (piecewise linear between matched words,
see ~/.claude/skills/shorts-editing/references/swap-a-roll.md). Then:

  after     (step 4) its graphics and layout, every move held still (markers, circles, stamps, strikes and
            lifts stay off), every other tween made instant, a plain fade in on each graphic, plain captions,
            no face moves, no sound.
  animated  (step 5) the same build with its moves, glides, face moves and its own caption style back on.
Sound (step 6) is mixed onto the step 5 render by build.py, from the target's own cue sheet.
"""
import bisect
import difflib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET = Path(os.environ.get("CHAIN_TARGET", Path.home() / "Documents/Personal Workspace/shorts/agent-reach"))
ASSETS = HERE / "_assets"            # one real copy of the target's assets; steps hard-link to it
CAPTIONS = Path.home() / ".claude/skills/shorts-editing/scripts/captions.py"
SKIP_ASSETS = {"a-roll.mp4", "a-roll-old.mp4", "transcript.json", "aroll-first.jpg", "aroll-last.jpg"}
CAPTION_KEYS = "never,GitHub repo,built-in scraper,matters,nobody wants,Claude,customers,platforms,REACH"

# The moves step 5 adds: markers, circles (rings), strikes, stamps, the underline, the scan beam and the
# lift on the chart row (the hover). Matched on the tween's target or its properties.
MOVE_CSS = ".mk1, .mkn, .mk3, .ma, .mb, .stamp, .ring, .strike, .strike path, .s1, .s2, .ul, .beam, #s12 .r, .kw, .lnk, .plan.paid"
MOVE_PROPS = ["backgroundSize", "drawSVG", "--mv-scale", "strokeDashoffset"]

FLAT_PATCH = """<script>
/* chain step 4: hold the moves, make every other tween instant (a hard switch at its start) */
(function () {
  var CSS = %s, PROPS = %s, orig = gsap["timeline"];
  function els(t) {
    try {
      if (typeof t === "string") return Array.prototype.slice.call(document.querySelectorAll(t));
      if (t && t.nodeType === 1) return [t];
      if (t && typeof t.length === "number") return Array.prototype.slice.call(t).filter(function (e) { return e && e.nodeType === 1; });
    } catch (e) {}
    return [];
  }
  function isMove(t, v) {
    var all = els(t);
    if (all.length && all.every(function (e) { return e.matches(CSS); })) return true;
    if (v && (v.repeat || v.yoyo)) return true;
    return PROPS.some(function (p) { return v && p in v; });
  }
  function quick(v) { var o = Object.assign({}, v); o.duration = 0.001; delete o.stagger; delete o.repeat; delete o.yoyo; delete o.onUpdate; return o; }
  gsap["timeline"] = function (vars) {
    var tl = orig.call(gsap, vars), to = tl.to, fromTo = tl.fromTo, from = tl.from;
    tl.to = function (t, v, pos) {
      if (tl.__keep) return to.call(tl, t, v, pos);
      if (isMove(t, v)) return tl;
      if (v && v.onUpdate) { var q = quick(v); q.onUpdate = v.onUpdate; return to.call(tl, t, q, pos); }
      return to.call(tl, t, quick(v), pos);
    };
    tl.fromTo = function (t, f, v, pos) {
      if (tl.__keep) return fromTo.call(tl, t, f, v, pos);
      if (isMove(t, v)) { var held = Object.assign({}, f); held.duration = 0.001; held.immediateRender = true; return fromTo.call(tl, t, f, held, pos); }
      return fromTo.call(tl, t, f, quick(v), pos);
    };
    tl.from = function (t, v, pos) { if (tl.__keep) return from.call(tl, t, v, pos); return isMove(t, v) ? tl.set(t, quick(v), 0) : tl; };
    return tl;
  };
})();
</script>"""


# ---------- the time map ----------
def norm(t: str) -> str:
    return re.sub(r"[^a-z0-9]", "", t.lower())


def time_map(old: list, new: list, cuts: list = ()):
    """old time -> new time. cuts: [(old cut, new cut)] so a graphic that covered a cut still lands on one."""
    a, b = [norm(w["text"]) for w in old], [norm(w["text"]) for w in new]
    pts = [(0.0, 0.0)] + [(o, n) for o, n in cuts]
    snap = list(cuts)
    for blk in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            o, n = old[blk.a + k], new[blk.b + k]
            pts += [(o["start"], n["start"]), (o["end"], n["end"])]
    pts.sort()
    xs, ys = [], []
    for x, y in pts:                      # keep it strictly increasing both ways
        if (not xs or x > xs[-1] + 1e-3) and (not ys or y > ys[-1] + 1e-3):
            xs.append(x); ys.append(y)

    def f(t: float) -> float:
        for o, n in snap:              # a host 0-1 frame off its cut lands on the new cut exactly
            if abs(t - o) <= 0.02:
                return n
        if t <= xs[0]:
            return t + ys[0] - xs[0]
        if t >= xs[-1]:
            return t + ys[-1] - xs[-1]
        i = bisect.bisect_right(xs, t)
        x0, x1, y0, y1 = xs[i - 1], xs[i], ys[i - 1], ys[i]
        return y0 + (y1 - y0) * (t - x0) / (x1 - x0)
    return f


def fmt(t: float) -> str:
    return f"{max(0.0, t):.3f}".rstrip("0").rstrip(".") or "0"


# ---------- retiming the target's files ----------
def retime_index(src: str, f, cut_len: float, old_aroll: float):
    hosts = {}

    def host(m):
        tag = m.group(0)
        s = float(re.search(r'data-start="([0-9.]+)"', tag).group(1))
        d = float(re.search(r'data-duration="([0-9.]+)"', tag).group(1))
        hid = re.search(r'id="([^"]+)"', tag)
        if hid and hid.group(1) == "root":
            ns, nd = 0.0, f(s + d)
        elif hid and hid.group(1) == "aroll":
            ns, nd = 0.0, cut_len
        elif hid and hid.group(1) == "aroll-last":
            ns = cut_len - 0.04
            nd = f(s + d) - ns
        else:
            ns = f(s)
            nd = f(s + d) - ns
        if hid:
            hosts[hid.group(1)] = (s, ns, nd)
        tag = re.sub(r'data-start="[0-9.]+"', f'data-start="{fmt(ns)}"', tag)
        return re.sub(r'data-duration="[0-9.]+"', f'data-duration="{fmt(nd)}"', tag)

    body, script = src.split("<script>\n      window.__timelines", 1)
    body = re.sub(r"<(div|video|img)\b[^>]*data-start=\"[0-9.]+\"[^>]*>", host, body)
    script = re.sub(r"(Layout\.(?:cut|to)\(tl, )([0-9.]+)", lambda m: m.group(1) + fmt(f(float(m.group(2)))), script)
    script = re.sub(r'(FaceMoves\.\w+\(tl, "#face", )([0-9.]+)', lambda m: m.group(1) + fmt(f(float(m.group(2)))), script)
    script = re.sub(r"(\}, )([0-9.]+)(\);)", lambda m: m.group(1) + fmt(f(float(m.group(2)))) + m.group(3), script)
    return body + "<script>\n      window.__timelines" + script, hosts


def retime_comp(src: str, old_start: float, new_start: float, f) -> str:
    g = lambda t: fmt(f(old_start + float(t)) - new_start)

    def clip(m):
        tag = m.group(0)
        s = float(re.search(r'data-start="([0-9.]+)"', tag).group(1))
        d = float(re.search(r'data-duration="([0-9.]+)"', tag).group(1))
        ns = float(g(s))
        tag = re.sub(r'data-start="[0-9.]+"', f'data-start="{fmt(ns)}"', tag)
        return re.sub(r'data-duration="[0-9.]+"', f'data-duration="{fmt(float(g(s + d)) - ns)}"', tag)

    src = re.sub(r"<(video|audio|img|div)\b[^>]*class=\"[^\"]*\bclip\b[^\"]*\"[^>]*data-start=\"[0-9.]+\"[^>]*>", clip, src)
    src = re.sub(r"(\}, )([0-9.]+)(\);)", lambda m: m.group(1) + g(m.group(2)) + m.group(3), src)
    src = re.sub(r"(Moves\.\w+\(tl, [^,]+, )([0-9.]+)", lambda m: m.group(1) + g(m.group(2)), src)
    src = re.sub(r"(show\(\"[^\"]+\", )([0-9.]+), ([0-9.]+)\)", lambda m: f"{m.group(1)}{g(m.group(2))}, {g(m.group(3))})", src)
    return src


def cue_sheet(f, total: float, hosts: dict) -> list:
    """Every sound in the target, on this chain's clock: [{src, at, dur, vol, media_start, fade_in, fade_out}]."""
    attr = lambda tag, k, d=None: (re.search(k + r'="([^"]+)"', tag) or [None, d])[1]
    out = []
    def add(tag, at, dur):
        out.append({"src": attr(tag, "src"), "at": round(at, 3), "dur": round(dur, 3),
                    "vol": float(attr(tag, "data-volume", 1)), "media_start": float(attr(tag, "data-media-start", 0)),
                    "fade_in": float(attr(tag, "data-fade-in", 0)), "fade_out": float(attr(tag, "data-fade-out", 0))})
    for tag in re.findall(r"<audio\b[^>]*>", (TARGET / "compositions/sound.html").read_text()):
        s = float(attr(tag, "data-start")); d = float(attr(tag, "data-duration"))
        if 'id="music"' in tag:
            add(tag, 0.0, total)
        else:
            add(tag, f(s), d)      # an effect keeps its length; it moves with its word
    for comp in sorted((TARGET / "compositions").glob("s[0-9]*.html")):
        if "-old" in comp.name or comp.stem not in hosts:
            continue
        old_s, new_s, _ = hosts[comp.stem]
        for tag in re.findall(r"<audio\b[^>]*>", comp.read_text()):
            rel = float(attr(tag, "data-start"))
            add(tag, f(old_s + rel), float(attr(tag, "data-duration")))
    return sorted(out, key=lambda c: c["at"])


def retime_sound(src: str, f, total: float) -> str:
    src = re.sub(r'(id="music"[^>]*data-duration=")[0-9.]+', lambda m: m.group(1) + fmt(total), src)
    return re.sub(r'(id="cue-\d+"[^>]*data-start=")([0-9.]+)', lambda m: m.group(1) + fmt(f(float(m.group(2)))), src)


def old_cuts() -> list:
    return [c["time"] for c in json.loads((TARGET / "assets/a-roll.cuts.json").read_text())["cuts"]]


def new_cuts() -> list:
    kept = json.loads((HERE / "cuts.json").read_text())["kept"]
    out, t = [], 0.0
    for k in kept[:-1]:
        t += k["end"] - k["start"]
        out.append(round(t, 3))
    return out


# ---------- building a step ----------
def link_assets(dst: Path, cut: Path, words: list):
    if not ASSETS.exists():
        shutil.copytree(TARGET / "assets", ASSETS, ignore=lambda d, names: [n for n in names if n in SKIP_ASSETS and Path(d) == TARGET / "assets"])
    if (dst / "assets").exists():
        shutil.rmtree(dst / "assets")
    subprocess.run(["cp", "-al", str(ASSETS), str(dst / "assets")], check=True)
    a = dst / "assets"
    os.link(cut, a / "a-roll.mp4")
    for name, args in (("aroll-first.jpg", ["-ss", "0.05"]), ("aroll-last.jpg", ["-sseof", "-0.05"])):
        subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-i", str(cut), "-frames:v", "1", "-q:v", "3", str(a / name)], check=True)
    (a / "transcript.json").write_text(json.dumps(words, indent=0))


def build(dst: Path, mode: str, cut: Path, words: list, cut_len: float) -> dict:
    """Write a full HyperFrames project for 'after' or 'animated' into dst. Returns its timing summary."""
    dst.mkdir(parents=True, exist_ok=True)
    (dst / "compositions").mkdir(exist_ok=True)
    for name in ("hyperframes.json", "meta.json"):
        shutil.copy(TARGET / name, dst / name)
    (dst / "package.json").write_text(json.dumps({"name": f"chain-{mode}", "private": True, "type": "module",
                                                  "scripts": {"check": "npx --yes hyperframes@0.9.72 check",
                                                              "render": "npx --yes hyperframes@0.9.72 render"}}, indent=2))
    link_assets(dst, cut, words)
    old_words = json.loads((TARGET / "assets/transcript.json").read_text())
    f = time_map(old_words, words, list(zip(old_cuts(), new_cuts())))
    old_aroll = float(re.search(r'id="aroll"[^>]*data-duration="([0-9.]+)"', (TARGET / "index.html").read_text()).group(1))
    index, hosts = retime_index((TARGET / "index.html").read_text(), f, cut_len, old_aroll)
    total = hosts["root"][2]
    for old in (dst / "compositions").glob("*.html"):
        old.unlink()
    for comp in sorted((TARGET / "compositions").glob("s[0-9]*.html")):
        if "-old" in comp.name:
            continue
        s, ns, _ = hosts[comp.stem]
        html = retime_comp(comp.read_text(), s, ns, f)
        html = re.sub(r"\s*<audio\b[^>]*></audio>", "", html)   # a scene's own sounds wait for step 6
        (dst / "compositions" / comp.name).write_text(html)
    index = re.sub(r'\s*<!-- SOUND -->\s*<div id="sound"[^>]*></div>', "", index)   # step 6 mixes sound onto the render
    if mode == "after":
        index = flatten(index, hosts)
        style = ["--style", "flow-inter-shadow"]
    else:
        style = ["--style", "mix", "--mix", "mix-flow-blue-pill--rotate", "--keys", CAPTION_KEYS]
    (dst / "index.html").write_text(index)
    end = words[-1]["end"] + 0.1
    subprocess.run(["python3", str(CAPTIONS), str(dst), *style, "--end", f"{end:.2f}"], check=True,
                   capture_output=True, text=True)
    if mode == "after":   # plain: white words only, no key colour, no karaoke
        cap = dst / "compositions/captions.html"
        cap.write_text(cap.read_text().replace("</style>", "    #captions .flow-inter-shadow .key, #captions .flow-inter-shadow .w.on { color: var(--surface); }\n  </style>", 1))
    (dst.parent / "sound-cues.json").write_text(json.dumps(cue_sheet(f, total, hosts), indent=1))   # read by build.py sound
    return {"total": total, "hosts": hosts}


def flatten(index: str, hosts: dict) -> str:
    patch = FLAT_PATCH % (json.dumps(MOVE_CSS), json.dumps(MOVE_PROPS))
    index = index.replace("<script>gsap.registerPlugin(SplitText, CustomEase, DrawSVGPlugin);</script>",
                          "<script>gsap.registerPlugin(SplitText, CustomEase, DrawSVGPlugin);</script>\n    " + patch, 1)
    # the main timeline keeps real tweens (for the fades); glides become cuts, face moves go, wipes become fades
    index = index.replace('var tl = window.__timelines["main"];', 'var tl = window.__timelines["main"];\n      tl.__keep = true;')
    index = re.sub(r"Layout\.to\(tl, ([0-9.]+), (\"[\w-]+\")(, \{[^}]*\}(?:\s*\})?)?\);", r"Layout.cut(tl, \1, \2);", index)
    index = re.sub(r"\n\s*FaceMoves\.[^\n]*", "", index)
    index = re.sub(r'tl\.fromTo\("#s15", \{ yPercent: 100 \}[^\n]*', lambda m: _fade_in("#s15", hosts["s15"][1]), index)
    index = re.sub(r'tl\.to\("#s15", \{ yPercent: -100[^\n]*\}, ([0-9.]+)\);[^\n]*',
                   lambda m: f'tl.to("#s15", {{ opacity: 0, duration: 0.2, ease: "none" }}, {m.group(1)});', index)
    fades = "\n".join("      " + _fade_in("#" + h, ns) for h, (s, ns, nd) in hosts.items()
                      if re.fullmatch(r"s\d\d", h) and h not in ("s15", "s00") and ns > 0.05)   # frame 0 starts full
    return index.replace("    </script>\n  </body>", "      // step 4: each graphic fades in, nothing else moves\n" + fades + "\n    </script>\n  </body>")


def _fade_in(sel: str, at: float) -> str:
    return f'tl.fromTo("{sel}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2, ease: "none" }}, {fmt(at)});'
