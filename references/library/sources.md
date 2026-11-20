# Sources for the element library playbook

Read 2026-11-20. Tags `[S#]` in `playbook.md` point here. Vendor blogs are marked (vendor): treat their percentages as unverified.
Gaps: no r/VideoEditing, r/MotionDesign or X threads surfaced in search, and no primary source from Vox, Johnny Harris, ColdFusion, Matt Wolfe or AI Explained on their own graphics workflow. Channel notes below are secondary.

## Local HyperFrames docs and style (authoritative for building)

1. `~/.claude/skills/hyperframes/references/captions.md` - group sizes, fit sizes (base 78, min 42), placement, hard kill on every group.
2. `~/.claude/skills/hyperframes/references/motion.md` - ease by role, exits 40-50% shorter, stagger timings, hold 0.5 s + 0.3 s a word.
3. `~/.claude/skills/hyperframes/references/overlays.md` - card fades 0.4/0.35 s, dead after 8 s, density per video length, portrait x1.3.
4. `~/.claude/skills/hyperframes-registry/SKILL.md` and `references/discovery.md` - catalog and add commands, block vs component wiring.
5. `~/.claude/skills/shared-motion-style/STYLE.md` - the house look: 1-5 words, one accent, sharp springs, no bounce.
6. https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry/registry.json - 456 items; caption, lt-*, stat, logo and callout items confirmed here.

## Caption impact and mute viewing

7. https://www.kapwing.com/resources/subtitle-statistics/ - roundup: Meta +12% view time on captioned ads, 69% mute in public, logo plus captions cut ad memory 12%.
8. https://vimeo.com/blog/post/video-caption-benefits - captions as a baseline for sound-off feeds and accessibility.
9. https://www.3playmedia.com/blog/captions-increase-viewership-for-facebook-video-ads/ - Meta study: about 12% more view time with captions.
10. https://www.techradar.com/pro/why-you-need-to-add-subtitles-to-your-online-videos-and-its-not-just-because-69-percent-of-viewers-watch-on-mute - 69% of viewers watch on mute in public.
11. https://dev.to/clamper_ai/how-ai-caption-styles-affect-watch-time-and-engagement-409i - (vendor) claims 15-25% watch-time lift from caption style, no study cited.
12. https://www.opus.pro/blog/best-caption-presets-styles-boost-retention - (vendor) Hormozi-style 2-3 words per frame as the short-form default.
13. https://www.opus.pro/blog/why-viral-tiktoks-use-captions - (vendor) animated captions claimed +40-65% engagement, unsourced.
14. https://www.opus.pro/blog/caption-styles-drive-views - (vendor) test caption styles against your own analytics.
15. https://www.opus.pro/blog/youtube-shorts-caption-subtitle-best-practices - (vendor) 2 lines max, 32-42 chars, 0.1-0.3 s lead, 0.3 s a word + 0.5 s, 4.5:1 contrast.
16. https://www.opus.pro/blog/video-caption-design-placement - (vendor) white on black as the readability baseline; centre third placement.

## Caption style, size and fonts

17. https://blitzcutai.com/blog/word-by-word-captions-vs-full-sentence-captions - (vendor) word-by-word wins for Shorts; creator forums lean that way, anecdotal.
18. https://blitzcutai.com/blog/best-caption-size-tiktok-2026 - (vendor) 60-75 px phrases, 70-90 px word-by-word, 48 px min, 100 px max at 1080x1920.
19. https://blitzcutai.com/blog/safe-zones-youtube-shorts-reels-tiktok - (vendor) per-app bottom dead zones of 300-450 px.
20. https://www.submagic.co/blog/how-to-make-alex-hormozi-captions - (vendor) Montserrat Black caps, yellow active word, stroke on bright footage.
21. https://www.submagic.co/blog/best-font-for-subtitle - (vendor) heavy sans fonts read best on phones.
22. https://captions.ai/blog/subtitle-fonts - (vendor) one typeface, vary size and weight for emphasis.
23. https://captions.ai/help/guides/engagement/caption-styles-by-platform - (vendor) caption style tuned per platform.
24. https://www.kapwing.com/resources/social-media-captions-styles-a-complete-guide/ - catalogue of caption styles and when each fits.
25. https://subclip.app/blogs/subtitle-styles-that-convert - (vendor) 2-5 words for hooks, 3-7 per line in Shorts, 6-10 in long-form.
26. https://www.rev.com/blog/best-open-caption-font-sizes-for-videos-on-social-media - about 40-45 characters on screen for vertical.
27. https://www.rev.com/blog/the-best-and-worst-font-colors-for-closed-captions - high-contrast colour pairs; avoid low-contrast accents.
28. https://www.capcut.com/create/text-overlay-timing-ai-video-editing - text holds 1.5-6 s, hook in first second, never stack three reading tasks, CTA after payoff.
29. https://www.capcut.com/resource/animated-subtitle - subtle caption effects beat fast flashy ones.
30. https://sendshort.ai/guides/hormozi-captions/ - (vendor) active word yellow, previous words stay white.
31. https://riverside.fm/blog/hormozi-style-videos - pop-in word captions plus constant visual change as the Hormozi format.

