# drawn.py DIR OUT (DIR: portraits drawn as engravings, one NAME.png each, on a clear ground): greyscale busts, all with the face in the same place and of the same size as those of bust.py
import pathlib
import sys

import cv2
import numpy as np
from PIL import Image

D, O = map(pathlib.Path, sys.argv[1:3])
O.mkdir(exist_ok=True, parents=True)
N = 480
FACE = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_alt2.xml")
for f in sorted(D.glob("*.png")):
    im = Image.open(f).convert("RGBA")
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
