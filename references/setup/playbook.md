# HyperFrames setup playbook

For the `/setup` command: install HyperFrames on a fresh Mac or Windows machine and prove it with a first render.
Source tags like [S12] point to `sources.md` in this folder. The local skill docs ([S1]-[S12]) win on any conflict.
Checked against hyperframes 0.9.72 (latest on npm, 2026-11-20) [S15][S16]. Anything marked UNVERIFIED was not seen in official docs or a test run.

## 1. Prerequisites

1. Node.js 22 or newer is a hard requirement. npm declares `engines: node >=22` and the CLI exits with `node_version_unsupported` on older Node [S1][S15][S18].
2. Node 22, 24 and 26 are all LTS lines today [S71]. Any of them works. Prefer 24 on a fresh install (newest LTS that is not brand new) [S51][S71].
3. FFmpeg and FFprobe are the only other hard requirements, and only `render` needs them [S1][S2][S27].
4. Chrome is NOT a manual install. HyperFrames downloads its own pinned chrome-headless-shell into `~/.cache/hyperframes/chrome/` (version 158.0.8127.36 on 0.9.72) [S2][S13].
5. The pinned Chrome exists because pixel output drifts across Chrome versions. Do not point it at system Chrome unless the download fails [S2][S28].
6. Docker, whisper-cpp, Kokoro TTS and MusicGen are optional. They show as failed in `doctor` but do not block a local render [S2][S13][S28].
7. No HeyGen account or API key is needed to make and render videos locally [S20][S14].
8. Disk: the CLI itself installs nothing into the project (no `node_modules`), unlike Remotion's ~950 MB [S14][S82].
9. Each render worker launches a Chrome process of about 256 MB RAM [S4].
10. HyperFrames is Apache 2.0 with no per-render fees [S14].

## 2. Install steps

### macOS

11. Check first: `node -v` and `ffmpeg -version`. Skip what is already there [S51][S19].
12. If Homebrew exists: `brew install node ffmpeg` [S2][S19][S27].
13. No Homebrew: install Node from nodejs.org, then get static FFmpeg/FFprobe binaries and set `HYPERFRAMES_FFMPEG_PATH` and `HYPERFRAMES_FFPROBE_PATH` to their absolute paths [S2][S27].
14. Alternative without PATH changes: put the binaries in the project at `.hyperframes/bin/ffmpeg` and `.hyperframes/bin/ffprobe` [S2][S27].

### Windows

