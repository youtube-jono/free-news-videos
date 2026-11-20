# Free News Videos

Turn any news story into a finished, edited video for $0. Claude Code writes the video as HTML,
HyperFrames (open source, by HeyGen) renders it to MP4 on your own computer.

## What you need
- Claude Code
- Node.js 22+ and FFmpeg
- That's it. No API keys, no subscription.

## Use it
Open this folder in Claude Code and type, in order:

1. `/setup` - installs HyperFrames and renders a test video.
2. `/library` - builds your library of news graphics (captions, lower thirds, tickers, stat cards, charts).
3. `/edit <news link>` - writes the script from the real source, makes a free AI voice, edits the
   video with your library and renders a 16:9 and a 9:16 version.
4. `/avatar` (optional, paid) - adds an AI presenter.

Fill in `context/channel.md` first so everything uses your name, colours and voice.

## What's in here
- `.claude/skills/` - the four commands
- `references/` - a researched playbook per command (rules with numbers, every one sourced)
- `library/` - your graphics library (HyperFrames project)
- `code/render_library.py` - renders every library element into the gallery page
- `projects/` - one folder per video
- `outputs/` - the pages and videos each command makes
