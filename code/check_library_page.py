"""Headless check of the library page: screenshot, star one item, confirm state.json, set it back.

Usage: python3 code/check_library_page.py [port]   (server must be running: python3 code/serve.py)
"""
import json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "library" / "prompt-motion" / "state.json"
SHOT = ROOT / "outputs" / "shots" / "2-library.png"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8792


def stars() -> dict:
    try:
        return json.loads(STATE.read_text()).get("items", {})
    except (OSError, ValueError):
        return {}


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(f"http://127.0.0.1:{PORT}/2-library.html", wait_until="networkidle")
    page.wait_for_timeout(800)
    SHOT.parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(SHOT))
    first = page.locator(".item").first
    item_id = first.get_attribute("data-id")
    before = stars()
    first.locator(".star").click()
    page.wait_for_timeout(600)
    after = stars()
    count = page.locator(".count .big").inner_text()
    page.locator(".seg button[data-filter=favourite]").click()
    visible = page.locator(".item:not([hidden])").count()
    page.screenshot(path=str(SHOT.with_name("2-library-starred.png")))
    page.locator(".seg button[data-filter=all]").click()
    first.locator(".star").click()
    page.wait_for_timeout(600)
    final = stars()
    note_on = page.locator("#note.on").count()
    print(json.dumps({"item": item_id, "before": before, "after_star": after, "count_shown": count,
                      "starred_tab_cards": visible, "final": final, "offline_note": bool(note_on),
                      "cards": page.locator(".item").count(), "js_errors": errors}, indent=1))
    browser.close()
    ok = after.get(item_id) == "favourite" and item_id not in final and not errors
    sys.exit(0 if ok else 1)
