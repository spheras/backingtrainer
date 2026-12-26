"""The icons of the app, from its picture (docs/icon.png, on a clear ground): python -m bt.icon"""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "app/public/icons"
TOP, BOTTOM = (44, 122, 123), (12, 32, 39)  # the teal of the app, down to its darkest
N = 1024


def ground():
    line = Image.new("RGBA", (1, N))
    for y in range(N):
        line.putpixel((0, y), (*(round(a + (b - a) * y / N) for a, b in zip(TOP, BOTTOM)), 255))
    return line.resize((N, N))


def put(stand, ground, width, at, point):
    """The stand, `width` of the side wide; what is at `point` of its height, at the height `at`"""
    k = width * N / stand.width
    s = stand.resize((round(stand.width * k), round(stand.height * k)), Image.Resampling.LANCZOS)
    layer = Image.new("RGBA", (N, N))
    layer.paste(s, (round((N - s.width) / 2), round(at * N - point * s.height)))
    return Image.alpha_composite(ground, layer)


def main():
    im = Image.open(ROOT / "docs/icon.png").convert("RGBA")
    stand = im.crop(im.getchannel("A").point(lambda v: 255 * (v > 20)).getbbox())
    near = put(stand, ground(), 0.88, 0.47, 0.32)  # near, with its feet out of the picture
    book = stand.crop((0, 0, stand.width, round(stand.height * 0.64)))  # for a tab of the browser
    for name, pic, size in (
        ("icon-512", near, 512),
        ("icon-192", near, 192),
        ("icon-180", near, 180),
        ("icon-maskable", put(stand, ground(), 0.6, 0.5, 0.42), 512),
        ("favicon", put(book, Image.new("RGBA", (N, N)), 1, 0.5, 0.5), 64),
        ("stand", put(stand, Image.new("RGBA", (N, N)), 0.98, 0.5, 0.5), 320),
    ):
        pic = pic.resize((size, size), Image.Resampling.LANCZOS)
        if name == "stand":
            pic.save(OUT / "stand.webp", quality=86, method=6)
        else:
            (pic if name == "favicon" else pic.convert("RGB")).save(OUT / f"{name}.png", optimize=True)
    # The one of the beginning (index.html), large and as it is, for the finest screens
    big = stand.resize((680, round(stand.height * 680 / stand.width)), Image.Resampling.LANCZOS)
    big.save(OUT / "splash.webp", quality=82, method=6)
    print("splash", big.size)


if __name__ == "__main__":
    main()
