"""python -m bt.paper [name ...]   makes the papers on which the scores are printed: tiles that repeat without seams"""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

N = 1024; OUT = Path(__file__).resolve().parents[2] / 'app/src/assets'; r = np.random.default_rng(7)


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


def lit(relief): s = relief - np.roll(relief, (1, 1), (0, 1)); return s / s.std()          # light from the top left
def mix(a, b, k): return np.asarray(a, float) * (1 - k[..., None]) + np.asarray(b, float) * k[..., None]
def soft(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def paper():
    slope = lit(.9 * cloud(1.1) + .8 * cloud(2.6) + .55 * cloud(7) + 5 * fibres(900, 12, 45, 1))
    v = 1 + .0112 * slope + .006 * cloud(28) + .0045 * cloud(70) - .075 * fibres(80, 10, 34, 1); tint = .004 * cloud(45)
    return np.stack([242 * v * (1 + tint * .3), 233 * v, 213 * v * (1 - tint * 1.6)], -1)


def white(): return np.array([249, 248, 245.]) * (1 + .0055 * lit(cloud(1.2) + .7 * cloud(3)) + .002 * cloud(40))[..., None]


def parchment():
    age = .5 + .2 * cloud(120) + .1 * cloud(34) + .07 * cloud(11) + .05 * cloud(3); c = mix((238, 221, 184), (208, 180, 131), np.clip(age, 0, 1)); vein = np.exp(-(np.abs(cloud(26) + .25 * cloud(8)) / .03) ** 2)
    return c * (1 + .013 * lit(cloud(1.4) + cloud(5)) - .028 * vein * soft(cloud(50), -.3, 1) - .06 * soft(cloud(2.4), 2.6, 3.6))[..., None]


def kraft():
    c = np.array([205, 173, 130]) * (1 + .017 * lit(cloud(1) + .6 * cloud(3)) + .009 * cloud(14))[..., None]
    c = mix(c, (150, 114, 74), .42 * fibres(1500, 5, 22, 1)); return mix(c, (238, 216, 180), .5 * fibres(1100, 5, 20, 1))


def watercolour():
    a, b, d = cloud(105) + .3 * cloud(30), cloud(90) + .35 * cloud(24), cloud(5)
    c = mix((247, 246, 241), (190, 220, 226), .62 * soft(a, -.6, 2.2)); c = mix(c, (244, 212, 200), .42 * soft(b, 0, 2.4)); edge = np.exp(-((a - .15) / .05) ** 2) * soft(cloud(60), -.2, 1.2)
    return c * (1 + .014 * lit(cloud(2.2) + 1.5 * d) - .03 * edge)[..., None]


def slate():
    """A blackboard wiped by hand: wide strokes in one direction and in another, never along the staffs"""
    k = np.fft.fftfreq(N) * N; w = np.fft.fft2(r.standard_normal((N, N))); u, v = np.meshgrid(k, k); wipe = 0
    for a, b in ((1, 2), (-1, 3)): L = np.hypot(a, b); x = np.fft.ifft2(w * np.exp(-((u * a + v * b) / L / 5) ** 2 - ((u * b - v * a) / L / 46) ** 2)).real; wipe = wipe + x / x.std()
    return mix((37, 53, 48), (150, 165, 155), np.clip(.05 + .022 * wipe + .02 * cloud(80) + .01 * cloud(1), 0, 1))


def walnut():
    """The grain goes up and down, across the staffs, so that it is never taken for a line"""
    x = np.arange(N)[None, :] / N * 2 * np.pi; bend = gaussian_filter(r.standard_normal((N, N)), (190, 34), mode='wrap'); bend /= bend.std()
    ring = .5 + .5 * np.sin(x * 7 + 1.6 * bend + .9 * np.sin(x * 2)); grain = gaussian_filter(r.standard_normal((N, N)), (70, .9), mode='wrap'); grain /= grain.std(); pore = soft(gaussian_filter(r.standard_normal((N, N)), (9, .6), mode='wrap') * 8, 1.9, 3.2)
    return mix((47, 30, 21), (62, 40, 27), ring) * (1 + .04 * grain + .015 * cloud(1) - .2 * pore)[..., None]


ALL = dict(paper=paper, white=white, parchment=parchment, kraft=kraft, watercolour=watercolour, slate=slate, walnut=walnut)


def main(names):
    global r
    for n in names or ALL:
        r = np.random.default_rng(7); x = ALL[n](); f = OUT / f'{n}.webp'; Image.fromarray(np.clip(x, 0, 255).astype('uint8')).save(f, quality=78 if n == 'paper' else 72, method=6); print(f, f.stat().st_size // 1024, 'KB', x.mean((0, 1)).round())


if __name__ == '__main__': main(sys.argv[1:])
