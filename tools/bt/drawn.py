# drawn.py DIR OUT (DIR: portraits drawn as engravings, one NAME.png each on a clear ground, or NAME.jpg on white, which is taken away here): greyscale busts, all with the face in the same place and of the same size as those of bust.py
import pathlib
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as nd

D, O = map(pathlib.Path, sys.argv[1:3])
O.mkdir(exist_ok=True, parents=True)
N = 480
FACE = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_alt2.xml")


def outline(im, k=7):
    """How much of each point is drawing: outside is the white reached from the edges without crossing a line. What the lower edge cuts goes on beyond it"""
    ink = np.pad(nd.binary_dilation(np.asarray(im) < 200, iterations=k), k)
    ink[-k:] = ink[-k - 1]
    body = nd.binary_erosion(nd.binary_fill_holes(ink), iterations=k)[k:-k, k:-k]
    lab, n = nd.label(body)
    body = lab == 1 + int(np.argmax(nd.sum(body, lab, range(1, n + 1))))
    return Image.fromarray(
        (nd.gaussian_filter(nd.binary_erosion(body).astype(float), 1.2) * 255).astype("uint8")
    )


for f in sorted([*D.glob("*.png"), *D.glob("*.jpg")]):
    im = Image.open(f)
    if f.suffix == ".jpg":
        im = im.convert("L")
        im = Image.merge("LA", [im, outline(im)])
    im = im.convert("RGBA")
    w, h = im.size
    flat = Image.new("RGBA", im.size, "white")
    flat.alpha_composite(im)
    grey = np.asarray(flat.convert("L").resize((w // 4, h // 4), Image.Resampling.BOX))
    found = [
        (s, (x + s / 2) * 4, (y + s / 2) * 4)
        for x, y, s, _ in FACE.detectMultiScale(grey, 1.05, 5, minSize=(w // 40, w // 40))
        if y * 4 < h * 0.4
    ]
    assert found, f"no face in {f.name}"
    s, cx, cy = max(found)
    side = min(s * 4 * 1.05 / 0.36, w)
    x0, y0 = cx - side / 2, cy - side * 0.37
    a = im.getchannel("A")
    im = Image.merge("LA", [flat.convert("L"), a]).convert("RGBA")
    im = im.transform(
        (N * 2, N * 2), Image.Transform.EXTENT, (x0, y0, x0 + side, y0 + side), Image.Resampling.BICUBIC
    )
    im = im.resize((N, N), Image.Resampling.LANCZOS)
    im.save(O / (f.stem + ".webp"), quality=78, alpha_quality=80, method=6)
    print(f.stem, round(side), (O / (f.stem + ".webp")).stat().st_size // 1024, "KB")
