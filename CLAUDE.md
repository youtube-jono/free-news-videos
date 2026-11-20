# Free News Videos

Turn any news story into a finished, edited video for $0, with Claude Code and HyperFrames
(open source, renders HTML to MP4 on this computer).

Read `context/channel.md` before any command. Every colour, font, name and voice comes from there.

## The path
`/setup` -> `/library` -> `/edit <news url or video>` -> optional `/avatar`

Each command writes one output the next one reads:
| Command | Output |
|---|---|
| `/setup` | `outputs/1-setup.html` (install checks + first test render) |
| `/library` | `outputs/2-library.html` (every element playing) + `library/` project |
| `/edit` | `outputs/3-edit.html` + `outputs/news-16x9.mp4` + `outputs/news-9x16.mp4` |
| `/avatar` | `outputs/news-avatar-9x16.mp4` (paid: HeyGen credits) |

## Rules
- Free by default. No paid key, no cloud render, no HeyGen unless the person runs `/avatar` and says yes to the cost.
- Never a visible browser. Screenshots of a news page are taken with a headless Playwright script.
- Every fact in a script traces to a sentence in the primary source (`projects/<slug>/facts.md`).
- Run `npx hyperframes add` with `--no-clipboard`: without it the CLI overwrites the person's clipboard.
- Each command reads its playbook in `references/<command>/playbook.md`.
