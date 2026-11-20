---
name: setup
description: Install HyperFrames (free, open-source HTML-to-video) and prove it works with a first render. Trigger on "/setup", "install hyperframes", "set me up".
---

# /setup

**Reads:** `references/setup/playbook.md`, `context/channel.md`
**Writes:** `outputs/1-setup.html`, `outputs/setup-test.mp4`

1. Check Node.js 22+ (`node -v`) and FFmpeg (`ffmpeg -version`). Missing one: give the one install
   command for their OS from the playbook, wait for them, then re-check.
2. `npx --yes hyperframes@$HYPERFRAMES_VERSION doctor --json`. Gate on the Node.js, FFmpeg, FFprobe
   and Chrome entries, not the top-level `ok` (Docker and TTS are optional and show as false).
   Chrome missing: `npx hyperframes browser ensure`.
3. First render: `npx hyperframes init projects/setup-test --non-interactive --skip-skills`, set the
   title to "It works. $0." with a short GSAP entrance, then
   `npx hyperframes render --quality draft -o outputs/setup-test.mp4` from inside that folder.
4. Verify with ffprobe: file over 10 KB, duration matches the root `data-duration`.
5. Free voice for `/edit`: `uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python kokoro-onnx soundfile`
   (Kokoro needs Python 3.10-3.12; 3.13+ has no onnxruntime wheel). `/edit` runs tts with
   `HYPERFRAMES_PYTHON=.venv/bin/python`.
6. Write `outputs/1-setup.html`: one card of checks (version, Node, FFmpeg, Chrome, render time, cost $0)
   and the test video playing. Tell the person the path.
