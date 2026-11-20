# Element library playbook

Rules for the `/library` command: the reusable motion graphics every news video draws from.
Built with HyperFrames. Every rule carries its source tag `[S#]` from `sources.md`.
Where sources disagree, the stricter number wins. Local HyperFrames docs win on how to build.

Read first: the shared style `~/.claude/skills/shared-motion-style/STYLE.md` [S5].
It sets the look: one idea per frame, 1-5 words, one accent colour, sharp springs, no bounce.

## A. Evidence in one paragraph

Captions help, but less than vendors claim. The hard numbers: Meta found +12% view time on captioned ads [S7][S9].
Verizon/Publicis found +5% view time and +17% reactions [S7][S8]. A YouTube test found +7.32% views [S7].
69% of people watch with sound off in public [S7][S10]. 80% of 18-25s use subtitles some or most of the time [S7].
The "+40-65% engagement" and "+15-25% watch time" figures come from caption vendors with no study behind them [S11][S12][S13].
So: always caption, keep it readable, and spend effort on clarity, not on flashier animation.

## B. Canvas and safe zones

1. Portrait canvas is 1080x1920. Landscape is 1920x1080. Build every element for both [S3].
2. Portrait, TikTok/Reels/Shorts: keep essential text out of the top 240-288 px [S33][S34][S36].
3. Portrait: keep essential text out of the bottom 480-660 px (caption, handle, sound bar) [S32][S34][S36].
4. Portrait: keep 180 px clear on the right (like/comment/share column) and 90-120 px on the left [S32][S34][S35].
5. Portrait working box for anything readable: x 100-900, y 260-1300. The shared all-platform box is 900x1400 centred [S18][S38][S40].
6. UI changes several times a year. Re-check one test export in each app every quarter [S37][S40][S42].
7. Landscape: title-safe is 90% of the frame (96 px sides, 54 px top and bottom). Action-safe is 93% [S50][S51][S52].
8. HyperFrames keeps captions inside the 80% title-safe box. Use that for captions, 90% for cards [S1][S53].
9. Never put text over a face, mouth, hands or the thing being shown [S1][S28][S55].

## C. Captions (word-by-word and karaoke)

10. Group size: 2-3 words for high energy, 3-5 conversational, 4-6 calm. News Shorts default to 2-4 [S1][S17][S25].
11. Break a group at a sentence end, a pause of 150 ms or more, or the word limit [S1].
12. One group on screen at a time. Never more than 2 lines. Max 32-42 characters per line [S1][S15][S28][S44].
13. A group opens at or 0.1-0.3 s before its first word and closes at or after its last word [S1][S15].
14. Minimum life of any text event is 0.83 s (20 frames at 24 fps). Maximum is 7 s [S43].
15. Reading pace: 160-200 words a minute. Never time text faster than 17 characters a second [S43][S45][S46].
16. Faster text means skipped words. Viewers on mute read text and picture one after the other, not together [S47][S48][S49].
17. Font size portrait: 70-90 px for word-by-word, 60-75 px for phrases, never under 48 px, never over 100 px [S18].
18. HyperFrames fit: base 78 px, minimum 42 px, `maxWidth` 900 portrait, 1600 landscape [S1].
19. Landscape captions sit 80-120 px above the bottom edge. Portrait captions sit 600-700 px above the bottom (y 1220-1320) [S1].
20. Font: one heavy sans, weight 800-900, all caps for Shorts. Montserrat Black or Inter 900 (bundled) [S20][S30][S1].
21. Karaoke: spoken word turns the accent colour (yellow or brand blue), the rest stay white [S20][S30][S31].
22. Contrast at least 4.5:1. Use a black stroke or shadow, or a scrim at 30-40% sized to the text, never a full-width bar [S1][S15][S88].
23. Yellow highlight on a bright background is unreadable: add the stroke or a dark plate [S20].
24. Fade the group or its words, never both. End every group with a hard kill (`tl.set` hidden) [S1].
25. Word pop: blur 6 px to 0 and opacity 0 to 1 in 0.13 s, words 0.067 s apart. Animation stays subtle [S2][S29].
26. Highlight at most one word per group. If everything is loud, nothing is [S2][S5].

## D. Cards over the speaker or footage

