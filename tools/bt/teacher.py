"""The teacher of the app: four drawn sheets, turned into a face, the pieces that move over it and the gestures.

python -m bt.teacher FACES.png MOODS.png GESTURES.png GESTURES2.png [LOOK.png]

Each sheet has six pictures, three by two, without background. The face is the first of FACES with the closed mouth of the fourth. Every mouth, every pair
of eyes and every mood is a patch with a soft edge, lined up by the nose, so that nothing else moves when she speaks. GESTURES2 is the second moment of each
gesture; when it can be, only what changes is kept. The mouths serve for the gestures too: `head` says where the face falls in each one. Where everything goes is written in
places.json, for ui/Face.vue.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parents[2] / "app/src/assets/teacher"
WIDE, TALL = 626, 876
COLUMNS, ROWS = (51, 711, 1371), (130, 1121)
NAMES = ("e", "a", "o", "shut", "happy", "down")
# How far each one is from the first, by the nose and by the eyes
NOSE = {"e": (0, 0), "a": (1, -8), "o": (1, -1), "shut": (0, 4), "happy": (2, -9)}
EYES = {"shut": (0, 3), "happy": (2, -8)}
MOODS = ("listen", "serious", "think", "surprise", "proud", "wait")
SCALE = 0.72
# The gestures: columns that belong to each one, and where the corner and the size of the face fall in them (found by likeness)
GESTURES = {
    "play": ((40, 716), None),
    "flute": ((729, 1349), (842.9, 141.1, 0.625)),
    "clap": ((1393, 1990), (1498.9, 141.1, 0.625)),
    "mind": ((48, 677), (179.2, 1143.8, 0.635)),
    "count": ((676, 1367), (863.9, 1128.1, 0.625)),
    "cross": ((1403, 1973), (1498.0, 1136.0, 0.63)),
}
BOX, HIGH, FEET = 760, 860, (1006, 1997)
places = {}


def sheet(path):
    return np.array(Image.open(path).convert("RGBA")).astype(float)


def cells(im):
    return [im[ROWS[k // 3] :, COLUMNS[k % 3] :][:TALL, :WIDE].copy() for k in range(6)]


def moved(a, d):
    return np.roll(a, (-d[1], -d[0]), (0, 1))


def grey(a):
    k = a[..., 3:] / 255
    return (a[..., :3] * k + 128 * (1 - k)).mean(2)


def aside(a, b, box=(165, 235, 465, 440), far=16):
    "how many pixels `b` has moved from `a`, by the eyes and the nose"
    x0, y0, x1, y1 = box
    want, there = grey(a)[y0:y1, x0:x1], grey(b)
    tries = (
        (np.abs(want - there[y0 + dy : y1 + dy, x0 + dx : x1 + dx]).mean(), dx, dy)
        for dy in range(-far, far + 1)
        for dx in range(-far, far + 1)
    )
    return min(tries)[1:]


def oval(cx, cy, rx, ry, soft):
    "1 inside, 0 outside, and in between a slope of `soft` (a share of the radius)"
    y, x = np.mgrid[0:TALL, 0:WIDE]
    r = np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
    k = np.clip((1 - r) / soft, 0, 1)
    return k * k * (3 - 2 * k)


MOUTH = {
    "e": oval(311, 487, 118, 92, 0.35),
    "a": oval(311, 500, 136, 114, 0.27),
    "o": oval(311, 487, 118, 96, 0.35),
    "shut": oval(311, 487, 118, 92, 0.35),
    "happy": oval(311, 480, 146, 112, 0.3),
}
LIDS = np.maximum(oval(235, 322, 66, 56, 0.25), oval(395, 322, 66, 56, 0.25))
SMILING = oval(315, 312, 175, 98, 0.3)
FACE = oval(313, 372, 172, 218, 0.24)


def over(a, b, k):
    return a * (1 - k[..., None]) + b * k[..., None]


def gentler(a, top=458, low=522, k=0.6):
    "nobody speaks with the mouth so open: what is inside is flattened, and the chin comes up with it"
    y = np.arange(TALL, dtype=float)
    up = (low - top) * (1 - k)
    src = np.where(y < top, y, np.where(y < low - up, top + (y - top) / k, y + up))
    src = np.clip(src, 0, TALL - 1)
    lo = np.floor(src).astype(int)
    hi, f = np.minimum(lo + 1, TALL - 1), (src - lo)[:, None, None]
    return a[lo] * (1 - f) + a[hi] * f


def patch(a, k):
    p = a.copy()
    p[..., 3] *= k
    return p


def picture(a):
    return Image.fromarray(np.clip(a, 0, 255).round().astype("uint8"))


def save(a, name, k=None):
    "the part of the picture where `k` is not nothing"
    high, wide = a.shape[:2]
    if k is None:
        x0, y0, x1, y1 = 0, 0, wide, high
    else:
        y, x = np.nonzero(k > 0.004)
        # by 25, which are whole pixels at SCALE
        x0, y0 = (int(v.min()) // 25 * 25 for v in (x, y))
        x1, y1 = (int(v.max()) // 25 * 25 + 25 for v in (x, y))
        a = patch(a, k)
    im = picture(a).crop((x0, y0, x1, y1))
    size = (round((x1 - x0) * SCALE), round((y1 - y0) * SCALE))
    im.resize(size, Image.LANCZOS).save(OUT / f"{name}.webp", quality=84, method=6, alpha_quality=90)
    places[name] = [round(100 * v, 3) for v in (x0 / wide, y0 / high, (x1 - x0) / wide)]


def gesture(im, name, row):
    "cut out in a box of its own, with the head in the middle (the one who plays needs all the room on one side)"
    (x0, x1), head = GESTURES[name]
    left = round(head[0] + WIDE * head[2] / 2 - BOX / 2) if head else 0
    top = FEET[row] - HIGH
    box = np.zeros((HIGH, BOX, 4))
    a, b = max(x0, left, 0), min(x1, left + BOX)
    box[:, a - left : b - left] = im[top : top + HIGH, a:b]
    if head:
        places[name + ".head"] = [
            round(100 * v, 3) for v in ((head[0] - left) / BOX, (head[1] - top) / HIGH, WIDE * head[2] / BOX)
        ]
    return box


def changed(a, b):
    "where the second moment is different, with some room round it"
    d = np.abs(a - b).max(2) > 34
    im = Image.fromarray((d * 255).astype("uint8")).filter(ImageFilter.MinFilter(5))
    im = im.filter(ImageFilter.MaxFilter(35)).filter(ImageFilter.GaussianBlur(6))
    return np.clip(np.array(im).astype(float) / 255 * 1.6, 0, 1)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    c = dict(zip(NAMES, cells(sheet(sys.argv[1]))))
    base = over(c["e"], moved(c["shut"], NOSE["shut"]), MOUTH["shut"])
    save(base, "face")
    save(c["down"], "down")
    seen = []
    for n in ("e", "a", "o", "happy"):
        m = moved(c[n], NOSE[n])
        if n == "a":
            m = gentler(m)
        save(m, n, MOUTH[n])
        c[n] = m
    save(moved(c["shut"], EYES["shut"]), "lids", LIDS)
    save(moved(cells(sheet(sys.argv[1]))[4], EYES["happy"]), "eyes", SMILING)
    for n, m in zip(MOODS, cells(sheet(sys.argv[2]))):
        d = aside(base, m)
        print(n, "moved", d)
        m = moved(m, d)
        save(m, n, FACE)
        seen.append(over(base, m, FACE))
    one, two = sheet(sys.argv[3]), sheet(sys.argv[4])
    for i, n in enumerate(GESTURES):
        a, b = gesture(one, n, i // 3), gesture(two, n, i // 3)
        k = changed(a, b)
        save(a, n)
        # A hand that leaves its place over nothing would still be seen below: then the second moment is whole
        save(b, n + "2", k if n in ("flute", "clap", "cross") else None)
        seen += [a, over(a, b, k)]
        if head := GESTURES[n][1]:  # speaking, to see that the mouth fits
            px, py, w = places[n + ".head"]
            size = (round(WIDE * head[2]), round(TALL * head[2]))
            say = picture(patch(c["a"], MOUTH["a"])).resize(size, Image.LANCZOS)
            p = picture(a)
            p.alpha_composite(say, (round(px * BOX / 100), round(py * HIGH / 100)))
            seen.append(np.array(p).astype(float))
        else:
            seen.append(a)
    rows = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in places.items())  # as Prettier has it
    (OUT / "places.json").write_text(f"{{\n{rows}\n}}\n", encoding="utf8", newline="\n")
    print(sum(f.stat().st_size for f in OUT.glob("*.webp")) // 1000, "kB in", OUT)
    if len(sys.argv) > 5:
        look = Image.new("RGB", (400 * 6, 470 * 4), (12, 32, 39))
        for i, s in enumerate(seen):
            p = picture(s)
            p.thumbnail((400, 460))
            look.paste(p, (400 * (i % 6), 470 * (i // 6)), p)
        look.save(sys.argv[5])
