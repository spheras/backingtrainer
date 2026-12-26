"""A picture made for a piece (an engraving on a transparent ground; on white it is cut out here) -> its cover: python -m bt.scene picture.png <id> [left top side]   (which part, as fractions of the width; all of it if they are not given)
Writes app/src/assets/scenes/<id>.webp, in grey and without the paper: the cover tints it with the colours of the piece."""

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

OUT = Path(__file__).resolve().parents[2] / "app/src/assets/scenes"
N = 600


def cut(g, w, h, k):
    """What is inside the outline of the figure"""
    ink = nd.binary_dilation(g < 215, iterations=k)
    ink = np.pad(ink, k)
    ink[-k:] = ink[
        -k - 1
    ]  # the lines, thick enough to close the gaps between them; what the lower edge cuts goes on beyond it
    body = nd.binary_erosion(nd.binary_fill_holes(ink), iterations=k)[k:-k, k:-k] | (g < 170)
    lab, n = nd.label(body)
    size = nd.sum(body, lab, range(1, n + 1))
    body = np.isin(lab, [i + 1 for i, s in enumerate(size) if s > 0.002 * w * h])
    return nd.gaussian_filter(body.astype(float), w / 1400), body


def scene(path, id, x=0.0, y=0.0, side=1.0):
    im = Image.open(path)
    clear = np.asarray(im.convert("RGBA"))[..., 3] / 255
    im = im.convert("L")
    w, h = im.size
    g = np.asarray(im).astype(float)
    k = max(3, round(w * 0.012))
    a, body = (clear, clear > 0.9) if clear.min() == 0 else cut(g, w, h, k)
    lo, hi = np.percentile(g[body], [1, 97])
    v = np.clip((g - lo) / (hi - lo), 0, 1)
    out = Image.merge(
        "LA", [Image.fromarray((v * 255).astype("uint8")), Image.fromarray((a * 255).astype("uint8"))]
    ).convert("RGBA")
    out = out.crop([round(q * w) for q in (x, y, x + side, y + side)]).resize(
        (N, N), Image.Resampling.LANCZOS
    )
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / f"{id}.webp"
    out.save(f, quality=62, alpha_quality=70, method=6)
    return f


if __name__ == "__main__":
    f = scene(sys.argv[1], sys.argv[2], *map(float, sys.argv[3:6]))
    print(f, f.stat().st_size // 1024, "KB")
