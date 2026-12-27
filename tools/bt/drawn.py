"""A teacher out of two drawn sheets: the least that one needs to speak, to blink and to make four gestures. This is how Bruno and Lía were made.

python -m bt.drawn FOLDER FACES.png GESTURES.png WHOLE [LOOK.png]

FACES has six pictures, three by two: closed smile, A, E, O, eyes closed and big smile. GESTURES has four in a row: holding the instrument, playing it,
clapping, and a finger up. Neither has a background. WHOLE is how many pixels of the gestures, from the hair down, have to be seen. FOLDER is the
`teacher` of the library where they live: the drawings go there, and the place of each one to its teacher.json, for ui/Face.vue.
For four sheets, with moods and two moments in each gesture, see bt/teacher.py.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from bt.maestro import nearest, small
from bt.teacher import gentler, grey, over, patch, picture

WIDE, TALL, BOX, HIGH, SCALE = 626, 876, 760, 860, 0.72
NAMES = ("shut", "a", "e", "o", "lids", "happy")
GESTURES = ("hold", "play", "clap", "mind")
places = {}


def runs(row):
    "from where to where there is something"
    d = np.flatnonzero(np.diff(np.r_[0, row.astype(int), 0]))
    return [(int(a), int(b)) for a, b in zip(d[::2], d[1::2]) if b - a > 40]


def cut(path):
    "each figure of a sheet, by rows: its box"
    im = np.array(Image.open(path).convert("RGBA")).astype(float)
    there = im[..., 3] > 40
    out = []
    for a, b in runs(there.sum(1) > 3):
        out += [(x0, a, x1, b) for x0, x1 in runs(there[a:b].sum(0) > 3)]
    return im, out


def oval(cx, cy, rx, ry, soft):
    y, x = np.mgrid[0:TALL, 0:WIDE]
    k = np.clip((1 - np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)) / soft, 0, 1)
    return k * k * (3 - 2 * k)


def jaw(cx, cy):
    """from the nose to the neck and from cheek to cheek: whoever opens the mouth lowers the chin, and an oval round the lips would leave the open
    mouth on the closed chin"""
    y, x = np.mgrid[0:TALL, 0:WIDE].astype(float)
    half = np.interp(y, [cy + 25, cy + 60, cy + 74], [150, 112, 88])
    k = np.clip((half - np.abs(x - cx)) / 12, 0, 1)
    k *= np.interp(y, [cy - 92, cy - 56, cy + 128, cy + 165], [0, 1, 1, 0])
    return k * k * (3 - 2 * k)


def inside(a, cx, cy):
    "from where to where an open mouth is dark, without the beard that may be below"
    x, y = round(cx), round(cy)
    dark = np.flatnonzero(grey(a)[y - 40 : y + 60, x - 50 : x + 50].min(1) < 55)
    end = np.flatnonzero(np.diff(dark) > 8)
    return y - 40 + int(dark[0]), y - 40 + int(dark[end[0]] if len(end) else dark[-1])


def features(shut, lids, wide):
    "where the eyes and the mouth are: what is different when they close, and when it opens"

    def middle(a, b, y0, y1):
        d = np.abs(grey(a) - grey(b))[y0:y1, 150:480]
        d[d < 30] = 0
        y, x = np.nonzero(d)
        return float(np.average(x, weights=d[y, x])) + 150, float(np.average(y, weights=d[y, x])) + y0

    eyes = middle(shut, lids, 230, 420)
    mouth = middle(shut, wide, 420, 560)
    return eyes, mouth


def save(a, name, k=None):
    high, wide = a.shape[:2]
    x0, y0, x1, y1 = 0, 0, wide, high
    if k is not None:
        y, x = np.nonzero(k > 0.004)
        x0, y0 = (int(v.min()) // 25 * 25 for v in (x, y))
        x1, y1 = (int(v.max()) // 25 * 25 + 25 for v in (x, y))
        a = patch(a, k)
    size = (round((x1 - x0) * SCALE), round((y1 - y0) * SCALE))
    im = picture(a).crop((x0, y0, x1, y1)).resize(size, Image.LANCZOS)
    im.save(OUT / f"{name}.webp", quality=84, method=6, alpha_quality=90)
    places[name] = [round(100 * v, 3) for v in (x0 / wide, y0 / high, (x1 - x0) / wide)]


def put(face, mask, at):
    "a piece of the face, where the face is in the gesture"
    size = (round(at[2]), round(at[2] * TALL / WIDE))
    box = picture(np.zeros((HIGH, BOX, 4)))
    box.paste(picture(patch(face, mask)).resize(size, Image.LANCZOS), (round(at[0]), round(at[1])))
    return box


if __name__ == "__main__":
    OUT, whole = Path(sys.argv[1]), int(sys.argv[4])
    im, boxes = cut(sys.argv[2])
    c = {}
    for n, (x0, y0, x1, y1) in zip(NAMES, boxes):
        # With the shoulders to the edge; whoever is taller loses a little of the shoulders and nothing of the hair
        top, left = min(y0 - 3, y1 - TALL), (x0 + x1 - WIDE) // 2
        c[n] = im[top : top + TALL, left : left + WIDE].copy()
    (ex, ey), (mx, my) = features(c["shut"], c["lids"], c["a"])
    print("eyes", round(ex), round(ey), "mouth", round(mx), round(my))
    # Lined up by the nose and the ears, which do not move
    a, b, l, r = round(ey + 25), round(my - 62), 130, 500
    want = grey(c["shut"])[a:b, l:r]
    for n in NAMES[1:]:
        d, x, y = nearest(want, grey(c[n]), range(l - 14, l + 15), range(a - 14, a + 15))
        c[n] = np.roll(c[n], (a - y, l - x), (0, 1))
        print(n, "moved", x - l, y - a, round(d, 1))
    top, low = inside(c["a"], mx, my)
    print("inside of the mouth", top, low)
    c["a"] = gentler(c["a"], top, low, 0.6)
    mouth = jaw(mx, my)
    lids = np.maximum(oval(ex - 64, ey, 60, 50, 0.3), oval(ex + 64, ey, 60, 50, 0.3))
    save(c["shut"], "face")
    for n in ("a", "e", "o"):
        save(c[n], n, mouth)
    save(c["happy"], "happy", mouth)
    save(c["lids"], "lids", lids)
    save(c["happy"], "eyes", oval(ex, ey - 6, 150, 84, 0.3))
    seen = [
        c["shut"],
        *(over(c["shut"], c[n], mouth) for n in ("a", "e", "o")),
        over(c["shut"], c["lids"], lids),
    ]

    im, boxes = cut(sys.argv[3])
    k = HIGH / whole
    for name, (x0, y0, x1, _) in zip(GESTURES, boxes):
        # The face in it: how large, and where
        there = grey(im)
        best = (1e9,)
        for size in np.arange(0.56, 0.9, 0.01):
            w = grey(small(c["happy"], size))[
                round(a * size) : round(b * size), round(l * size) : round(r * size)
            ]
            mid, eyes = (x0 + x1) / 2 - WIDE * size / 2 + l * size, y0 + a * size
            d, x, y = nearest(
                w[::3, ::3],
                there[::3, ::3],
                range(round(mid / 3) - 28, round(mid / 3) + 29),
                range(round(eyes / 3) - 14, round(eyes / 3) + 15),
            )
            best = min(best, (d, float(size), x * 3, y * 3))
        for size in np.arange(best[1] - 0.008, best[1] + 0.009, 0.002):
            w = grey(small(c["happy"], size))[
                round(a * size) : round(b * size), round(l * size) : round(r * size)
            ]
            d, x, y = nearest(w, there, range(best[2] - 6, best[2] + 7), range(best[3] - 6, best[3] + 7))
            best = min(best, (d, float(size), x, y))
        d, size, x, y = best
        x, y = x - round(l * size), y - round(a * size)
        left, top = round(x + WIDE * size / 2 - BOX / k / 2), y0 - 4
        print(name, "face at", x - x0, y - y0, "size", round(size, 3), "difference", round(d, 1))
        box = np.zeros((whole, round(BOX / k), 4))
        p, q = max(x0 - 6, left), min(x1 + 6, left + box.shape[1])
        part = im[top : top + whole, p:q]
        box[: part.shape[0], p - left : q - left] = part
        save(small(box, k), name)
        at = ((x - left) * k, (y - top) * k, WIDE * size * k)
        base = picture(small(box, k))
        if name == "play":  # with the instrument in the mouth nobody speaks: another mouth would rub it out
            seen.append(np.array(base).astype(float))
            continue
        places[name + ".head"] = [round(100 * v, 3) for v in (at[0] / BOX, at[1] / HIGH, at[2] / BOX)]
        if name == "hold":
            # The second moment: the eyes closed
            shut = np.array(put(c["lids"], lids, at)).astype(float)
            save(shut, "hold2", (shut[..., 3] > 2).astype(float))
        for n, m in (("a", mouth), ("lids", lids)):
            both = base.copy()
            both.alpha_composite(put(c[n], m, at))
            seen.append(np.array(both).astype(float))
    own = OUT / "teacher.json"
    says = json.loads(own.read_text(encoding="utf8")) if own.exists() else {}
    says["places"] = places
    own.write_text(json.dumps(says, ensure_ascii=False, indent=2) + "\n", encoding="utf8", newline="\n")
    print(sum(f.stat().st_size for f in OUT.glob("*.webp")) // 1000, "kB in", OUT)
    if len(sys.argv) > 5:
        look = Image.new("RGB", (400 * 5, 470 * 3), (12, 32, 39))
        for i, s in enumerate(seen):
            p = picture(s)
            p.thumbnail((400, 460))
            look.paste(p, (400 * (i % 5), 470 * (i // 5)), p)
        look.save(sys.argv[5])
