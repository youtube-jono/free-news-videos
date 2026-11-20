---
name: edit
description: Turn a news article URL (or a raw talking-head video) into a finished, edited news video in 16:9 and 9:16, using the library, a free local voice and animated captions. Trigger on "/edit", "make a video about", "edit this video".
---

# /edit <news url | video file>

**Reads:** `references/edit/playbook.md`, `context/channel.md`, `library/elements.json` (run `/library` first)
**Writes:** `projects/<slug>/` (script, facts, voice, transcript), `projects/<slug>-short/` and
`projects/<slug>-wide/` (HyperFrames projects), `outputs/news-9x16.mp4`, `outputs/news-16x9.mp4`, `outputs/3-edit.html`

## Article mode
1. Find the primary source (the company's own post) and read it. Screenshot it headless at 1920x1080,
   top and one scroll down, into the project's `assets/`. Crop the exact sentences you will quote.
2. Write `facts.md`: every claim with its exact source sentence. No sentence, no claim.
3. Write `script.txt`: 80-120 words, hook in the first 5-7 words (who + did what + why you care),
   attribution before each claim, one number per sentence, numbers spelled out for the voice,
   last line flows back into the hook. Playbook section 1.
4. Voice: `HYPERFRAMES_PYTHON=.venv/bin/python npx hyperframes tts script.txt -v <voice> -o voice.wav`.
5. Word timings: `npx hyperframes transcribe voice.wav --json > transcript.json`.
6. Scenes follow the script beats, one visual change every 1.5-3 s (9:16) or 3-5 s (16:9).
   Every number gets a library graphic (count-up, chart, stat), every claim gets the real source
   crop with a highlight, the hook gets the source visual in frame 1. Write `build.py` that generates
   `index.html` from `transcript.json` so captions are static HTML groups (3 words 9:16, 4 words 16:9),
   active word highlighted in the accent colour. See `projects/neon-short/build.py` and
   `projects/neon-wide/build.py` for working examples.
7. `npx hyperframes lint` until zero errors, then `npx hyperframes snapshot --at <one time per scene>`
   and look at the contact sheet. Fix anything tiny, empty or overlapping.
8. Render: `npx hyperframes render --quality delivery -o outputs/news-9x16.mp4` (and 16:9).
   Then loudness: `ffmpeg -i in.mp4 -c:v copy -af loudnorm=I=-14:TP=-1:LRA=11 -c:a aac -b:a 192k -ar 48000 out.mp4`.
9. Write `outputs/3-edit.html` with both videos, the script and the fact table.

## Video mode
`npx hyperframes init <slug> --video <file>` transcribes it. Cut gaps over 0.2 s and fillers from the
word timings, then add library graphics on numbers, names and claims, captions on top. Same checks.

## Gotchas found building this
- Image cards need an explicit height (`width * img_h / img_w`). Without it the render stretches them.
- Every timed element is written in the HTML, never created by script.
- `HYPERFRAMES_PYTHON` must point at the Python 3.12 venv or tts fails with "kokoro-onnx not installed".
