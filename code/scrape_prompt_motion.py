"""Download the public Prompt Motion library: every item's name, author, model, prompt and poster.

Usage: python3 -I code/scrape_prompt_motion.py [--refresh]
Writes library/prompt-motion/manifest.json and library/prompt-motion/posters/<id>.webp.
Videos are NOT downloaded: the library page plays them from media.prompt-motion.com.
Item pages are cached in .cache/prompt-motion/ (gitignored); --refresh fetches them again.
"""
import html, json, re, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "library" / "prompt-motion"
POSTERS = OUT / "posters"
CACHE = ROOT / ".cache" / "prompt-motion"
HOME = "https://prompt-motion.com"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
DELAY = 0.3
LDJSON = re.compile(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', re.S)


def fetch(url: str, dest: Path, refresh: bool = False) -> Path:
    if dest.exists() and dest.stat().st_size > 0 and not refresh:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["curl", "-sSLf", "--max-time", "60", "-A", UA, "-o", str(dest), url],
                       capture_output=True, text=True)
    time.sleep(DELAY)
    if r.returncode != 0:
        dest.unlink(missing_ok=True)
        raise RuntimeError(f"{url}: {r.stderr.strip() or r.returncode}")
    return dest


def ld_blocks(page: str) -> list:
    out = []
    for raw in LDJSON.findall(page):
        try:
            out.append(json.loads(raw))
        except ValueError:
            continue
    return out


def item_urls(home: str) -> list[str]:
    for block in ld_blocks(home):
        for node in block.get("@graph", [block]):
            entity = node.get("mainEntity", node)
            if entity.get("@type") == "ItemList":
                return [li["url"] for li in entity["itemListElement"]]
    raise RuntimeError("no ItemList found on the home page")


def text_of(fragment: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def dd(page: str, label: str) -> str:
    m = re.search(rf"<dt[^>]*>{label}</dt><dd[^>]*>(.*?)</dd>", page, re.S)
    return text_of(m.group(1)) if m else ""


def parse_item(url: str, page: str) -> dict:
    video = next((b for b in ld_blocks(page) if b.get("@type") == "VideoObject"), {})
    creator = video.get("creator") or {}
    handle = (creator.get("url") or "").rstrip("/").rsplit("/", 1)[-1]
    if not handle:
        m = re.search(r'This prompt was taken directly from.*?@</span>\s*([\w.-]+)', page, re.S)
        handle = m.group(1) if m else ""
    m = re.search(r'<div id="entry-prompt"[^>]*>(.*?)</div>', page, re.S)
    prompt = text_of(m.group(1)) if m else ""
    if not prompt:  # skill entries: a description plus an install command instead of a prompt
        s = re.search(r'<h2[^>]*>Skill</h2><p[^>]*>(.*?)</p>.*?<code[^>]*>(.*?)</code>', page, re.S)
        if s:
            prompt = f"Skill: {text_of(s.group(1))}\n\n{text_of(s.group(2))}"
    thumbs = video.get("thumbnailUrl") or []
    return {
        "id": url.rstrip("/").rsplit("/", 1)[-1],
        "name": video.get("name", ""),
        "author": handle,
        "author_name": creator.get("name", ""),
        "model": dd(page, "Model"),
        "effort": dd(page, "Effort"),
        "posted": video.get("uploadDate", ""),
        "prompt": prompt,
        "page": url,
        "video": video.get("contentUrl", ""),
        "poster": thumbs[0] if isinstance(thumbs, list) and thumbs else thumbs or "",
        "width": video.get("width"),
        "height": video.get("height"),
    }


def main() -> None:
    refresh = "--refresh" in sys.argv
    home = fetch(HOME, CACHE / "home.html", refresh=True).read_text()
    urls = item_urls(home)
    print(f"{len(urls)} items listed", flush=True)
    items, failed = [], []
    for i, url in enumerate(urls, 1):
        slug = url.rstrip("/").rsplit("/", 1)[-1]
        try:
            item = parse_item(url, fetch(url, CACHE / f"{slug}.html", refresh).read_text())
            if item["poster"]:
                fetch(item["poster"], POSTERS / f"{slug}.webp")
            items.append(item)
        except RuntimeError as e:
            failed.append(str(e))
        if i % 20 == 0:
            print(f"  {i}/{len(urls)}", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "manifest.json").write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n")
    no_prompt = [it["id"] for it in items if not it["prompt"]]
    print(f"saved {len(items)} items, {len(failed)} failed, {len(no_prompt)} without a prompt")
    for f in failed:
        print("  failed:", f)
    for n in no_prompt:
        print("  no prompt:", n)


if __name__ == "__main__":
    main()
