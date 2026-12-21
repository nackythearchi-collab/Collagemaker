---
name: collage-maker
description: Build collage frames and posters from the free niko_builds sticker library (or your own cut-outs). Picks stickers that fit a story, lays them out with paper shadows and rotation, and exports the finished image plus separate layers for animating in Premiere, After Effects or CapCut. Use for collage edits, sticker collages, scrapbook frames, Reel covers and "make a collage about…" requests.
---

# Collage maker

Makes a collage from cut-out stickers and hands back the finished frame **and** its layers, so the person can animate the stickers popping in.

Stickers come from the niko_builds collage library (CC0, free to use):
`https://raw.githubusercontent.com/nackythearchi-collab/Library/main/manifest.json`
The person can also point at their own folder of transparent PNGs.

## 1. Understand the brief

Work out, from the request (ask only if it's truly unclear):
- **Story / theme**: e.g. "Greek summer", "old Hollywood premiere", "a day at sea".
- **Format**: Reel or Story `1080x1920` (default), post `1080x1350`, square `1080x1080`, landscape `1920x1080`.
- **Background**: their photo or video frame, a colour, or the default paper.
- **Space to keep clear**: a title, a face, or the middle of the frame.

## 2. Pick stickers

List what's available first:

```bash
pip install pillow numpy --quiet
python scripts/collage.py --list
```

Choose 4–8 stickers that tell the story together: one or two big "hero" pieces, the rest supporting. Mix packs if it helps the story. Wipes (tall plants, curtains, film reels) work best on the frame edges. If nothing fits, say so and offer the green-screen-sticker skill to make new ones.

## 3. Build it

```bash
python scripts/collage.py --ids sky/seaplane,mediterranean/motor-yacht,sky/cloud-01 \
  --layout frame --size 1080x1920 --title "SUMMER CUT" --out collage_out
```

Options:
- `--ids a,b,c` exact stickers, or `--tags sea,summer --count 6` to pick by tag.
- `--layout scatter` (default, loose and playful) · `frame` (stickers hug the edges, middle stays clear) · `stack` (an overlapping pile in the lower third).
- `--bg photo.jpg` or `--bg "#1b1b1b"`. Default is warm paper with grain.
- `--clean` uses borderless cut-outs instead of white-border stickers.
- `--title "TEXT"` adds a bold title in the clear area.
- `--seed 7` reshuffles the layout. Same seed, same result.
- `--local my_folder/` uses the person's own transparent PNGs instead of the library.

## 4. Hand it back

The output folder holds:
- `collage.png`: the finished frame.
- `layers/`: `00_background.png` plus one full-frame transparent PNG per sticker (`01_…png`, `02_…`), stacked in order. Drop them on a timeline to animate each sticker in.
- `layout.json`: each sticker's position, scale and rotation.

Show `collage.png`. Offer one round of changes in plain words: "swap the yacht", "more space at the top", "try the frame layout". Rerun with a new `--seed` for a fresh arrangement. Credit is not required (CC0), but mention the library if the person asks where the stickers come from.