15. Run in PowerShell, natively. The CLI and rendering are supported from PowerShell [S20].
16. Node: the official installer from nodejs.org, or `winget install OpenJS.NodeJS.LTS` (UNVERIFIED package id, from blog posts) [S70].
17. FFmpeg: `winget install --id Gyan.FFmpeg -e` puts ffmpeg and ffprobe on PATH (from third-party guides) [S68][S69]. The official docs only say "download a 64-bit build and add its bin folder to PATH" [S19].
18. Open a NEW terminal after installing. Old windows do not see the PATH change [S68].
19. Env-var form on Windows: point `HYPERFRAMES_FFMPEG_PATH` / `HYPERFRAMES_FFPROBE_PATH` at `ffmpeg.exe` and `ffprobe.exe` [S2].
20. Do not render inside WSL2. Chrome falls back to software WebGL there. One user measured native Windows about 5x faster (a 7:23 film took 48 min in WSL2) [S19][S33].
21. If you must use WSL2, never run from a `\\wsl.localhost\...` path. Copy the project to a normal Windows folder such as `C:\Users\you\renders\` [S19].

### Both

22. Install the agent skills once: `npx hyperframes skills update` (core set, no picker) or `npx skills add heygen-com/hyperframes` and choose Core Skills [S7][S17][S23].
23. Claude Code plugin route instead: `claude plugin marketplace add heygen-com/hyperframes` then `claude plugin install hyperframes@hyperframes` [S14][S23].
24. Pick ONE route. With the plugin installed, never run `skills update`; the plugin manager owns updates [S8].
25. The plugin shows a "packages were not installed" warning on install. It is harmless today [S36][S37].
26. Restart the agent session after installing skills. In Claude Code the plugin skill is `/hyperframes:hyperframes` [S17][S23].
27. In scripts and unattended runs always call `npx --yes hyperframes@<version> ...`. Unpinned `npx` stops at npm's "Ok to proceed?" prompt when a new release is out [S38][S78]. `init` itself writes scripts this way [S13].

## 3. Verification

28. Run `npx hyperframes doctor --json` first, before any design work [S2][S27].
29. `doctor --json` always exits 0, and its top-level `ok` is false on a healthy machine because optional tools count [S2][S13][S28].
30. So gate on the entries named `Node.js`, `FFmpeg`, `FFprobe` and `Chrome` having `ok: true`. Ignore Docker, Kokoro, MusicGen [S2][S13].
31. FFmpeg-only gate from the docs: `npx hyperframes doctor --json | jq -e '[.checks[] | select(.name == "FFmpeg" or .name == "FFprobe")] | length == 2 and all(.ok)'` [S2].
32. Chrome missing: `npx hyperframes browser ensure` downloads the pinned build [S1][S2][S18].
33. Doctor can approve a system Chrome that render will not use [S28]. So the real proof is a render, not doctor.
34. Scaffold a test project: `npx hyperframes init hf-test --non-interactive --skip-skills` [S3]. Outside a TTY it is non-interactive anyway [S3].
35. That blank is 1920x1080, 30 fps, 10 s. `--resolution portrait` gives 1080x1920 [S3][S13].
36. First render: `cd hf-test` then `npx hyperframes render --quality draft -o out.mp4` [S1][S4].
37. Expected: a 10 s file. On an M4 Max it rendered in 3.6 s, about 11 s wall time with npx startup [S13].
38. Prove the file: `ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt:format=duration -of compact out.mp4` [S1][S13].
39. Pass = h264, the right width and height, 30/1, yuv420p, duration matching `data-duration` [S1][S13].
40. Read the render summary's second line. `software gpu` with `screenshot capture` means the slow path [S1][S4].
41. Do not open `preview` during setup. It opens a browser by default [S4]. Doctor plus an ffprobe'd render is enough proof.
42. `npx hyperframes upgrade --check --json` reports current vs latest without prompting [S5].

## 4. Common errors and fixes

43. `ffmpeg_not_found` / `ffprobe_not_found`: install FFmpeg (rules 12-19), open a new terminal, rerun doctor [S18][S19].
44. `chrome_not_found` or "Failed to install chrome-headless-shell": rerun `npx hyperframes browser ensure`. Behind a firewall, set `HYPERFRAMES_BROWSER_PATH` to an existing Chrome as a last resort [S2][S28].
45. A typo in `HYPERFRAMES_BROWSER_PATH` breaks render, and doctor does not report it. Unset it if render says the path does not exist [S28].
46. `node_version_unsupported`: Node is older than 22. Upgrade Node [S18].
47. Check fails on first run because Chrome is still downloading: run `browser ensure` once, then check again [S18].
48. Every render takes about 45 s too long: the composition never registers a GSAP timeline. Add `data-no-timeline` to the root [S19].
49. macOS "Malicious Script Blocked" (XProtect) kills render at 5% "Compiling composition". Open issue, no official fix yet [S29].
50. Corporate antivirus (seen with Cisco Secure Endpoint) can quarantine a CLI chunk file. First render works, later runs fail with "Cannot find module" [S39].
51. Windows "spawn EBUSY": antivirus briefly locks ffmpeg.exe. It is transient. Retry the render once [S30].
52. Windows 11 Smart App Control can block sharp's DLL during `snapshot`. Render and check still work [S32].
53. Windows small text has ClearType colour fringes. No CLI flag fixes it yet [S31].
54. Windows desktop app leaves hyperframes.exe processes after closing (about 450 MB). The issue is closed; end leftovers in Task Manager if seen [S35].
55. Agent sandboxes on macOS can block Chrome at startup. Render outside the sandbox; do not build a substitute rasterizer [S2].
56. Linux with no system fonts: render exits 0 with all text missing. Install a font package [S34].
57. Low memory or slow: lower `--workers`, use `--quality draft`, run `npx hyperframes benchmark` to pick workers [S2][S5][S19].
58. More than about 6 workers on one GPU can silently fall back to slow screenshot capture [S41].
59. Preview returns 403 on another host name: add it to `HYPERFRAMES_PREVIEW_ALLOWED_HOSTS` [S18].
60. A long render past the tool timeout: `HYPERFRAMES_RENDER_DETACHED=1`, log to a file, wait with `until grep -qE 'Render (complete|failed)' render.log; do sleep 5; done` [S1].
61. Disk tight: `npx hyperframes clean --dry-run`, then `clean`. Never delete `.hyperframes` [S1].
62. Ignore third-party flag lists. One blog cites `--quality low|medium|high|lossless` and "1080p max". The real values are draft, looks, delivery, standard, high, and 4K exists [S4][S51].

## 5. Export settings per platform

63. HyperFrames defaults already fit every platform: MP4, H.264, yuv420p 4:2:0, 30 fps, moov atom first (fast start) [S13][S21][S56][S67].
64. Quality tiers: `draft` while iterating, `looks` (default, CRF 16) for the first real encode, `delivery` for the final [S1][S4][S21].
65. Never use `--chroma-subsampling 444` for uploads. Many players cannot decode it; it is for masters only [S21].
66. `--crf` and `--video-bitrate` are mutually exclusive. `--max-bitrate 8M` caps peaks with the CRF target [S4][S21].
67. 60 fps doubles render time. Use it only for fast motion on high-refresh screens [S4][S21].
68. 4K is about 4x slower per frame and 3-5x bigger. Skip it for social; platforms transcode down [S21].

### YouTube long-form (16:9)

69. 1920x1080, 30 fps: `npx hyperframes render --quality delivery -o youtube.mp4` [S4][S21].
70. YouTube asks for H.264 High profile, closed GOP of half the frame rate, 4:2:0, about 8 Mbps at 1080p30 (12 Mbps at 60), no bitrate limit [S56].
71. Optional keyframe match: `--keyframe-interval 2` puts a keyframe at least every 2 s [S21]. UNVERIFIED whether HyperFrames' GOP is closed.
72. Audio: YouTube wants AAC-LC, 48 kHz, stereo 384 kbps [S56]. UNVERIFIED what sample rate and bitrate HyperFrames writes. Check with ffprobe.

### Shorts, TikTok, Reels (9:16)

73. Make the composition 1080x1920 from the start (`init --resolution portrait`). Never squeeze a landscape film [S3][S12].
74. 30 fps, H.264 MP4. One 1080x1920 file uploads to all three [S59][S60].
75. YouTube treats square or vertical uploads up to 3 minutes as Shorts [S57].
76. Safe zone on 1080x1920: nothing in the top 168 px, all text between 168 and 1330 px, nothing under the right-hand button rail [S12].
77. Instagram bitrate guidance from third parties is 3.5-5 Mbps. Instagram's own help page publishes no number [S58][S61].
78. TikTok file limits vary by device (about 72 MB Android, about 287 MB iOS, 500 MB desktop) per third parties. Keep shorts small [S62].

### Loudness (all platforms)

79. Target -14 LUFS integrated, true peak -1 dBTP or lower [S9][S10][S63].
80. Platforms do not publish official LUFS targets. -14 is the consistent consensus; YouTube turns down louder audio [S63][S65][S66].
81. Inside a project: `npx hyperframes normalize-audio --lufs=-14 --write` (write negative values with `=`) [S11].
82. Measure the rendered file: `npx hyperframes audio out.mp4 --json` [S9].
83. For a file leaving HyperFrames, use two-pass ffmpeg `loudnorm=I=-14:TP=-1.5:LRA=11` (measure, then apply measured values) [S10].
84. FFmpeg version matters for loudness numbers. Doctor warns they are only comparable on FFmpeg 8.0.1 [S13].
