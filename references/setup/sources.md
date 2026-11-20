# Sources for the HyperFrames setup playbook

Read 2026-11-20. Local skill docs (S1-S12) and the local test run (S13) are authoritative. Entries marked "(snippet)" were read from search results only, not the full page.

## Local skill docs and own test

1. ~/.claude/skills/hyperframes-cli/SKILL.md - needs Node 22+ and FFmpeg; `browser ensure` for missing Chrome; draft/looks/delivery tiers; ffprobe the output.
2. ~/.claude/skills/hyperframes-cli/references/doctor-browser.md - doctor always exits 0; FFmpeg env vars and `.hyperframes/bin`; pinned Chrome keeps pixels reproducible.
3. ~/.claude/skills/hyperframes-cli/references/init-and-scaffold.md - `init --non-interactive`, `--resolution portrait`, `--skip-skills`; non-TTY auto-switches to non-interactive.
4. ~/.claude/skills/hyperframes-cli/references/preview-render.md - full render flag table; ~256 MB per worker; preview opens a browser.
5. ~/.claude/skills/hyperframes-cli/references/upgrade-info-misc.md - `upgrade --check --json`; `benchmark` for worker tuning; telemetry opt-out.
6. ~/.claude/skills/hyperframes/SKILL.md - new video defaults to 1920x1080 at 30 fps; render only after preview approval.
7. ~/.claude/skills/hyperframes/references/skill-lifecycle.md - `skills update` installs core set; `init` never refreshes skills; projects pin the CLI version.
8. ~/.claude/skills/hyperframes/references/plugin-installation.md - with the plugin installed, never run `skills update`; plugin manager owns updates.
9. ~/.claude/skills/hyperframes/references/sound.md - true peak -1 dBTP or lower, mix -16 to -14 LUFS; check with `hyperframes audio --json`.
10. ~/.claude/skills/media-use/references/operations.md - two-pass ffmpeg loudnorm recipe at I=-14, TP=-1.5, LRA=11.
11. ~/.claude/skills/media-use/references/local.md - `normalize-audio --lufs=-16` default; negative values written with `=`.
12. ~/.claude/skills/hyperframes/references/types/vertical.md - 1080x1920 safe band 168-1330 px; recompose, never squeeze landscape.
13. Own headless test run, hyperframes 0.9.72 on macOS arm64 - doctor `ok:false` only from optional tools; blank init = 1920x1080/30fps/10s; draft render 3.6 s; h264 yuv420p, moov first; pinned chrome-headless-shell 158.0.8127.36.

## Official HyperFrames

14. https://github.com/heygen-com/hyperframes - README: Node 22+ and FFmpeg; plugin and skills install commands; Apache 2.0, no render fees.
15. https://www.npmjs.com/package/hyperframes (`npm view hyperframes`) - latest 0.9.72; `engines: node >=22`.
16. https://github.com/heygen-com/hyperframes/releases - v0.9.72 released 2026-11-20; several releases per day, so pin versions.
17. https://hyperframes.heygen.com/quickstart - skills via `npx hyperframes skills update` or `npx skills add`; restart agent; Studio app for Mac/Windows/Linux.
18. https://hyperframes.heygen.com/packages/cli - error codes chrome_not_found, ffmpeg_not_found, node_version_unsupported; preview port 3002; `browser ensure` on first-run check failure.
19. https://hyperframes.heygen.com/help - FFmpeg install per OS; 45 s timeline-poll penalty fixed by `data-no-timeline`; WSL2 slow render fix.
20. https://hyperframes.heygen.com/faq - CLI renders from PowerShell on Windows; no account needed for local renders; 300-frame 1080p in 9.8 s example.
21. https://hyperframes.heygen.com/guides/rendering - looks = CRF 16; 4K ~4x slower and 3-5x bigger; 444 chroma for masters only; `--keyframe-interval`, `--max-bitrate`.
22. https://hyperframes.heygen.com/guides/performance - blurs, shadows and oversized images are the usual slowdowns; WebM much slower than MP4.
23. https://hyperframes.heygen.com/guides/with-claude-code - prerequisites Node 22+ and FFmpeg; plugin recommended; skill is `/hyperframes:hyperframes`.
24. https://hyperframes.heygen.com/guides/plugins - local CLI needs Node 22+, npm and FFmpeg.
25. https://hyperframes.heygen.com/studio-app - desktop app for Mac, Windows x64 (Arm via emulation) and Linux; settings in %APPDATA%\HyperFrames on Windows.
26. https://hyperframes.heygen.com/guides/4k-rendering - 4K is 4x the pixels; draft first, then the final.
82. https://hyperframes.heygen.com/guides/hyperframes-vs-remotion - HyperFrames installs nothing into the project vs ~950 MB node_modules for Remotion.
79. https://help.heygen.com/en/articles/15001510-hyperframes-x-heygen - HyperFrames is separate from the HeyGen editor; HeyGen account only for cloud features (snippet).