## Safe zones (Shorts, TikTok, Reels)

32. https://rightblogger.com/blog/tiktok-safe-zone-template - TikTok blocks about 198 px top, 528 px bottom, 185 px right.
33. https://www.revid.ai/tiktok-safe-zone - clear area 880x1220; 220 top, 480 bottom, 140 right.
34. https://www.socialync.io/tools/safe-zones/tiktok - strictest: 240 top, 660 bottom, 120 each side; button column 180 px wide.
35. https://www.aicarousels.com/free-tools/tiktok-safe-zone-checker - 154 top, 422 bottom, 65 left, 173 right.
36. https://reap.video/blog/short-form-video-safe-zones - margins as percentages: top 15%, sides 10-15%, bottom 25-35%; test the longest 2-line caption.
37. https://www.kapwing.com/video-editor/youtube-shorts/safe-zone - Shorts overlay preview; UI shifts by device.
38. https://www.revid.ai/youtube-shorts-safe-zone - Shorts figures conflict by source; centre box approach.
39. https://www.jonloomer.com/tiktok-instagram-reels-safe-zones-templates/amp/ - downloadable templates for TikTok and Reels safe zones.
40. https://adaptlypost.com/blog/social-media-safe-zones-2026-complete-guide - shared 900x1400 box; Reels bottom bar grew about 50 px in 2025.
41. https://www.remotion.dev/elements/overlays/social-safe-zones/ - code-side safe-zone overlays for programmatic video.
42. https://vidpros.com/vertical-video-safe-zone/ - CTAs get buried by platform UI; keep them central.

## Subtitle standards and reading research

43. https://backlothelp.netflix.com/hc/en-us/articles/215758617 - minimum 5/6 s per event, maximum 7 s, 2 lines.
44. https://backlothelp.netflix.com/hc/en-us/articles/215274938-What-is-the-maximum-number-of-characters-per-line-allowed-in-Timed-Text-assets - about 42 characters a line for Latin scripts.
45. https://clevercast.com/bbc-subtitling-guidelines - BBC pace of 160-180 words a minute.
46. https://subtitle-toolset.pages.dev/guides/subtitle-reading-speed/ - CPS vs WPM; 17 cps adult limit.
47. https://ueaeprints.uea.ac.uk/96946/1/PLOSOne_2024_e0306251.pdf - sound off forces image and subtitles to be read one after the other.
48. https://www.cambridge.org/core/journals/applied-psycholinguistics/article/abs/why-subtitle-speed-matters-evidence-from-word-skipping-and-rereading/A7DB0CBF5910353143738CF9C1721317 - faster subtitles mean more skipped words.
49. https://doaj.org/article/bb03fa1fdde148a7b150e6efc8ca75ec - eye tracking: attention splits between subtitles and image.

## Broadcast safe areas

50. https://pub.smpte.org/pub/rp218/rp0218-2009.pdf - SMPTE RP 218: action-safe 90% of picture width.
51. https://www.wikipedia.org/wiki/Title_safe - history of title-safe and action-safe percentages.
52. https://www.premiumbeat.com/blog/default-title-safe-guides-are-a-sham - HD standard is 93% action-safe, 90% title-safe; NLE defaults are outdated.
53. https://devdocs.xbox.com/build/core-features/graphics/overviews/screen-areas - 1080p title-safe 1720x1000 px.
54. https://tech.ebu.ch/docs/r/r095.pdf - EBU R95 safe areas for 16:9 production.

## Lower thirds

55. https://blog.frame.io/?p=3992 - hold long enough to read every word twice; never cover the mouth; simple sans.
56. https://epidemicsound.com/blog/lower-thirds - lower thirds hold about 3-6 s.
57. https://vimeo.com/blog/post/what-is-lower-thirds - 5-7 s for standard lower thirds; keep text short.
58. https://ucanr.edu/dept/communications-toolkit/lower-thirds-text - each in or out animation takes about 1 s; count it in the duration.
59. https://www.schoolofmotion.com/blog/sports-lower-thirds - consistent system of lower thirds across a show.
60. https://studiobinder.com/blog/best-lower-thirds-in-premiere/ - lower-third template styles and placement.

## News and explainer channels