27. Cards fade in over 0.4 s (`power2.out`) and out over 0.35 s (`power2.in`) [S3].
28. A static card goes dead after about 8 s. Past 15 s it needs a staged reveal [S3].
29. Text you must read holds 0.5 s plus 0.3 s a word. Short cards: read it twice at a normal pace [S2][S15][S55].
30. Never stack three reading tasks. When captions run, cards carry only names, numbers or one contrast word [S28].
31. Don't show a logo and a busy caption at the same time: ad memory fell 12% when both were prominent [S7].
32. Portrait type is landscape type x1.3. Titles x1.35, stats x1.4. Padding drops from 40-64 px to 24-36 px [S3].
33. Title size: 4-9% of frame height (43-97 px landscape, 77-173 px portrait). Hero words fill 60-90% of the width [S2].
34. Lower-third, overlay and picture-in-picture scenes need a transparent root, or they hide the speaker [S3].
35. Glass over bright footage needs a dark scrim, about `rgba(0,0,0,.55)` [S3].

## E. Motion and easing

36. Arrivals land on a long tail: `expo.out` or `power4.out`. Camera moves and colour floods: `power2.inOut` [S2][S80][S81].
37. Exits accelerate (`power3.in`) and run 40-50% shorter than the entrance [S2][S80].
38. Linear only for progress bars, rotation and constant speed [S2].
39. Springs at damping 0.7-0.85 read premium. Position may overshoot slightly, opacity and colour never [S2][S5][S83].
40. No bounce on UI, no floating or pulsing idles, no particle bursts, no glows [S2][S5].
41. Stagger: letters 1 frame apart, words 60-120 ms, list items 40-80 ms [S2].
42. Stagger name and title in a lower third. Both at once leaves the eye unsure what to read [S84].
43. A fast move takes 0.3-0.6 s, with 6-12 px motion blur on text [S2].
44. A landed title is dead still. Motion moves to the next element [S2].
45. Use 3-5 transition kinds per film, each caused by something on screen. Worlds never crossfade [S2].

## F. How often graphics appear

46. Shorts: something changes on screen every 2-4 s (cut, zoom, card or text). Captions alone don't count [S73][S76][S77].
47. More editing is not better. Every change must explain or prove something [S75][S77][S28].
48. Card density: one card per 6-8 s under a minute, 8-12 s up to 3 min, 12-20 s up to 10 min [S3].
49. A 30 s Short carries about one hook line, three labels, one proof card and one CTA [S28].
50. Hook text lands in the first second and holds 1-3 s, one short phrase [S28][S94].
51. Long-form news: a visual change every 10-20 s early, spaced wider later [S74].
52. CTA only after the payoff [S28].

## G. Element-specific numbers

53. Lower thirds hold 4-6 s including about 0.5-1 s of animation each way. Registry `lt-*` blocks run 4.8 s [S56][S57][S58][R].
54. Lower third: name plus role only, simple sans, bottom third of the frame, never at the edge [S55][S60].
55. Breaking stinger: 1-3 s in a Short, up to 5 s in long-form. Broadcast bumpers run 2-15 s [S90][S93][S94].
56. Stat card: the number is the hero, big and bold. It counts with an ease-out that slows into the final value [S85][S86].
57. Count only real, striking numbers. A counter on a dull figure looks cheap [S86].
58. Quote card: short quote, large, with a source line (name, title, outlet). Hold to read it twice [S87][S88][S89].
59. Screenshot zoom: zoom when the detail is too small to read; use a callout when place in the whole matters [S95][S96].
60. Hold the zoomed frame long enough to read, then return to the full view [S95][S98].
61. Callouts: few per video, moderate opacity, fade in and out [S97].
62. Progress bar: no controlled test shows it lifts Short retention. Use it on lists and long-form, thin and linear [S78][S74].
63. Vox and Johnny Harris look: highlight the one key line on a real document, add paper texture, film burn and grain lightly [S61][S62][S65].
64. Fireship and ColdFusion: faceless graphics carry the story; the graphic must say what the voice says, nothing more [S67][S68][S70].

## The starter library

Registry names below were seen in the HyperFrames registry manifest [S6][R]. Install with `npx hyperframes add <name>`, then restyle to the brand tokens.