## GitHub issues (heygen-com/hyperframes)

27. https://github.com/heygen-com/hyperframes/issues/5232 - FFmpeg is only checked at render time; run doctor first; non-Homebrew fallbacks via env vars.
28. https://github.com/heygen-com/hyperframes/issues/7407 - doctor can approve a Chrome render won't use; `ok` false on working machines; render is the real proof.
29. https://github.com/heygen-com/hyperframes/issues/6530 - macOS XProtect "Malicious Script Blocked" kills render at 5%; open.
30. https://github.com/heygen-com/hyperframes/issues/4058 - Windows antivirus locks ffmpeg.exe, giving transient "spawn EBUSY"; retry succeeds.
31. https://github.com/heygen-com/hyperframes/issues/7661 - Windows ClearType colour fringes on small text; no Chrome flag can be passed.
32. https://github.com/heygen-com/hyperframes/issues/4845 - Windows 11 Smart App Control blocks sharp DLL during snapshot; render unaffected.
33. https://github.com/heygen-com/hyperframes/issues/5548 - WSL2 renders on SwiftShader; native Windows ~5x faster; 7:23 film took 48 min in WSL2.
34. https://github.com/heygen-com/hyperframes/issues/7406 - Linux with no fonts: render exits 0 with all text missing.
35. https://github.com/heygen-com/hyperframes/issues/7113 - Windows desktop app left ~450 MB of orphan processes after close (closed).
36. https://github.com/heygen-com/hyperframes/issues/6272 - Claude Code plugin "packages were not installed" warning; skills still work.
37. https://github.com/heygen-com/hyperframes/issues/7501 - same plugin warning on 0.9.28; root dep unused, harmless today.
38. https://github.com/heygen-com/hyperframes/issues/7451 - unattended unpinned npx stops at npm's "Ok to proceed?" prompt; pin and pass --yes.
39. https://github.com/heygen-com/hyperframes/issues/5245 - Cisco Secure Endpoint quarantines a CLI chunk; later runs fail "Cannot find module".
40. https://github.com/heygen-com/hyperframes/issues/7473 - Android/Termux EACCES on hard links breaks init; unsupported platform.
41. https://github.com/heygen-com/hyperframes/issues/4584 - 6+ workers on one GPU time out the BeginFrame probe and fall back silently.
42. https://github.com/heygen-com/hyperframes/issues/6871 - renders with audio re-encode AAC 2-3 times; audio settings worth checking with ffprobe.

## Community: Hacker News, blogs, tutorials

43. https://news.ycombinator.com/item?id=47797513 - Show HN: renders HTML to video via Chrome's BeginFrame API; little discussion.
44. https://news.ycombinator.com/item?id=47902856 - Show HN: commenter says the site is hard to grasp until you read the repo.
45. https://news.ycombinator.com/item?id=47994268 - "Has anyone tried?": one user made Bluesky stats videos with it.
46. https://news.ycombinator.com/item?id=47822361 - described as "Remotion-ish video editing designed for agents".
47. https://dev.to/andrew-ooo/hyperframes-review-heygens-html-to-video-for-ai-agents-170i - review: young project, fast updates, English-only docs (snippet; page 404 on fetch).
48. https://trilogyai.substack.com/p/first-contact-with-hyperframes - install skills first; Mac falls back from BeginFrame to screenshot capture with a warning.
49. https://www.sabrina.dev/p/hyperframes-makes-unlimited-free-videos - beginner flow; Claude may ask to install Homebrew and FFmpeg; 8 s test took ~5 min end to end.
50. https://www.blotato.com/blog/how-to-make-ai-videos-with-hyperframes - "install hyperframes" in Claude Desktop Code tab takes 5-10 min; web chat cannot run it.
51. https://www.mejba.me/blog/ai-video-creation-hyperframes-claude-code - recommends Node 24 LTS; render ~40 s for a short intro; its flag list is wrong vs official docs.
52. https://aident.ai/blog/edit-videos-claude-code-hyperframes - run doctor and fix every failure first; benchmark for workers; lint --verbose for validation errors.
53. https://autoae.online/blog/hyperframes-tutorial - render the sample project first to prove the toolchain before your own work.
54. https://www.mindstudio.ai/blog/what-is-hyperframes-html-video-renderer-ai-agents - pipeline is headless browser frame capture plus encode; some install claims outdated.
55. https://www.skool.com/ai-automation-society/i-implemented-claude-code-hyperframes-video-use-on-claude-pro-heres-what-i-actually-learned-including-what-doesnt-work-yet - render overlays separately to save time and tokens (snippet).
80. https://videohighlight.com/v/GBlJEJUlUmg - YouTube full-guide video: install chapter then live Claude Code session (snippet).
81. https://creatoreconomy.so/p/full-tutorial-make-professional-launch-videos-for-free-hyperframes-ai - free launch-video tutorial with HyperFrames (snippet).

