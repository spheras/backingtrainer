# bust.py DIR OUT (DIR/raw: the pictures; DIR/cut-*: without their background, by rembg): greyscale busts on a clear ground, all with the face in the same place and of the same size
import pathlib
import sys

import cv2
import numpy as np
from PIL import Image

D = pathlib.Path(sys.argv[1])
O = pathlib.Path(sys.argv[2])
O.mkdir(exist_ok=True, parents=True)
N = 480
BI = {"andersen", "bach", "beethoven", "clara"}
IS = {"schumann", "rachmaninoff", "rimsky", "vivaldi", "bellini", "liszt"}
OVAL = {"gauntlett": (0.5, 0.42, 0.52, 0.46)}
SKIP = {"shield", "cornelius", "gauntlett", "carolan"}
# face: centre x, centre y, height, as fractions of the width, height, height of the picture (when the detector fails)
ALSO = {"purcell": (0.5, 0.46, 0.47, 0.45), "work": (0.5, 0.62, 0.6, 0.6), "silcher": (0.33, 0.5, 0.26, 1)}
LOW = {"satie": 0.8, "faure": 0.83, "puccini": 1.03}
HAND = {
    "faure": (0.55, 0.37, 0.27),
    "ligorio": (0.53, 0.23, 0.25),
    "tegner": (0.27, 0.27, 0.34),
    "gluck": (0.6, 0.24, 0.17),
    "beethoven": (0.52, 0.27, 0.29),
    "silcher": (0.4, 0.175, 0.16),
    "quantz": (0.41, 0.27, 0.2),
    "mozart": (0.55, 0.34, 0.33),
    "elgar": (0.33, 0.17, 0.2),
    "holmes": (0.62, 0.3, 0.3),
    "viardot": (0.47, 0.12, 0.15),
    "chaikovski": (0.5, 0.27, 0.27),
    "kohler": (0.52, 0.12, 0.15),
    "liliuokalani": (0.45, 0.24, 0.12),
    "clara": (0.52, 0.22, 0.13),
    "carolan": (0.58, 0.23, 0.24),
    "devienne": (0.68, 0.27, 0.25),
    "purcell": (0.5, 0.27, 0.3),
    "debussy": (0.57, 0.31, 0.27),
    "joplin": (0.5, 0.29, 0.38),
    "bellini": (0.55, 0.29, 0.21),
    "liszt": (0.5, 0.24, 0.2),
    "puccini": (0.48, 0.45, 0.46),
    "rimsky": (0.45, 0.4, 0.42),
    "tarrega": (0.55, 0.3, 0.36),
    "vivaldi": (0.48, 0.36, 0.24),
}
C = [
    cv2.CascadeClassifier(cv2.data.haarcascades + n)
    for n in ("haarcascade_frontalface_default.xml", "haarcascade_frontalface_alt2.xml")
]
for f in sorted((D / "raw").glob("*.img")):
    k = f.stem
    if k in SKIP:
        continue
    m = Image.open(f).convert("RGB")
    m.thumbnail((900, 1200))
    w, h = m.size
    rgb = np.asarray(m).astype(float)
    g = (rgb[..., 0] * 0.62 + rgb[..., 1] * 0.33 + rgb[..., 2] * 0.05).astype(
        "uint8"
    )  # red is kind to the skin of the old paintings
    if k in OVAL:
        cx, cy, rx, ry = OVAL[k]
        y, x = np.mgrid[:h, :w]
        r = np.hypot((x / w - cx) / rx, (y / h - cy) / ry)
        a = np.clip((1 - r) / 0.25, 0, 1)
    else:
        a = (
            np.asarray(
                Image.open(
                    D
                    / (
                        "cut-birefnet-portrait"
                        if k in BI
                        else "cut-isnet-general-use"
                        if k in IS
                        else "cut-u2net_human_seg"
                    )
                    / (k + ".png")
                )
            )[..., 3]
            / 255.0
        )
    if k in HAND:
        cx, cy, fh = HAND[k][0] * w, HAND[k][1] * h, HAND[k][2] * h
        how = "hand"
    else:
        best = []
        for c in C:
            for x, y, s, _ in c.detectMultiScale(g, 1.05, 5, minSize=(w // 10, w // 10)):
                if y < h * 0.5:
                    best.append((s, x + s / 2, y + s / 2))
        if not best:
            print("no face", k)
            continue
        s, cx, cy = max(best)
        fh = s * 1.05
        how = "found"
    side = min(fh / 0.36, (h * LOW.get(k, 0.97) - cy) / 0.63)
    x0 = cx - side / 2
    y0 = cy - side * 0.37
    e = max(2, int(side * 0.05))
    edge = np.ones((h, w))
    r = np.minimum(np.arange(w), np.arange(w)[::-1]) / e
    edge *= np.clip(r, 0, 1)[None]
    edge *= np.clip((h - 1 - np.arange(h)) / e, 0, 1)[:, None]
    a = np.clip((a - 0.12) / 0.8, 0, 1) * edge
    if k in ALSO:
        X, Y, rx, ry = ALSO[k]
        yy, xx = np.mgrid[:h, :w]
        a = a * np.clip((1 - np.hypot((xx / w - X) / rx, (yy / h - Y) / ry)) / 0.12, 0, 1)
    v = g[a > 0.6].astype(float)
    lo, hi = np.percentile(v, [1.5, 99])
    G = np.clip((g - lo) / (hi - lo), 0, 1)
    mid = np.median(G[a > 0.6])
    face = G[
        int(max(0, cy - fh * 0.4)) : int(cy + fh * 0.4), int(max(0, cx - fh * 0.3)) : int(cx + fh * 0.3)
    ].mean()
    G = G ** np.clip(np.log(0.66) / np.log(np.clip(face, 0.05, 0.95)), 0.55, 1.6)
    im = Image.merge(
        "LA", [Image.fromarray((G * 255).astype("uint8")), Image.fromarray((a * 255).astype("uint8"))]
    ).convert("RGBA")
    im = (
        im.transform((N, N), Image.Transform.EXTENT, (x0, y0, x0 + side, y0 + side), Image.Resampling.BICUBIC)
        if side < N * 2
        else im.crop((round(x0), round(y0), round(x0 + side), round(y0 + side))).resize(
            (N, N), Image.Resampling.LANCZOS
        )
    )
    p = np.asarray(im).copy()
    im = Image.fromarray(p)
    im.save(O / (k + ".webp"), quality=74, alpha_quality=70, method=6)
    print(k, how, round(side), end="; ")
print(sum(f.stat().st_size for f in O.glob("*.webp")) // 1024, "KB")
