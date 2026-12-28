"""The icons of the app and the pieces of its splash screen, from its pictures: python -m bt.icon

docs/icon-parts.webp has the stand, the book and the button one by one, and docs/icon-instruments.webp, the cap and the instruments
of the teachers. All together, without an instrument, because the academy is for everybody, they are docs/icon.png. In the splash screen
they come one by one, and each instrument goes to the card of its teacher."""

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "app/public/icons"
TOP, BOTTOM = (
    (255, 201, 87),
    (240, 128, 38),
)  # amber: the paper of the book stands out, and so does the icon among the others
N = 1024
# Each part: where it is in the picture of the parts; its scale, its turn in degrees and its centre in the finished one
PARTS = {
    "stand": ((170, 126, 1000, 961), 1.679, 0, (1023, 1131.5)),
    "book": ((1200, 268, 2088, 854), 1.297, 0, (1022.7, 889)),
    "play": ((455, 1187, 753, 1516), 1.19, 0, (1053, 896)),
    "cap": ((140, 244, 714, 564), 1.957, 0, (1024, 371.5)),
}
TASSEL = (1330, 1435)  # it hangs in front of the book; the rest of the cap is behind
FRAME = (326, 64, 1722, 1862)  # what is kept of the finished one
WIDE = 720  # of the splash screen, in points of the finest screens
INSTRUMENTS = {
    "flute": (300, 820, 560, 1375),
    "sax": (905, 820, 1175, 1375),
    "melodica": (1485, 820, 1815, 1375),
    "recorder": (2130, 820, 2390, 1375),
}


def ground():
    line = Image.new("RGBA", (1, N))
    for y in range(N):
        line.putpixel((0, y), (*(round(a + (b - a) * y / N) for a, b in zip(TOP, BOTTOM)), 255))
    return line.resize((N, N))


def put(pic, ground, width, top):
    """The picture, `width` of the side wide and in the middle, with its top at that height"""
    s = pic.resize((round(width * N), round(pic.height * width * N / pic.width)), Image.Resampling.LANCZOS)
    layer = Image.new("RGBA", (N, N))
    layer.paste(s, (round((N - s.width) / 2), round(top * N)))
    return Image.alpha_composite(ground, layer)


def badge(n: int = 96) -> Image.Image:
    """Two quavers in white: what the telephone draws in its bar for a notice, where only the shape counts"""
    im = Image.new("RGBA", (n * 4, n * 4))
    d, u = ImageDraw.Draw(im), n * 4 / 24
    for x in (6.5, 16.5):
        d.ellipse([(x - 3.6) * u, 15.4 * u, (x + 3.2) * u, 21 * u], fill="white")
        d.rectangle([(x + 1.4) * u, 4.5 * u, (x + 3.2) * u, 18.2 * u], fill="white")
    d.polygon([(7.9 * u, 3.6 * u), (19.7 * u, 2.4 * u), (19.7 * u, 7 * u), (7.9 * u, 8.2 * u)], fill="white")
    return im.resize((n, n), Image.Resampling.LANCZOS)


def printed(high: int = 360) -> Image.Image:
    """The icon in black and white, without a background, for the scores on paper (docs/icon-print.webp, drawn apart)"""
    im = Image.open(ROOT / "docs/icon-print.webp").convert("LA")
    return im.resize((round(im.width * high / im.height), high), Image.Resampling.LANCZOS)


