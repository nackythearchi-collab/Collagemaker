"""Collage maker: lay out cut-out stickers into a frame, export the image and its layers.

  python collage.py --list
  python collage.py --tags sea,summer --count 6 --layout scatter --out out
  python collage.py --ids sky/seaplane,sky/cloud-01 --bg photo.jpg --title "TITLE"
Needs: pillow, numpy.
"""
import argparse, io, json, math, random, sys, urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

LIB = "https://raw.githubusercontent.com/nackythearchi-collab/Library/main/"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "collage-maker"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def manifest(base):
    return json.loads(fetch(base + "manifest.json"))["assets"]


def load_local(folder):
    out = []
    for p in sorted(Path(folder).glob("*.png")):
        out.append({"id": p.stem, "name": p.stem.replace("-", " ").title(), "tags": [], "path": str(p)})
    return out


def sticker_image(asset, base, clean):
    if "path" in asset:
        return Image.open(asset["path"]).convert("RGBA")
    rel = asset["files"]["clean" if clean else "sticker"]
    return Image.open(io.BytesIO(fetch(base + rel))).convert("RGBA")


def paper(w, h, seed):
    rng = np.random.default_rng(seed)
    base = np.array([233, 228, 216], np.float32)
    n = rng.normal(0, 7, (h // 2, w // 2)).astype(np.float32)
    n = np.array(Image.fromarray(n).resize((w, h), Image.BILINEAR))
    fine = rng.normal(0, 4, (h, w)).astype(np.float32)
    img = np.clip(base[None, None, :] + (n + fine)[..., None], 0, 255).astype(np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    v = 1 - 0.18 * (((xx - w / 2) / w) ** 2 + ((yy - h / 2) / h) ** 2) * 2
    return Image.fromarray((img * v[..., None]).clip(0, 255).astype(np.uint8)).convert("RGBA")


def background(spec, w, h, seed):
    if not spec:
        return paper(w, h, seed)
    if spec.startswith("#"):
        return Image.new("RGBA", (w, h), spec)
    return ImageOps.fit(Image.open(spec).convert("RGBA"), (w, h), Image.LANCZOS)


def shadowed(img, rot):
    img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
    a = img.split()[3]
    pad = max(8, img.width // 25)
    canvas = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (20, 16, 10, 0))
    sh.putalpha(a.point(lambda v: int(v * 0.38)))
    canvas.alpha_composite(sh, (pad + pad // 3, pad + pad // 2))
    canvas = Image.fromarray(np.array(canvas)).filter(ImageFilter.GaussianBlur(pad / 3))
    canvas.alpha_composite(img, (pad, pad))
    return canvas


def place(layout, sizes, w, h, rng, clear):
    """Greedy collage placement. sizes = [(pw, ph)] of each rotated piece, biggest first.
    Pieces may overlap a little and bleed off the edge slightly; the clear zone stays mostly free."""
    placed, out = [], []
    def overlap(a, b):
        ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
        return ix * iy
    for k, (pw, ph) in enumerate(sizes):
        best, bs = None, 1e9
        for _ in range(500):
            if layout == "stack":
                cx = w * rng.uniform(0.25, 0.75); cy = h * rng.uniform(0.55, 0.85)
            elif layout == "frame":
                side = rng.random()
                if side < 0.5:
                    cx = rng.choice([rng.uniform(0, w * 0.22), rng.uniform(w * 0.78, w)]); cy = rng.uniform(0, h)
                else:
                    cx = rng.uniform(0, w); cy = rng.choice([rng.uniform(0, h * 0.2), rng.uniform(h * 0.8, h)])
            else:
                cx = rng.uniform(w * 0.1, w * 0.9); cy = rng.uniform(h * 0.08, h * 0.92)
            b = (cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2)
            area = pw * ph
            ov = sum(overlap(b, q) for q in placed) / area
            vis = (min(b[2], w) - max(b[0], 0)) * (min(b[3], h) - max(b[1], 0)) / area
            pen = abs(ov - (0.3 if layout == "stack" else 0.12)) * 2 + max(0, 0.85 - vis) * 6
            if layout == "frame":
                pen += max(0, 0.82 - vis) * 4
            if clear:
                pen += overlap(b, clear) / area * 5
            if pen < bs:
                bs, best = pen, (cx, cy, b)
        placed.append(best[2]); out.append(best[:2])
    return out


def font(size):
    for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/Library/Fonts/Arial Bold.ttf",
              "C:/Windows/Fonts/arialbd.ttf", "DejaVuSans-Bold.ttf"]:
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            continue
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--ids", default="")
    ap.add_argument("--tags", default="")
    ap.add_argument("--count", type=int, default=6)
    ap.add_argument("--layout", choices=["scatter", "frame", "stack"], default="scatter")
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--bg", default="")
    ap.add_argument("--title", default="")
    ap.add_argument("--clean", action="store_true")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--local", default="")
    ap.add_argument("--library", default=LIB, help="base URL of a library with manifest.json")
    ap.add_argument("--out", default="collage_out")
    a = ap.parse_args()

    base = a.library if a.library.endswith("/") else a.library + "/"
    assets = load_local(a.local) if a.local else manifest(base)
    if a.list:
        for s in assets:
            print(f"{s['id']:<40} {', '.join(s.get('tags', []))}")
        return

    rng = random.Random(a.seed)
    if a.ids:
        want = [i.strip() for i in a.ids.split(",") if i.strip()]
        by = {s["id"]: s for s in assets}
        missing = [i for i in want if i not in by]
        if missing:
            sys.exit(f"not in the library: {', '.join(missing)} (run --list)")
        pick = [by[i] for i in want]
    else:
        tags = {t.strip().lower() for t in a.tags.split(",") if t.strip()}
        pool = [s for s in assets if not tags or tags & set(s.get("tags", [])) or any(t in s["id"] for t in tags)]
        if not pool:
            sys.exit("no stickers match those tags (run --list)")
        rng.shuffle(pool)
        pick = pool[: a.count]

    w, h = (int(v) for v in a.size.lower().split("x"))
    bg = background(a.bg, w, h, a.seed)
    clear = (w * 0.1, h * 0.4, w * 0.9, h * 0.6) if a.title else None
    if a.layout == "frame" and not clear:
        clear = (w * 0.24, h * 0.3, w * 0.76, h * 0.7)
    imgs = [sticker_image(st, base, a.clean) for st in pick]
    n = len(pick)
    cover = {"scatter": 0.85, "frame": 0.75, "stack": 0.6}[a.layout]
    weights = [rng.uniform(0.7, 1.0) for _ in range(n)]
    if n > 2:
        weights[rng.randrange(n)] = 1.7                       # one hero piece
    tot = sum(weights)
    pieces = []
    for st, img, wt in zip(pick, imgs, weights):
        target = cover * w * h * wt / tot
        sc = math.sqrt(target / (img.width * img.height))
        sc = min(sc, 0.95 * w / img.width, 0.6 * h / img.height)
        im = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.LANCZOS)
        rot = rng.uniform(-8, 8)
        pieces.append((st, shadowed(im, rot), sc, rot))
    order = sorted(range(n), key=lambda i: pieces[i][1].width * pieces[i][1].height, reverse=True)
    centers = place(a.layout, [pieces[i][1].size for i in order], w, h, rng, clear)

    out = Path(a.out); (out / "layers").mkdir(parents=True, exist_ok=True)
    for f in (out / "layers").glob("*.png"):
        f.unlink()
    frame = bg.copy()
    bg.save(out / "layers" / "00_background.png")
    layout = {"size": [w, h], "layout": a.layout, "seed": a.seed, "stickers": []}
    for z, (i, (cx, cy)) in enumerate(zip(order, centers), 1):
        st, piece, sc, rot = pieces[i]
        x, y = int(cx - piece.width / 2), int(cy - piece.height / 2)
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        layer.paste(piece, (x, y), piece)
        frame.alpha_composite(layer)
        slug = st["id"].replace("/", "_")
        layer.save(out / "layers" / f"{z:02d}_{slug}.png")
        layout["stickers"].append({"z": z, "id": st["id"], "name": st.get("name"), "center": [round(cx), round(cy)],
                                   "scale": round(sc, 4), "rotation": round(rot, 2), "layer": f"layers/{z:02d}_{slug}.png"})
    if a.title:
        d = ImageDraw.Draw(frame)
        size = int(w * 0.12)
        f = font(size)
        while d.textlength(a.title, font=f) > w * 0.84 and size > 20:
            size -= 4; f = font(size)
        tw = d.textlength(a.title, font=f)
        tx, ty = (w - tw) / 2, h * 0.5 - size * 0.6
        d.text((tx + size * 0.05, ty + size * 0.06), a.title, font=f, fill=(20, 16, 10, 140))
        d.text((tx, ty), a.title, font=f, fill=(245, 242, 235, 255), stroke_width=max(2, size // 18), stroke_fill=(20, 16, 10, 255))
        layout["title"] = a.title
    frame.convert("RGB").save(out / "collage.png", optimize=True)
    (out / "layout.json").write_text(json.dumps(layout, indent=2))
    print(f"collage.png + {len(pick)} sticker layers -> {out}/ ({w}x{h}, {a.layout})")
    for st in layout["stickers"]:
        print(f"  {st['z']:02d} {st['id']}")


if __name__ == "__main__":
    main()
