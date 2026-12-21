# Collage maker: a Claude skill by niko_builds

Tell Claude the story, and it builds the collage, plus the layers to animate it.

It picks stickers from the free [niko_builds collage library](https://github.com/nackythearchi-collab/Library), lays them out with paper shadows and a slight tilt, and hands back the finished frame and one layer per sticker, ready for Premiere, After Effects or CapCut.

**[⬇ Download collage-maker.zip](https://github.com/nackythearchi-collab/Collagemaker/raw/main/collage-maker.zip)**

---

## Install

**Claude app (web or desktop)**
1. Download `collage-maker.zip` (don't unzip it).
2. In Claude, open **Plugins → Add → Upload plugin**.
3. Choose the zip. Done.

**Claude Code**
1. Download and unzip it.
2. Move the `collage-maker` folder into `~/.claude/skills/`.
3. Start a new session.

## Use it

Just ask, in plain words:

> Make a Greek summer collage for a Reel, titled SUMMER CUT.

> Old Hollywood collage on a black background, frame layout, keep the middle clear.

> Use my photo as the background and add sea and sky stickers around it.

> Make a collage from these cut-outs. *(attach your own transparent PNGs)*

Then adjust it the same way: "swap the yacht", "more space at the top", "try another layout".

## What you get

| File | What it's for |
|---|---|
| `collage.png` | The finished frame |
| `layers/00_background.png` | The background on its own |
| `layers/01_…png`, `02_…` | One full-frame transparent PNG per sticker, in stacking order. Drop them on a timeline a few frames apart to animate each sticker popping in |
| `layout.json` | Each sticker's position, scale and rotation |

## Options

| | |
|---|---|
| **Layouts** | `scatter` (loose, playful) · `frame` (stickers around the edges, middle clear) · `stack` (a pile in the lower third) |
| **Formats** | Reel/Story `1080x1920` (default) · post `1080x1350` · square `1080x1080` · landscape `1920x1080` |
| **Background** | Warm paper (default), any colour, or your own photo |
| **Stickers** | White-border stickers (default) or clean cut-outs, from the library or your own folder |
| **Title** | Optional bold title in a clear area |

## The stickers

All stickers come from the **niko_builds collage library**: CC0, free for anything, commercial included, with no credit needed. The skill always reads the live library, so new stickers show up automatically.

Want your cut-out in there? Upload it on the library site. Every submission is reviewed and credited to your handle.

## Requirements

Claude installs these itself when it runs the skill: Python 3 with `pillow` and `numpy`. It needs internet access to fetch stickers from GitHub, unless you use your own cut-outs.

## Files

```
collage-maker/
  SKILL.md            instructions Claude follows
  scripts/collage.py  the layout and export script
collage-maker.zip     the same folder, zipped for upload
```

---

Made by niko_builds. Stickers are CC0.
