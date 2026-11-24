# Free Video Editing with Claude Code

Turn a raw talking-head take into a finished, edited, posted short for $0, with Claude Code and HyperFrames
(open source, renders HTML to MP4 locally). Read `context/channel.md` for the person's name, colours and voice.

## The five steps (plain prompts, in order)
| # | Prompt | Output |
|---|---|---|
| 1 | Install HyperFrames and turn my short into a video with captions | `outputs/1-before.html`, `outputs/media/before-9x16.mp4` (`projects/before/build.py`) |
| 2 | Download every motion graphic from prompt-motion.com into a library I can star and remove | `outputs/2-library.html` via `python3 code/serve.py`; stars in `library/prompt-motion/state.json` |
| 3 | Cut this raw recording with WhisperX, have Gemini review every cut, then open it in Premiere | `outputs/3-cut.html`, `outputs/media/cut-premiere.xml`: `.venv/bin/python code/cut_raw.py`, then `code/review_cuts.py`, then `code/build_cut_page.py` |
| 4 | Edit my short with the motion graphics I starred | `outputs/4-after.html`, `outputs/media/after-9x16.mp4` |
| 5 | Write the captions and schedule this short to TikTok, Instagram, X and YouTube Shorts with Blotato | `outputs/5-post.html` (captions per platform) |
| opt | AI avatar reads the same script (HeyGen, paid) | `.claude/skills/avatar/` - only after the person says yes to the cost |

`outputs/0-start-here.html` lists every step. `python3 code/pages.py` rebuilds pages 0, 1, 4, 5 (post), 5-animations and 6-sound. Prompts 5 and 6 (animations, sound + music) build from `projects/animations/build.py` (`--sound` writes `projects/sound/`); `code/sound_strip.py` draws the step 6 track strip.

## Rules
- Free by default. No paid key, no cloud render, no HeyGen unless the person says yes to the cost.
- Never a visible browser. Check pages with a headless Playwright script only.
- Every output page is glanceable: what the step did and why in two lines, the result, one dropdown. Videos must play.
- Step 4 uses only the library items the person starred. Step 5 never posts without their go.
- Run `npx hyperframes add` with `--no-clipboard`: without it the CLI overwrites the clipboard.
- Read the playbooks in `references/` (setup, library, edit) before the matching step.
