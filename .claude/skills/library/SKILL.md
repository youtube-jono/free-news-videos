---
name: library
description: Build a reusable motion-graphics library for news videos from the free HyperFrames registry, styled to the channel, with a gallery page of every element playing. Trigger on "/library", "build my library", "add an element".
---

# /library

**Reads:** `references/library/playbook.md`, `context/channel.md`, `outputs/1-setup.html` (setup must pass first)
**Writes:** `library/` (a HyperFrames project), `library/elements.json`, `outputs/library/*.mp4`, `outputs/2-library.html`

1. `npx hyperframes catalog --json` lists 400+ free blocks. Pick the starter set from the playbook
   (headline, news ticker, lower third, two caption styles, stat card, count-up, chart, screenshot zoom,
   marker highlight, quote card, logo sting, whip pan, subscribe card). An argument like
   `/library add <name>` adds one more.
2. `npx hyperframes init library --non-interactive --skip-skills`, then
   `npx hyperframes add <names...> --no-clipboard` inside it.
3. Sample content: screenshot the story's source page headless (Playwright, `headless=True`,
   1920x1080) into `library/assets/`. Never a visible browser.
4. Restyle to `context/channel.md`: accent, font, channel name, avatar. Replace every vendor brand
   (sample names, logos, avatars) with the channel's own.
5. One entry per element in `library/elements.json`: file, duration, label, when to use, variables,
   and a background (`bg` colour or `bg_image` for overlays). Then `python3 code/render_library.py`
   renders each to `outputs/library/<name>.mp4` and writes the gallery.
6. Look at a frame of every clip (ffmpeg one frame each, tile them) before you call it done.

## Gotchas found building this
- A mounted block loses its root `id`, so CSS written as `#nt-root ...` stops applying.
  Rewrite those selectors to `[data-composition-id="<id>"]`.
- Every host with `data-composition-src` needs `data-composition-id` (lint error otherwise).
- `ui-focus-zoom` reads its screenshot from `<template data-slot="ui-focus-zoom-screen">` at document
  level, outside the host clip.
- Fonts in a host resolve only when the family name appears in real CSS (`font-family:Inter`),
  not only inside a custom property.
- Blocks with text baked in (captions, ticker, stat card) are edited in their file, not via variables.
