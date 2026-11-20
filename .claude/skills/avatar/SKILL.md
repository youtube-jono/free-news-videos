---
name: avatar
description: Optional paid upgrade - put an AI presenter (HeyGen avatar) reading the /edit script into the same 9:16 edit. Uses HeyGen credits, so it asks before spending. Trigger on "/avatar", "add an avatar", "AI presenter".
---

# /avatar (optional, not free)

**Reads:** `references/avatar/playbook.md`, `projects/<slug>/script.txt`, the `/edit` short project
**Writes:** `outputs/news-avatar-9x16.mp4`

1. Say in one line that this is the only paid step (HeyGen credits) and wait for a yes.
2. `npx hyperframes auth status`. Not signed in: ask them to run `npx hyperframes auth login`.
3. Generate the presenter with `/media-use` (HeyGen avatar, portrait, reading `script.txt`), using
   `--plan` first to show the cost, then the real call.
4. Swap `assets/voice.wav` for the avatar video in the short: the avatar fills the bottom half
   (`<video data-has-audio="true">`), graphics stay in the top half, captions stay in the safe zone.
5. Re-run the transcript on the avatar audio so captions match, then lint, snapshot, render, loudnorm.
