# /edit playbook: news video from a talking head or an article

Rules for turning (a) a raw talking-head take or (b) a news article URL into two finished
HyperFrames renders: a 16:9 cut at 60-90 s and a 9:16 cut at 30-45 s. Every rule carries
its sources as [S#], numbered in `sources.md`. Numbers from vendor blogs are directional,
so they are starting points, not laws. Where sources disagree, the rule picks one and says why.

## 1. Script (article mode, and the spine for talking-head mode)

1. Word budget comes from speaking rate. Broadcast reads at 150-160 wpm, about 3 words a
   second [S52][S53][S54]. Kokoro reads a little faster, so time the real TTS file.
   Budgets: 9:16 30-45 s = 80-120 words. 16:9 60-90 s = 160-230 words.
2. Write the hook last, then put it first. The viewer decides in 1-3 seconds. YouTube's own
   Shorts piece says "one second" [S25]. 50-60% of all drop-off happens in the first
   3 s [S5]. Platforms judge the open around 1.5 s [S7]. So the first spoken line must land
   the news in under 2 s (about 5-7 words).
3. Hook formula for news: WHO + DID WHAT + WHY YOU CARE, in that order. Example shape:
   "Google just made X free." Lead with the single most important fact, as the inverted
   pyramid says [S49][S50]. TikTok's own data: over 63% of top-CTR videos state the key
   message in the first 3 s, and the core proposition belongs there [S3][S4].
4. Show the hook too. The first frame carries the hook as on-screen text plus the real
   source visual (logo or announcement page). Kinetic captions start in the first second [S7].
5. Structure for a 9:16 AI/tech news short (35 s target):
   0-2 s hook (the news). 2-6 s the promise or stakes ("here is what it does").
   6-28 s three facts, one per beat, each with its visual. 28-35 s why it matters,
   ending on a line that flows back into the hook [S8][S29][S66].
6. Structure for a 16:9 news cut (75 s target): 0-3 s hook. 3-10 s context a newcomer needs.
   10-60 s four to five facts, numbers and the quote, each with source B-roll.
   60-75 s what it means and what happens next. No intro card, no "hey guys" [S24][S6].
7. Cut background out of the opening. Background in the first lines "weighs it down" [S48].
   Context goes after the hook, not before.
8. One idea per sentence. 8-15 words per sentence, never over 20 [S40][S41][S42][S43].
   If a long sentence slips in, follow it with a short one [S41].
9. Write for the ear. Subject, verb, object. Active voice. Present tense for what is true
   now ("OpenAI says", not "OpenAI said") [S40][S43][S44]. Read every line aloud; if you
   would not say it that way, rewrite it [S45][S47].
10. Attribution goes first, before the claim: "Anthropic says the model..." not
    "...the model is faster, Anthropic said." Listeners assume unattributed words are the
    narrator's own [S40][S55][S56].
11. Every fact traces to a sentence in the source article or the primary announcement.
    Keep a fact table in the project: claim, exact source sentence, URL. No source line,
    no claim. Unconfirmed items get hedge words ("reports say", "according to") [S79].
12. Prefer the primary source (the company's own post, docs or paper) over a re-write.
    Screenshot the primary page for B-roll and cite it on screen.
13. Numbers: at most one number per sentence. Round for the ear: "nearly 2 billion", not
    "1,947,000,000". Spell units out ("dollars", "percent") so TTS reads them right [S40][S57][S41].
14. Cut the first draft by 30%. That is the usual gap between a first draft and a tight
    short [S5]. Then cut every word that does not change the meaning.
15. Add one line of analysis. Recaps lose to "what this means for you" [S78].
    Speed matters too: news spikes in the first 24-48 hours, so ship the same day [S78][S79].
16. Never end on "check out my full video" or a long sign-off. It is a fast path to low
    retention [S66]. End on the payoff.

## 2. Talking-head mode: silence, fillers, takes

17. Transcribe first with `npx hyperframes transcribe` and edit from the word timings.
18. Cut every gap over 0.2 s. Leave about 0.1-0.15 s between phrases so it does not sound
    breathless. Tight versus natural is only about 0.1 s apart [S30].
19. Keep a deliberate pause of up to 0.4 s right before a big number or reveal. Some silence
    carries emphasis [S31].
20. Remove "um", "uh", false starts and repeated takes. Speakers average about 5 fillers a
    minute; at 12 a minute listeners rate the speaker lower [S80][S82]. Target zero in shorts.
21. Keep the last clean take of any repeated line. Never splice mid-word.
22. Hide every jump cut. Options in order: cut away to source B-roll [S33][S34], a punch-in
    of 110-115% on alternate cuts (a common practice, keep it subtle [S32][S35][S36]), or a
    graphic. A punch-in zoom eases in over about 0.25 s when animated [S36].
23. Fill dead air under cuts with room tone, never digital silence. Record 20-30 s of room
    tone if possible [S6].
24. Grade footage with `npx hyperframes media-treatment`, never CSS filters [S1].

## 3. Pacing

25. 9:16: a visual change every 1.5-3 s. High-performing Shorts average a cut every 2-4 s [S5],
    and film shot length now averages about 2.5 s [S58][S59]. A change can be a cut, a
    punch-in, a new graphic or a highlight moving. No single frame holds over 3 s.
26. 16:9: a visual change every 3-5 s, no shot over 8 s. Shots of 3-8 s retained best in a
    long-form test, and a median scene runs 3.6 s [S9][S73].
27. Change the visual when the meaning changes, not on a timer. Cuts that add nothing cause
    fatigue [S9][S73][S13].
28. B-roll share for talking-head mode: about 40% of runtime. In a controlled test 40% beat
    0% (completion 84% vs 66%) and beat 70% (74%) [S9].
29. B-roll must show the exact thing being said. Relevant B-roll added 3-7% retention;
    generic stock added nothing or dipped [S9]. No stock footage for a story that has a real source.
30. Keep the face on screen for the hook, the emotional line and the call to action. A CTA
    over B-roll converted 40% worse than to camera [S9].
31. Retention dips at the start, not the middle [S16]. Spend the densest edit on the first
    5 s; put the strongest 5 s at any known drop-off point [S6].
32. In the 16:9 cut, add a pattern interrupt at least every 10 s (sound hit, layout change,
    new graphic type) [S18][S23].

## 4. Graphics placement

33. Every number gets a graphic. Show the number on screen the moment it is spoken, big,
    one per screen, animated in on the word [S83].
34. Every new name gets a label: person or company name plus role, held 3-5 s [S85][S86].
35. Every claim gets its proof: a screenshot of the source page with the exact sentence
    highlighted, plus the outlet or company name visible [S1][S89].
36. Real things from their source. Capture pages with `npx hyperframes capture <url>`.
    Logos come through `media-use resolve --type logo` (theSVG, favicon), never redrawn [S1][S2].
37. Use screenshots to report on them, not as decoration. Commentary and news reporting
    favour fair use; prominent decorative use is riskier, and fair use is never guaranteed [S27][S88].
38. On-screen text rate: 5-10 words a second at most [S3]. In 9:16, 1-3 words per caption beat;
    80% of top clips use captions, almost all animated [S6].
39. 16:9 captions: max 42 characters a line, 2 lines, about 17 characters a second [S60][S61].
40. Hold any text long enough to read twice. UK ad rules add a 2-3 s recognition time on top
    of reading time [S84][S85].
41. Most people watch muted. 92% of mobile users watch with sound off in one survey, and
    captions lifted view time about 12% in Facebook's test [S62][S63][S64]. Burned-in captions:
    15-25% higher retention [S5]. So every key fact must read without sound.
42. 9:16 safe zone on 1080x1920: keep text out of the bottom 320 px and right 120 px (TikTok)
    and the bottom 420 px on Reels. The cross-platform safe box is 900x1400 centred [S67][S68][S69].
    Captions go in the middle third [S5].
43. One accent element per screen marks the thing to look at: a highlight, box or circle.
44. Branded intros: skip them. Only about 1% of top clips use one [S6].
45. Sound hits sit on visible actions only (a pop as a number lands, a whoosh on a cut),
    never over a spoken word [S87][S1].

## 5. Audio

46. J-cut into each new section: the next line's audio starts 0.2-0.4 s before its picture.
    L-cut out of a quote: the voice keeps going over the next B-roll [S37][S38][S39].
    In HyperFrames, J/L cuts are separate `<audio>` elements [S1].
47. Music under voice: 18-22 dB below the voice. WCAG sets 20 dB as the floor for clear
    speech [S90]; editors use -18 to -24 dB [S91][S92][S93]. HyperFrames' default bed is
    about 0.14 volume (about -17 dB) [S1].
48. Duck the music, do not just set it low: full level before the first word, down while
    anyone speaks, back up after. Then run the carve script on the bed [S2][S94].
49. Music choice: a steady, low-key bed with little energy under 150 Hz, which vanishes
    on phone speakers [S1]. For a seamless loop the music must loop too, or drop it [S17].
50. Loudness target: -14 LUFS integrated, true peak -1 dBTP or lower. YouTube normalises to
    about -14; TikTok and Meta publish no official number, so -14 is the safe default
    [S95][S96][S97][S1]. Use `npx hyperframes normalize-audio`.
51. Voice chain: highpass 80 Hz, +2.5 dB at 3 kHz if words blur, limiter last [S2].
52. Measure the render with `npx hyperframes audio <video> --json` and say it was measured,
    not heard [S1].

## 6. Platform versions

53. Build the 9:16 from the same script, not a crop of the 16:9 render. Letterboxing a 16:9
    clip uses only 56% of the screen height [S70][S71].
54. 9:16 length: 30-45 s. 15-30 s Shorts retain best, educational runs 35-45 s, and over
    45 s drops unless it is strong [S5]. Reels over 90 s lose reach [S74].
55. 16:9 length: 60-90 s. End screens need at least the last 5-20 s and a video of 25 s or
    more, so leave the final 5 s visually calm if one will be added [S20][S21].
56. 9:16 ending: loop it. The last line flows into the first and the last frame matches the
    first. Looping took one creator from 97% to 187% average viewed [S17][S66].
    Since 31 March 2025 every replay counts as a Shorts view [S19][S22].
57. Test the loop by playing it 3 times. If the restart jars, fix the ending [S76].
58. 16:9 ending: the takeaway line, then 1-2 s hold. No outro card longer than 5 s.
59. Export 1080x1920 for 9:16 and 1920x1080 for 16:9, both 30 fps [S1].
60. No other app's watermark on any version. Instagram limits reach on Reels with them [S75].

## 7. Quality checklist before render

Run every line. A "no" goes back to that section.

- [ ] Hook spoken in under 2 s, shown on screen in frame 1 with a real source visual.
- [ ] Word count inside budget (80-120 for 9:16, 160-230 for 16:9); the TTS file is timed.
- [ ] Every claim is in the fact table with its source sentence and URL.
- [ ] Attribution comes before each claim; unconfirmed items are hedged.
- [ ] No gap over 0.2 s left, except planned pauses before reveals (max 0.4 s).
- [ ] Zero filler words in the 9:16; zero in the 16:9 unless it is part of a quote.
- [ ] No frame holds over 3 s (9:16) or 8 s (16:9).
- [ ] Every number, name and claim has its graphic, timed to the spoken word.
- [ ] All text sits inside the safe box; captions in the middle third on 9:16.
- [ ] B-roll is real source material: screenshots, logos, the product itself. No stock.
- [ ] Music 18-22 dB under the voice and ducked; sound hits never on a word.
- [ ] Mix measured at -14 LUFS, true peak at or under -1 dBTP.
- [ ] 9:16 loops cleanly when played 3 times; 16:9 ends on the takeaway.
- [ ] No "check out the full video", no branded intro, no third-party watermark.
- [ ] `npx hyperframes check --json` passes; `snapshot --review` looked at [S1].