1. **Word caption (word-by-word)**
   When: every Short, whole runtime. Duration: per group, 0.83-3 s.
   Animation: each word blurs in (6 px to 0, 0.13 s, 0.067 s apart). Hard kill at group end.
   Start from: `caption-clip-wipe` or `caption-weight-shift` (calm long-form).

2. **Karaoke caption**
   When: Shorts, high-energy news reads. Duration: per group, 2-4 words.
   Animation: the spoken word fills with the accent colour as it is said; the rest stay white.
   Start from: `caption-highlight` (colour sweep behind the active word) or `caption-pill-karaoke`.

3. **Emphasis word**
   When: the one word per sentence that carries the news ("banned", "$10B"). At most once every 10 s.
   Duration: 0.6-1.2 s. Animation: one word, full width, lands on `expo.out`, no shake.
   Start from: `caption-kinetic-slam` or `caption-editorial-emphasis`.

4. **Name tag lower third**
   When: first time a person, company or source appears. Duration: 4-6 s.
   Animation: accent rule draws, name clip-wipes in, role follows 0.1-0.2 s later.
   Start from: `lt-kicker-name`, `lt-clean-bar`, `lt-mask-reveal`.

5. **Source tag**
   When: any claim from an outlet or post ("via The Verge"). Duration: 3-4 s.
   Animation: small pill slides 20 px and fades, sits top-left of the screenshot.
   Start from: `lt-soft-pill` or `lower-third-bild` (news look).

6. **Breaking stinger**
   When: the cold open of a news Short, or a story change in long-form. Duration: 1-3 s.
   Animation: heavy headline scales down into frame, lands, holds still, whips out.
   Start from: `headline-slam`, `ticker-takeover`, `editorial-flash-overlay`. Long-form crawl: `news-ticker`.

7. **Headline card**
   When: chapter titles and the hook line. Duration: 0.5 s plus 0.3 s a word, at least 1.5 s.
   Animation: words rise blur-to-sharp, one accent word, dead still once landed.
   Start from: `per-word-rise`, `titlecard-lockup`.

8. **Stat card**
   When: one striking number per story beat. Duration: 3-5 s.
   Animation: numeral counts on an ease-out and slows into the value; optional track fills to value/max.
   Start from: `mk-progress-stat`, `count-up`, `number-wheel`.

9. **Quote card**
   When: a direct quote from a CEO, paper or post. Duration: 0.5 s plus 0.3 s a word, read twice.
   Animation: quote reveals at reading pace, source line settles under it.
   Start from: `testimonial-card`; for a tweet, `x-post`; for Reddit, `reddit-post`.

10. **Screenshot zoom**
    When: an article, paper or product page is the proof. Duration: 3-6 s.
    Animation: full page settles, camera pushes to the key line on `power2.inOut`, holds, returns.
    Start from: `ui-focus-zoom` inside `browser-device-stage`; screen recordings: `cursor-zoom-follow`.

11. **Highlight callout**
    When: the one line or figure inside a screenshot that matters. Duration: holds while the voice names it.
    Animation: marker stroke or circle draws on in 0.3-0.5 s; rest of frame dims slightly.
    Start from: `marker-highlight`, `inline-highlight`, `hw-callout-circle`, `yt-feather-highlight`.

12. **Logo reveal**
    When: a company is named for the first time, and the channel end card. Duration: 1-2 s mid-video, 3-6 s outro.
    Animation: wordmark lands at final scale, one accent beat, then holds dead still.
    Start from: `logo-sting` (mid-video), `logo-outro` or `logo-brand-close` (end).

13. **Transition**
    When: between story beats, never inside one. Duration: 0.13-0.65 s.
    Animation: zoom through a card, blur swap on one stage, or a whip. Max 3-5 kinds per video.
    Start from: `zoom-through-transition`, `whip-pan`; browse `transitions-blur` and `transitions-push`.

14. **Progress bar**
    When: list videos ("3 things") and long-form chapters. Duration: whole runtime or per list item.
    Animation: linear fill, 8-12 px tall, above the bottom safe zone; steps tick at each item.
    Start from: hand-built bar (no registry bar seen); `conic-progress-ring` for a percentage stat.

[R] = HyperFrames registry item metadata read from `registry-item.json` files on 2026-11-20.
