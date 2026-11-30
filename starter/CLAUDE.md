# Free video editing with Claude Code

`raw.mp4` is my raw recording. Each prompt I type builds on the result of the one before.

## Where results go
- Videos: `outputs/media/1-cut.mp4`, `2-before.mp4`, `4-after.mp4`, `5-animated.mp4`, `6-sound.mp4`.
- Pages: `outputs/1-cut.html`, `2-before.html`, `3-library.html`, `4-after.html`, `5-animations.html`, `6-sound.html`.
- Every page is a copy of `template/page.html`: a short title and the before and after videos. Nothing else on the page.
- `outputs/0-start-here.html` is the dashboard. It links every page by name and is already finished: never change it.
- The library page is a copy of `template/library.html`, served by `code/serve.py`. It reads
  `library/prompt-motion/manifest.json` (a list of `{id, name, author, model, prompt, video}`) and saves stars to `library/prompt-motion/state.json`.

## The look
- `1-cut.mp4` keeps the shape of `raw.mp4`. It turns vertical when I ask, and stays 1080x1920 from then on. My face fills the frame until graphics are added.
- With graphics: the graphic fills the top half, my face fills the bottom half, captions sit on the line between them with no band behind them. They may touch my hair, never my face.
- Graphics come from my starred items only: copy their style, never their content. Show the real thing I am talking about (its real page, real prices, real numbers).
- `real/` holds pages I saved: every one of them goes on the line it belongs to, readable on a phone. Capture any other page yourself.
- One graphic per sentence, filling the whole top half: one big thing, no empty space, never a blank frame at the start of a line. When I name a new thing, the picture moves on to it, at least every 2.5 seconds. Each appears on the word it belongs to. Nothing covers my face.
- Captions: white, bold, three words at a time, at the size you can read on a phone.
- Circle = a red ring drawn around it. Lift = it grows and gets a shadow while the rest fades. Highlight = a yellow marker swipe behind the words.
- A step changes only what its prompt asks for. Keep everything the last step made.

## Rules
- Cutting: keep the last good take of every line, cut retakes, false starts and pauses over 0.35 s. Time words with WhisperX in a local `.venv`.
- Gemini check: send 3 seconds around every join (`GEMINI_API_KEY`), fix what it flags, listen again. No key: say so, and check each join with WhisperX instead.
- Premiere: write `outputs/media/1-cut-premiere.xml` (FCP7 XML) with each kept piece as a clip on the raw file.
- Render with HyperFrames on this computer, one render at a time. Every video is -14 LUFS.
- Music: Suno prompts go in `outputs/suno-prompts.html` and the chat. My track is the newest file in `music/`. It plays about 19 dB under my voice. No file there yet: add the sound effects, then ask me for it.
- Look at frames of every video before you say it is done: captions readable, nothing cut off, face not covered, each graphic on its word.
- Free tools only. Nothing gets posted without my go.

## When a step is done
Write a full report of what you really did, at least 45 lines. A bold heading per part, 3 to 4 short bullets under each, with the real
numbers: times, counts, file names, what you checked, what you fixed, what is not perfect. File paths relative to this folder.
Then what it means in one line, what I can do next in one line, and last, two links: the page this step made, and the dashboard
(`0-start-here.html`). Start `code/serve.py` yourself and give both as the http links it serves.
