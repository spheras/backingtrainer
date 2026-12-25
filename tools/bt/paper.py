"""python -m bt.paper   makes the paper on which the scores are printed: a tile that repeats without seams"""
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

N = 1024; r = np.random.default_rng(7)


def cloud(size):                                    # periodic noise with blots of about this many pixels
    x = gaussian_filter(r.standard_normal((N, N)), size, mode='wrap'); return x / x.std()


def fibres(n, lo, hi, width):
    im = Image.new('L', (N, N)); d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y, a, bend, L = r.uniform(0, N), r.uniform(0, N), r.uniform(0, 6.28), r.normal(0, .05), int(r.uniform(lo, hi)); p = []
        for _ in range(L): p.append((x, y)); x += 2 * np.cos(a); y += 2 * np.sin(a); a += bend + r.normal(0, .06)
        for dx in (-N, 0, N):
            for dy in (-N, 0, N): d.line([(u + dx, v + dy) for u, v in p], fill=int(r.uniform(90, 255)), width=width)
    return gaussian_filter(np.asarray(im, float) / 255, .6, mode='wrap')


def main():
    relief = .9 * cloud(1.1) + .8 * cloud(2.6) + .55 * cloud(7) + 5 * fibres(900, 12, 45, 1)
    slope = relief - np.roll(relief, (1, 1), (0, 1)); slope /= slope.std()          # light from the top left
    v = 1 + .0112 * slope + .006 * cloud(28) + .0045 * cloud(70) - .075 * fibres(80, 10, 34, 1)
    tint = .004 * cloud(45)
    rgb = np.stack([242 * v * (1 + tint * .3), 233 * v, 213 * v * (1 - tint * 1.6)], -1)
    out = Path(__file__).resolve().parents[2] / 'app/src/assets/paper.webp'
    Image.fromarray(np.clip(rgb, 0, 255).astype('uint8')).save(out, quality=78, method=6); print(out, out.stat().st_size // 1024, 'KB', rgb.mean((0, 1)).round())


if __name__ == '__main__': main()
