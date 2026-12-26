"""The head of the academy, who receives whoever arrives: two drawn sheets, turned into four gestures that speak.

python -m bt.maestro FACES.png GESTURES.png [LOOK.png]

FACES has six pictures, three by two: closed smile, A, E, O, eyes closed and big smile. GESTURES has four in a row: arms open, writing in the book,
presenting somebody and the baton raised. Neither has a background. Each mouth is a patch with a soft edge, taken from FACES, and brought to the size,
the place and the colour of the face of each gesture (found by likeness). Where everything goes is written in places.json, for ui/Maestro.vue.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from bt.teacher import grey, picture, sheet

OUT = Path(__file__).resolve().parents[2] / "app/src/assets/maestro"
LEFT, TOP, WIDE, TALL = (51, 712, 1372), (180, 1170), 624, 826
NAMES = ("shut", "a", "e", "o", "lids", "happy")
# What does not move from one face to another, to line them up: the nose and the ears
NOSE = (110, 240, 520, 370)
# Columns of each gesture and the middle of the head. The one who presents somebody is half turned: no mouth would fit him.
GESTURES = {
    "arms": (0, 740, 379),
    "book": (742, 1360, 1046),
    "show": (1360, 1932, 1612),
    "baton": (1932, 2688, 2327),
}
TURNED = ("show",)
BOX, HIGH, BELOW = 780, 860, 1183
SCALE = 0.72
places = {}


def oval(cx, cy, rx, ry, soft):
    y, x = np.mgrid[0:TALL, 0:WIDE]
    k = np.clip((1 - np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)) / soft, 0, 1)
    return k * k * (3 - 2 * k)


MOUTH = oval(315, 432, 128, 112, 0.32)
PARTS = {
    "shut": MOUTH,
    "e": MOUTH,
    "o": MOUTH,
    "a": oval(315, 440, 134, 124, 0.3),
    "lids": np.maximum(oval(243, 268, 64, 50, 0.3), oval(387, 268, 64, 50, 0.3)),
}


def small(a, k):
    "the picture `k` times as large, with the colour of the edges kept"
    a = a.copy()
    a[..., :3] *= a[..., 3:] / 255
    size = (round(a.shape[1] * k), round(a.shape[0] * k))
    b = np.stack(
        [
            np.array(Image.fromarray(a[..., i].astype("float32")).resize(size, Image.LANCZOS))
            for i in range(4)
        ],
        2,
    )
    b[..., :3] /= np.maximum(b[..., 3:], 1) / 255
    return np.clip(b, 0, 255).astype(float)


def nearest(want, there, xs, ys):
    "where `want` looks most like `there`, whatever the light: (difference, x, y)"
    h, w = want.shape
    want = want - want.mean()
    best = (1e9, 0, 0)
    for y in ys:
        for x in xs:
            b = there[y : y + h, x : x + w]
            if b.shape == want.shape:
                best = min(best, (float(np.abs(want - b + b.mean()).mean()), x, y))
    return best


def fit(face, there, middle):
    "how large the face is in the gesture, and where its corner falls"
    x0, y0, x1, y1 = 130, 215, 500, 400
    best = (1e9,)
    for size in np.arange(0.54, 0.62, 0.005):
        want = grey(small(face, size))[
            round(y0 * size) : round(y1 * size), round(x0 * size) : round(x1 * size)
        ]
        left = round(middle - 315 * size + x0 * size)
        d, x, y = nearest(
            want[::2, ::2], there[::2, ::2], range(left // 2 - 9, left // 2 + 10), range(200, 262)
        )
        best = min(best, (d, float(size), x * 2 - round(x0 * size), y * 2 - round(y0 * size)))
    d, size, x, y = best
    want = grey(small(face, size))[round(y0 * size) : round(y1 * size), round(x0 * size) : round(x1 * size)]
    a, b = x + round(x0 * size), y + round(y0 * size)
    d, a, b = nearest(want, there, range(a - 3, a + 4), range(b - 3, b + 4))
    return size, a - round(x0 * size), b - round(y0 * size), d


def coloured(a, there, k):
    "with the light and the colour that the gesture has where the patch ends"
    edge = (k > 0.02) & (k < 0.6) & (a[..., 3] > 250) & (there[..., 3] > 250)
    a = a.copy()
    for i in range(3):
        p, q = a[..., i][edge], there[..., i][edge]
        a[..., i] = (a[..., i] - np.median(p)) * np.clip(q.std() / p.std(), 0.85, 1.15) + np.median(q)
    return np.clip(a, 0, 255)


def save(a, name):
    y, x = np.nonzero(a[..., 3] > 1)
    x0, y0 = (int(v.min()) // 25 * 25 for v in (x, y))
    x1, y1 = (int(v.max()) // 25 * 25 + 25 for v in (x, y))
    size = (round((x1 - x0) * SCALE), round((y1 - y0) * SCALE))
    im = picture(a).crop((x0, y0, x1, y1)).resize(size, Image.LANCZOS)
    im.save(OUT / f"{name}.webp", quality=84, method=6, alpha_quality=90)
    places[name] = [round(100 * v, 3) for v in (x0 / BOX, y0 / HIGH, (x1 - x0) / BOX)]


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    faces, gestures = sheet(sys.argv[1]), sheet(sys.argv[2])
    c = {n: faces[TOP[i // 3] :, LEFT[i % 3] :][:TALL, :WIDE].copy() for i, n in enumerate(NAMES)}
    x0, y0, x1, y1 = NOSE
    want = grey(c["shut"])[y0:y1, x0:x1]
    for n in NAMES[1:]:
        d, x, y = nearest(want, grey(c[n]), range(x0 - 12, x0 + 13), range(y0 - 12, y0 + 13))
        c[n] = np.roll(c[n], (y0 - y, x0 - x), (0, 1))
        print(n, "moved", x - x0, y - y0, round(d, 1))
    seen = []
    for name, (a, b, middle) in GESTURES.items():
        left, top = middle - BOX // 2, BELOW - HIGH
        box = np.zeros((HIGH, BOX, 4))
        a, b = max(a, left, 0), min(b, left + BOX, gestures.shape[1])
        box[:, a - left : b - left] = gestures[top:BELOW, a:b]
        save(box, name)
        seen.append(box)
        if name in TURNED:
            continue
        size, x, y, d = fit(c["e"], grey(gestures), middle)
        x, y = x - left, y - top
        print(name, "face at", x, y, "size", round(size, 3), "difference", round(d, 1))
        for n, k in PARTS.items():
            p = small(c[n], size)
            h, w = p.shape[:2]
            k = np.array(Image.fromarray(k.astype("float32")).resize((w, h), Image.BILINEAR))
            whole, mask = np.zeros((HIGH, BOX, 4)), np.zeros((HIGH, BOX))
            # Above the hair there is nothing to patch
            up = max(0, -y)
            whole[y + up : y + h, x : x + w], mask[y + up : y + h, x : x + w] = p[up:], k[up:]
            whole = coloured(whole, box, mask)
            whole[..., 3] *= mask
            save(whole, f"{name}.{n}")
            both = picture(box)
            both.alpha_composite(picture(whole))
            seen.append(np.array(both).astype(float))
    rows = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in places.items())  # as Prettier has it
    (OUT / "places.json").write_text(f"{{\n{rows}\n}}\n", encoding="utf8", newline="\n")
    print(sum(f.stat().st_size for f in OUT.glob("*.webp")) // 1000, "kB in", OUT)
    if len(sys.argv) > 3:
        look = Image.new("RGB", (400 * 6, 430 * 4), (28, 90, 92))
        cells = [s for i, s in enumerate(seen)]
        for i, s in enumerate(cells):
            p = picture(s).crop((230, 0, 550, 344)) if i not in (0, 12) else picture(s)
            p = p.resize((400, 430), Image.LANCZOS)
            look.paste(p, (400 * (i % 6), 430 * (i // 6)), p)
        look.save(sys.argv[3])