def main():
    printed().save(OUT / "print.png", optimize=True)
    badge().save(OUT / "badge.png", optimize=True)
    im = together(1000)
    im = im.crop(im.getchannel("A").point(lambda v: 255 * (v > 20)).getbbox())
    im.save(ROOT / "docs/icon.png", optimize=True)
    clear = Image.new("RGBA", (N, N))
    near = put(im, ground(), 0.92, 0.05)  # near, with its feet out of the picture
    book = im.crop((0, 0, im.width, round(im.height * 0.73)))  # for a tab of the browser
    small = 0.98 * im.width / im.height
    for name, pic, size in (
        ("icon-512", near, 512),
        ("icon-192", near, 192),
        ("icon-180", near, 180),
        ("icon-maskable", put(im, ground(), 0.66, 0.11), 512),
        ("favicon", put(book, clear, 1, 0.05), 64),
        ("stand", put(im, clear, small, 0.01), 320),
    ):
        pic = pic.resize((size, size), Image.Resampling.LANCZOS)
        if name == "stand":
            pic.save(OUT / "stand.webp", quality=86, method=6)
        else:
            (pic if name == "favicon" else pic.convert("RGB")).save(OUT / f"{name}.png", optimize=True)
    together(WIDE, True)
    more = Image.open(ROOT / "docs/icon-instruments.webp").convert("RGBA")
    to = ROOT / "app/src/assets/instruments"
    to.mkdir(exist_ok=True)
    for name, box in INSTRUMENTS.items():
        s = more.crop(box)
        s = s.crop(s.getchannel("A").point(lambda v: 255 * (v > 20)).getbbox())
        s.resize((round(s.width * 300 / s.height), 300), Image.Resampling.LANCZOS).save(
            to / f"{name}.webp", quality=84, method=6
        )


def part(im, name, wide):
    """A part in its place, in a frame as the finished picture"""
    box, scale, turn, (x, y) = PARTS[name]
    k = scale * wide / (FRAME[2] - FRAME[0])
    s = im.crop(box)
    w, h = s.size
    if k < 1:  # first to its size and then turned: the other way it would be ragged
        s = s.resize((round(w * k), round(h * k)), Image.Resampling.LANCZOS)
    s = s.rotate(turn, Image.Resampling.BICUBIC, expand=True)
    to = wide / (FRAME[2] - FRAME[0])
    out = Image.new("RGBA", (wide, round((FRAME[3] - FRAME[1]) * to)))
    out.paste(s, (round((x - FRAME[0]) * to - s.width / 2), round((y - FRAME[1]) * to - s.height / 2)))
    return out


def shaded(layer, dx, dy, blur, colour, strength):
    """With its shadow under it"""
    a = Image.new("L", layer.size)
    a.paste(layer.getchannel("A"), (dx, dy))
    a = a.filter(ImageFilter.GaussianBlur(blur))
    under = Image.new("RGBA", layer.size, colour)
    under.putalpha(a.point(lambda v: round(v * strength)))
    return Image.alpha_composite(under, layer)


def together(wide, apart=False):
    """The whole picture; `apart`, each piece also on its own, for the splash screen"""
    parts, more = (Image.open(ROOT / f"docs/icon-{x}.webp").convert("RGBA") for x in ("parts", "instruments"))
    whole = book = None
    for name in PARTS:
        layer = part(more if name == "cap" else parts, name, wide)
        if name == "book":
            book = layer.getchannel("A")
        if name == "cap":
            k = wide / (FRAME[2] - FRAME[0])
            hides = book.copy()
            hides.paste(
                0, (round((TASSEL[0] - FRAME[0]) * k), 0, round((TASSEL[1] - FRAME[0]) * k), layer.height)
            )
            layer.putalpha(ImageChops.subtract(layer.getchannel("A"), hides))
        if name == "stand":  # its legs go out of the picture: softly
            w, h = layer.size
            fade = Image.new("L", (1, h))
            for y in range(h):
                fade.putpixel((0, y), round(255 * min(1, max(0, (0.95 - y / h) / 0.1))))
            layer.putalpha(ImageChops.multiply(layer.getchannel("A"), fade.resize((w, h))))
        if name == "play":
            layer = shaded(layer, *(round(v * wide / WIDE) for v in (3, 8, 9)), (150, 40, 30), 0.5)
        whole = Image.alpha_composite(whole, layer) if whole else layer
        if apart:
            a, b, c, d = layer.getbbox()
            layer.crop((a, b, c, d)).save(OUT / f"splash-{name}.webp", quality=84, method=6)
            w, h = layer.size
            # For the styles of index.html
            print(f"{name:6} left {a / w:.2%} top {b / h:.2%} width {(c - a) / w:.2%}   {c - a} x {d - b}")
    return whole


if __name__ == "__main__":
    main()
