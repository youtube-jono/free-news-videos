# Free Video Editing with Claude Code

Turn a raw talking-head take into a finished, edited, posted short for $0, with Claude Code and HyperFrames
(open source, renders HTML to MP4 locally). Read `context/channel.md` for the person's name, colours and voice.

## The seven steps: one short, each step built from the one before
The demo short is "Agent Reach" (a free GitHub repo, github.com/Panniantong/Agent-Reach). Every step uses the same
cut and builds on the previous step's output, so the video gets better step by step. Builder: `projects/chain/build.py`.

| # | Prompt | Output |
|---|---|---|
| 1 | Install HyperFrames, then cut this raw recording with WhisperX, have Gemini review every cut, and open it in Premiere | `outputs/1-cut.html`, `media/chain-1-cut.mp4` (-14 LUFS), `media/review.json`, `media/chain-cut-premiere.xml`: `.venv/bin/python code/cut_raw.py projects/chain/raw.mp4 --out projects/chain`, then `code/review_cuts.py projects/chain`, then `build.py cut`, then `code/build_cut_page.py` |
| 2 | Turn the cut into a video with captions | `outputs/2-before.html`, `media/chain-2-before.mp4`: `build.py before`, `build.py render before` |
| 3 | Download every motion graphic from prompt-motion.com so I can star the ones I love and build a library I can reuse | `outputs/3-library.html` via `python3 code/serve.py` (http://127.0.0.1:8792/3-library.html); stars in `library/prompt-motion/state.json` |
| 4 | Edit my short with the motion graphics I starred | `outputs/4-after.html`, `media/chain-4-after.mp4`: `build.py after`, `build.py render after` |
| 5 | Add animations on the key words: a circle, a hover and a highlight | `outputs/5-animations.html`, `media/chain-5-animated.mp4`: `build.py animated`, `build.py render animated` |
| 6 | Write Suno prompts for this short, then add sound effects on every graphic and my Suno track under the edit | `outputs/6-sound.html`, `media/chain-6-sound.mp4`: `build.py sound` (mixed onto the step 5 render). Write the Suno prompts first (3, instrumental, for this short's mood, in `projects/chain/music/suno-prompts.json`), rebuild the page, then stop: the person makes the track in Suno and drops the file in `projects/chain/music/`. `build.py sound` uses it. No file there: the library bed, and the page says so |
| 7 | Write the captions and schedule this short to TikTok, Instagram, X and YouTube Shorts with Postiz | `outputs/7-post.html` (captions per platform, 11am, nothing posted) |

`python3 code/pages.py` rebuilds pages 0, 2, 4, 5, 6 and 7. `outputs/0-start-here.html` lists every step.
Steps 4-6 recreate a finished edit of the same short (`projects/chain/recreate.py`, target folder in `CHAIN_TARGET`)
on this chain's own cut, one layer at a time: step 4 holds every move still and fades each graphic in, step 5 turns
the moves back on, step 6 adds the target's cue sheet and music bed. Times move from the target's A-roll to the chain's
cut with a word-to-word map anchored on the cuts.

## Rules
- Free by default. No paid key, no cloud render, no HeyGen unless the person says yes to the cost. Gemini's join review costs about two cents.
- Never a visible browser. Check pages with a headless Playwright script only.
- One HyperFrames render at a time (`build.py render` waits for any other). Every render is levelled to -14 LUFS.
- Every output page is glanceable: what the step did and why in two lines, the result, one dropdown. Videos must play.
- Step 4 uses only the library items the person starred. Step 7 never posts without their go.
- Run `npx hyperframes add` with `--no-clipboard`: without it the CLI overwrites the clipboard.
- Read the playbooks in `references/` (setup, library, edit) before the matching step.
