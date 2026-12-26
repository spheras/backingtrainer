"""python -m bt.build [id ...]   renders pieces into app/public/content. Without ids, those whose recipe has changed."""

import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from . import level, render, score, tidy, voice
from .arrange import arrange
from .recipe import fingerprint

OUT = render.ROOT.parent / "app" / "public" / "content"
TEXTS = Path(__file__).resolve().parent.parent / "texts/en.txt"  # id|title|subtitle|about
CREDITS = "Sonidos: Salamander Grand Piano (Alexander Holm, CC BY 3.0) y VSCO 2 Community Edition (Versilian Studios, CC0)."


def quarters(sec, end, step):
    q = np.arange(0, end + 1e-6, step)
    return [round(float(x), 3) for x in q], [round(sec(x), 4) for x in q]


def package(d, meta, solo, fl, sec, end, step=0.25):
    """`fl`: the flute as it was performed. It is not kept: the app plays it again with the same strength in every note."""
    q, t = quarters(sec, end, step)
    lvl, why, pts, rng = level.grade(solo, sec, meta["key"])
    meta = {
        **meta,
        "level": meta.get("level") or lvl,
        "reasons": why,
        "points": pts,
        "range": rng,
        "keyName": score.keyname(meta["key"]),
        "end": end,
        "map": {"q": q, "t": t},
        "solo": voice.measured(fl, solo, sec),
    }
    (d / "piece.json").write_text(
        json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    return meta


def sample(d, fl, acc, solo, sec, seconds=22):
    """A taste of the piece for its page: everybody together, from the moment the tune begins"""
    a = max(0, int((sec(min(q for q, x, *_ in solo if x > 0)) - 0.25) * render.SR))
    x = (fl if acc is None else fl + acc.mean(1))[a : a + seconds * render.SR].copy()
    n, m = int(0.04 * render.SR), min(len(x) // 3, int(2.5 * render.SR))
    x[:n] *= np.linspace(0, 1, n)
    x[-m:] *= np.cos(np.linspace(0, np.pi / 2, m)) ** 2
    x = resample_poly(x, 320, 441) * min(3, 0.8 / np.abs(x).max())
    sf.write(
        str(d / "sample.mp3"),
        x.astype("f4"),
        32000,
        format="MP3",
        subtype="MPEG_LAYER_III",
        compression_level=0.65,
    )


def keep(path, x):
    """MP3 gives back peaks a little higher than what it was given: never over the top"""
    render.save(path, x)
    top = float(np.abs(sf.read(path, dtype="float32")[0]).max())
    if top > 1:
        render.save(path, x * (0.97 / top))


def recipe(p):
    return fingerprint(vars(p), ("arrange.py", "render.py"), kind="v")  # v: the flute is played by the app


def one(p):
    t0 = time.time()
    d = OUT / p.id
    d.mkdir(parents=True, exist_ok=True)
    solo = p.notes()
    parts = p.band or arrange(p)
    score.write(p, d / "score.musicxml")
    tidy.tidy(d / "score.musicxml")
    _, end, bars = score.verify(d / "score.musicxml", solo)
    assert abs(end - p.end) < 1e-6 and len(bars) == p.bars, (
        f"{p.id}: the score lasts {end} quarters in {len(bars)} bars, the music {p.end} in {p.bars}"
    )
    sec = render.clock(p)
    fl, acc, dry = render.perform(p, parts, sec, solo, p.id)
    err = render.onsets(dry, solo, sec)
    med = float(np.median(err))
    p90 = np.percentile(np.abs(err - med), 90)
    assert len(err) >= min(6, len(solo) // 6) and abs(med) < 30, (
        f"{p.id}: flute sounds {med:.0f} ms away from the score ({len(err)} notes measured)"
    )
    keep(d / "backing.mp3", acc)
    sample(d, fl, acc, solo, sec)
    band = {render.INST[k][6]: 0 for k in parts}
    meta = dict(
        id=p.id,
        title=p.title,
        subtitle=p.subtitle,
        composer=p.composer,
        collection=p.collection,
        kids=p.kids,
        level=p.level,
        bpm=p.bpm,
        meter=list(p.meter),
        beat=p.beat,
        swing=p.swing,
        key=p.key,
        bars=p.bars,
        duration=round(len(fl) / render.SR, 2),
        instrument="Flauta",
        palette=list(p.palette),
        ambience=p.ambience,
        fire=[b * p.bar for b in p.fire],
        about=p.about,
        rights=p.rights,
        credits=CREDITS,
        parts=list(band),
        band=[[k, round(q, 3), round(x, 3), n] for k, v in parts.items() for q, x, n in v],
        recipe=recipe(p),
    )
    m = package(d, meta, solo, fl, sec, p.end)
    return f"{p.id:20} nivel {m['level']} ({m['points']}) {m['duration']:.0f}s  flauta {med:+.0f}±{p90:.0f} ms ({len(err)}/{len(solo)})  {sum(f.stat().st_size for f in d.iterdir()) / 1e6:.1f} MB  {time.time() - t0:.0f}s  {'; '.join(m['reasons'])}"


def index():
    order = [
        "Primeros pasos",
        "Fiesta",
        "Calentar",
        "Canciones del mundo",
        "Irlanda y Escocia",
        "Bailes",
        "Navidad",
        "Jazz y swing",
        "Grandes melodías",
        "Canciones de concierto",
        "Sonatas",
        "Estudios",
        "Flauta sola",
        "Dúos de flauta",
        "Música antigua",
        "Repertorio",
    ]
    L = []
    for f in OUT.glob("*/piece.json"):
        m = json.loads(f.read_text(encoding="utf-8"))
        s = m["solo"]
        k = max(1, len(s) // 28)
        L.append(
            {
                x: m[x]
                for x in (
                    "id",
                    "title",
                    "subtitle",
                    "composer",
                    "collection",
                    "kids",
                    "level",
                    "duration",
                    "bpm",
                    "beat",
                    "keyName",
                    "palette",
                    "ambience",
                    "instrument",
                    "range",
                )
            }
            | {
                "contour": [n[2] for n in s[::k]][:32],
                "size": sum(x.stat().st_size for x in f.parent.iterdir()),
                "rev": m["recipe"] + hashlib.sha1((f.parent / "score.musicxml").read_bytes()).hexdigest()[:4],
            }
            | {x: True for x in ("alone", "duo") if m.get(x)}
        )
    L.sort(
        key=lambda m: (
            order.index(m["collection"]) if m["collection"] in order else 99,
            m["level"],
            m["title"],
        )
    )
    W = [
        x.split("|") for x in (TEXTS.parent / "works.txt").read_text(encoding="utf-8").splitlines() if x
    ]  # works in several movements: id|about|about, in English
    (OUT / "index.json").write_text(
        json.dumps(
            {"version": 1, "works": {w: es for w, es, _ in W}, "pieces": L}, ensure_ascii=False, indent=1
        ),
        encoding="utf-8",
    )
    print(len(L), "pieces in the index")
    rows = [x.split("|") for x in TEXTS.read_text(encoding="utf-8").splitlines() if x]
    T = {r[0]: dict(zip(("title", "subtitle", "about"), r[1:], strict=True)) for r in rows}
    assert len(T) == len(rows), "repeated in en.txt"
    lack = [m["id"] for m in L if m["id"] not in T]
    (OUT / "en.json").write_text(
        json.dumps(
            {w: {"about": en} for w, _, en in W} | {m["id"]: T[m["id"]] for m in L if m["id"] in T},
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )
    for w in {m["id"].rsplit("-", 1)[0] for m in L if m["title"].endswith(" · 1")} - {w for w, *_ in W}:
        print("WITHOUT A TEXT (tools/texts/works.txt):", w)
    if lack:
        print("WITHOUT ENGLISH (tools/texts/en.txt):", *lack)


def main(ids):
    from . import check, folk, lied, pieces, world

    ALL = pieces.ALL + folk.pieces() + world.pieces() + lied.pieces(ids)
    assert len({p.id for p in ALL}) == len(ALL)

    def stale(p):
        f = OUT / p.id / "piece.json"
        return not f.exists() or json.loads(f.read_text(encoding="utf-8")).get("recipe") != recipe(p)

    todo = [p for p in ALL if (p.id in ids if ids else stale(p))]
    bad = 0
    render.attacks(list(render.INST))
    with ProcessPoolExecutor(3) as ex:
        for p, f in [(p, ex.submit(one, p)) for p in todo]:
            try:
                print(f.result(), flush=True)
            except Exception as e:
                bad += 1
                print("FAILED", p.id, type(e).__name__, e, flush=True)
    index()
    return bad + check.main([p.id for p in todo]) if todo else bad


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