61. https://www.premiumbeat.com/blog/replicating-vox-motion-graphic/ - Vox relies on small offset text layers and textured backgrounds.
62. https://www.storybench.org/?p=22821 - Vox producer: picking which words to highlight took several rounds.
63. https://rjionline.org/news/breaking-down-the-explainer-video/ - explainers work without Vox-level polish if the idea is clear.
64. https://aescripts.com/learn/how-johnny-harris-makes-maps - Johnny Harris maps built in After Effects with GEOlayers.
65. https://motionarray.com/learn/premiere-pro/edit-documentary-in-premiere-pro/ - Johnny Harris look: texture overlays, film burns, light leaks, grain.
66. https://medium.com/@LMK_writing/how-johnny-harris-mastered-visual-storytelling-on-youtube-343ddf9160ec - aesthetics serve the explanation.
67. https://read.engineerscodex.com/p/how-fireship-became-youtubes-favorite - Fireship: condensed, fast, meme graphics, no face.
68. https://www.wisp.blog/blog/how-to-create-video-content-like-fireship-hyperplexed-and-juxtoposed - graphics carry faceless tech explainers.
69. https://developerrelations.com/talks/create-educational-videos-developers-want-to-watch - educational first, humour and story second.
70. https://www.tubefilter.com/2017/10/19/youtube-millionaires-cold-fusion-tv/amp/ - ColdFusion: calm, faceless, narrated, own music.
71. https://www.ai.joaoqueiros.com/blog/matt-wolfe-claude-video-editing-ffmpeg-premiere-shorts - Matt Wolfe: generated graphics fill missing b-roll only when they clarify.
72. https://aitoolsreview.co.uk/video/anyone-can-make-insane-visual-effects-now - Matt Wolfe on AI lower thirds and transitions that don't look AI-made.

## Retention and pacing

73. https://livecounts.io/blog/youtube/how-mrbeast-uses-pattern-interrupts-every-4-seconds - visual change about every 3-4 s (blog estimate).
74. https://air.io/en/youtube-hacks/advanced-retention-editing-cutting-patterns-that-keep-viewers-past-minute-8 - long-form: change every 10-20 s early, wider later; progress cues.
75. https://faceless.so/blog/7-video-pattern-interrupts-that-boost-retention - purposeful variation beats maximum stimulation.
76. https://joyspace.ai/pattern-interrupt-reset-attention-span - 2-3 s for Gen Z entertainment, 8-10 s for B2B.
77. https://www.capcut.com/create/pattern-interrupt-technique-short-form-video - interrupts must tie to the message and work sound-off.
78. https://www.opus.pro/blog/tiktok-length-format-retention-data - (vendor) first 2-3 s decide the swipe; no progress-bar test exists.
79. https://buffer.com/resources/longer-tiktoks-get-more-views-data/ - longer TikToks earn more views when they hold attention.

## Motion and easing

80. https://m1.material.io/motion/duration-easing.html - enter on deceleration, exit on acceleration, exits shorter.
81. https://raw.githubusercontent.com/material-components/material-components-android/master/docs/theming/Motion.md - emphasized decelerate curve for entering, accelerate for exiting.
82. https://help.jitter.video/en/articles/16072578-fix-robotic-animations-with-the-right-easing-curve - linear motion reads robotic; ease every move.
83. https://open-design.ai/blog/easing-for-motion-graphics/ - gentle curves read refined; overshoot reads cartoony; check grouped elements as one move.
84. https://www.graduateschool.edu/learn/premiere-pro/animation-principles-motion - name and title animating at the same moment is a common lower-third mistake.

## Stat, quote, stinger and callout elements

85. https://developer.elgato.com/en/graphics/counters/design-and-animation-guidelines - counter animations share one transition point and fully cover the number.
86. https://www.pravinkumar.co/blog/webflow-animated-number-counter-design-2026 - animate only impressive numbers; big bold numeral; ease into the final value.
87. https://www.tella.com/skills/dramatic-quote - press quotes over footage, each logged with time and attribution.
88. https://communicationsguide.ucdavis.edu/departments/video/best-practices/accessibility/text-on-screen - on-screen text at 4.5:1 contrast, brief.
89. https://www.descript.com/blog/article/video-beginners-guide-to-text - short lines, high contrast, long enough to read twice.
90. https://www.newscaststudio.com/2008/11/04/cnn-projection-stinger-too-much-of-a-good-thing - overlong, overused stingers wear viewers out.
91. https://www.newscaststudio.com/2018/06/27/cnn-breaking-news - CNN breaking-news package design.
92. https://www.newscaststudio.com/2023/10/02/abc-owned-graphics-package-2023/2/ - modern news packages favour purposeful motion.
93. https://wikipedia.com/wiki/Eyecatch - broadcast bumpers run 2-15 s.
94. https://www.capcut.com/create/three-second-news-intro-headline - a short-form breaking-news intro fits in 3 s with the headline readable.
95. https://www.capcut.com/create/zoom-effects-for-tutorial-videos-guide-attention - zoom when detail is too small; callout when its place in the whole matters.
96. https://www.techsmith.com/learn/tutorials/academy/screen-recording-basics-video-editing-part-2/ - zoom-and-pan on screenshots, Ken Burns style.
97. https://photography.tutsplus.com/tutorials/how-to-add-custom-callouts-to-screencast-videos-in-screenflow--cms-27122 - few callouts, moderate opacity, fade in and out.
98. https://screenpal.com/blog/editing-your-videos-for-better-learning - highlight plus zoom isolates a feature, then return to the full screen.