## Platform export specs

56. https://support.google.com/youtube/answer/1722171 - MP4 fast start, H.264 High, closed GOP half fps, 4:2:0; 8 Mbps 1080p30, 12 Mbps 1080p60; AAC 48 kHz 384 kbps stereo.
57. https://support.google.com/youtube/answer/15424877 - square or vertical uploads up to 3 minutes count as Shorts.
58. https://help.instagram.com/1038071743007909 - Reels resolution page; publishes no bitrate or file-size number (snippet; fetch denied).
59. https://sproutsocial.com/insights/social-media-video-specs/ - one 1080x1920 MP4 uploads to TikTok, Reels and Shorts.
60. https://picsart.com/tutorials/how-to-export-videos-for-tiktok-reels-youtube-and-stories/ - 9:16, 1080x1920, H.264, 30 fps for all three.
61. https://www.socialpilot.co/instagram-marketing/instagram-video-size - Instagram recommended bitrate 3,500-5,000 kbps.
62. https://wyzowl.com/social-media-video-specs/ - TikTok minimum 516 kbps; file limits differ by device per TikTok guides.

## Loudness

63. https://youlean.co/?p=30813 - -14 LUFS integrated, -1 dBTP max; YouTube turns down louder audio.
64. https://www.sweetwater.com/insync/how-to-master-audio-for-youtube/ - YouTube range -13 to -15 LUFS integrated.
65. https://www.forasoft.com/learn/audio-for-video/articles-audio/lufs-targets-per-platform-2026 - no official TikTok/Reels spec; about -14 LUFS in practice.
66. https://dev.to/arthurvalle1_a2586dd2b4bc/mastering-for-reels-tiktok-and-youtube-shorts-the-lufs-14-standard-2ck5 - -14 LUFS for Reels/TikTok/Shorts; inter-sample peaks after encoding need true-peak metering.

## Toolchain: Node, FFmpeg, Chrome, npx

67. https://trac.ffmpeg.org/wiki/Encode/YouTube - libx264, yuv420p and +faststart are the upload-safe baseline.
68. https://phoenixnap.com/kb/ffmpeg-windows - `winget install --id Gyan.FFmpeg`; open a new terminal; verify with `ffmpeg -version`.
69. https://gyan.dev/ffmpeg/builds - source of the Windows FFmpeg builds winget installs; full vs essentials packages.
70. https://learn.microsoft.com/en-us/windows/dev-environment/javascript/nodejs-on-windows - Node on Windows; nvm-windows for switching versions.
71. https://nodejs.org/en/about/previous-releases - v22, v24, v26 all LTS; v20 and v25 end-of-life.
72. https://www.remotion.dev/docs/chrome-headless-shell - Remotion also auto-downloads a pinned headless shell; `browser ensure` before first render.
73. https://www.remotion.dev/docs/troubleshooting/browser-launch - browser launch fails from missing libs or wrong OS/arch binary.
74. https://www.remotion.dev/docs/performance - benchmark concurrency; too many tabs overloads; headless disables GPU by default.
75. https://www.remotion.dev/docs/enametoolong - Windows 8192-char command limit breaks big FFmpeg commands (Remotion-specific).
76. https://www.remotion.dev/docs/ffmpeg - Remotion v4 bundles FFmpeg; HyperFrames does not, so FFmpeg is a real prerequisite.
77. https://pptr.dev/troubleshooting - "Could not find Chrome" comes from skipped downloads or cache path mismatch.
78. https://docs.npmjs.com/cli/v11/commands/npx - npx prompts before installing; `--yes` suppresses it.
