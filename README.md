# Free Video Editing with Claude Code

Turn a raw talking-head take into a finished, edited, posted short for $0. Claude Code writes the
video as HTML and HyperFrames (open source, by HeyGen) renders it to MP4 on your own computer.

## What you need
- Claude Code
- Node.js 22+ and FFmpeg (`brew install node ffmpeg`)
- No API keys. The AI avatar (HeyGen) is the only paid, optional step.

## Use it
Open this folder in Claude Code and type these seven prompts, in order:

1. `Install HyperFrames and turn my short into a video with captions` - the plain "before".
2. `Download every motion graphic from prompt-motion.com into a library I can star and remove` - then run `python3 code/serve.py` and star your favourites.
3. `Cut this raw recording with WhisperX, have Gemini review every cut, then open it in Premiere` - WhisperX times every word, Claude cuts, Gemini Flash listens to every join (under a cent), and the cut opens in Premiere as an XML sequence. Needs `uv pip install whisperx` in `.venv` and a free GEMINI_API_KEY.
4. `Edit my short with the motion graphics I starred` - the "after".
5. `Write the captions and schedule this short to TikTok, Instagram, X and YouTube Shorts with Blotato` - nothing posts without your go.

Open `outputs/0-start-here.html` to see every step and what it made.

## What's in here
- `outputs/` - one page per step, plus the videos in `outputs/media/`
- `library/prompt-motion/` - the downloaded library and your stars
- `code/` - the page builders, the raw cutter and the library server
- `references/` - researched playbooks (setup, library, editing), every rule sourced
- `.claude/skills/avatar/` - the optional AI avatar step
