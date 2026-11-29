# Free Video Editing with Claude Code

Turn a raw talking-head take into a finished, edited, posted short for $0. Claude Code writes the
video as HTML and HyperFrames (open source, by HeyGen) renders it to MP4 on your own computer.
One short gets better step by step: every step is built from the one before, on the same footage.

## What you need
- Claude Code
- Node.js 22+ and FFmpeg (`brew install node ffmpeg`)
- For step 1: `uv pip install whisperx` in `.venv` and a free GEMINI_API_KEY (the join review costs about two cents)

## Use it
Open this folder in Claude Code and type these seven prompts, in order:

1. `Install HyperFrames, then cut this raw recording with WhisperX, have Gemini review every cut, and open it in Premiere` - WhisperX times every word, Claude cuts the retakes, Gemini listens to every join, and the cut opens in Premiere as an XML sequence.
2. `Turn the cut into a video with captions` - the plain "before".
3. `Download every motion graphic from prompt-motion.com so I can star the ones I love and build a library I can reuse` - then run `python3 code/serve.py` and star your favourites.
4. `Edit my short with the motion graphics I starred` - graphics on every line, nothing moving yet.
5. `Add animations on the key words: a circle, a hover and a highlight` - the moves land on their words.
6. `Write Suno prompts for this short, then add sound effects on every graphic and my Suno track under the edit` - copy a prompt from `outputs/6-sound.html` into Suno (Instrumental on), drop the track in `projects/chain/music/`, and it goes under the edit. Suno's free plan can't be monetized and limits downloads; Pro covers both.
7. `Write the captions and schedule this short to TikTok, Instagram, X and YouTube Shorts with Postiz` - nothing posts without your go.

Open `outputs/0-start-here.html` to see every step and what it made.

## What's in here
- `outputs/` - one page per step, the videos in `outputs/media/chain-*.mp4`
- `projects/chain/` - the chain builder (`build.py`), the step-by-step recreation (`recreate.py`), the cut and its review
- `library/prompt-motion/` - the downloaded library and your stars
- `code/` - the raw cutter, the Gemini review, the page builders and the library server
- `references/` - researched playbooks (setup, library, editing), every rule sourced
