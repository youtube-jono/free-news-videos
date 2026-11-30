#!/usr/bin/env python3
"""Serve the output pages and the library, and save stars and removals.

  python3 code/serve.py [port]     # default 8792

Only listens on 127.0.0.1. Open http://127.0.0.1:8792/3-library.html
  /                -> outputs/   (3-library.html, shots, renders)
  /library/...     -> library/   (prompt-motion manifest and posters)
  GET  /api/state  -> library/prompt-motion/state.json
  POST /api/state  {"id": "<manifest id>", "status": "favourite"|"normal"|"removed"}
/edit reads state.json and only uses the starred items:
  {"items": {id: "favourite"|"removed"}}
"""
import json, sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUTS = ROOT / "outputs"
LIBRARY = ROOT / "library"
PM = LIBRARY / "prompt-motion"
STATE = PM / "state.json"
MANIFEST = PM / "manifest.json"
STATUSES = {"favourite", "normal", "removed"}
DEFAULT_PORT = 8792


def known_ids() -> set[str]:
    try:
        return {item.get("id") for item in json.loads(MANIFEST.read_text())}
    except (OSError, ValueError, AttributeError, TypeError):
        return set()


def read_state() -> dict:
    try:
        data = json.loads(STATE.read_text())
    except (OSError, ValueError):
        return {"items": {}}
    items = data.get("items") if isinstance(data, dict) else None
    return {"items": dict(items) if isinstance(items, dict) else {}}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(OUTPUTS), **kwargs)

    def translate_path(self, path):
        clean = path.split("?", 1)[0].split("#", 1)[0]
        if clean == "/library" or clean.startswith("/library/"):
            rel = clean[len("/library"):].lstrip("/")
            target = (LIBRARY / rel).resolve()
            if target == LIBRARY or LIBRARY in target.parents:
                if not target.exists():  # element clips rendered into outputs/library/
                    fallback = (OUTPUTS / "library" / rel).resolve()
                    if (OUTPUTS / "library") in fallback.parents and fallback.exists():
                        return str(fallback)
                return str(target)
            return str(LIBRARY / "__nope__")
        return super().translate_path(path)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        if self.path.split("?")[0] == "/api/state":
            return self.reply(200, read_state())
        return super().do_GET()

    def do_POST(self):
        if self.path.split("?")[0] != "/api/state":
            return self.reply(404, {"error": "not found"})
        try:
            length = min(int(self.headers.get("Content-Length", "0")), 10_000)
            body = json.loads(self.rfile.read(length) or b"{}")
            item_id, status = body.get("id"), body.get("status")
        except (ValueError, AttributeError):
            return self.reply(400, {"error": "send JSON like {\"id\": \"stephanlivera-df17a2\", \"status\": \"favourite\"}"})
        if status not in STATUSES:
            return self.reply(400, {"error": f"status must be one of {sorted(STATUSES)}"})
        if not isinstance(item_id, str) or item_id not in known_ids():
            return self.reply(400, {"error": f"no library item called {item_id!r}"})
        picks = read_state()["items"]
        if status == "normal":
            picks.pop(item_id, None)
        else:
            picks[item_id] = status
        state = {"items": dict(sorted(picks.items()))}
        tmp = STATE.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, indent=2) + "\n")
        tmp.replace(STATE)
        return self.reply(200, state)

    def reply(self, code: int, payload: dict):
        data = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PORT
    server = None
    while server is None:  # another library may already be open on this port
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
        except OSError:
            port += 1
    print(f"Start here: http://127.0.0.1:{port}/0-start-here.html", flush=True)
    print(f"Library: http://127.0.0.1:{port}/3-library.html", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
