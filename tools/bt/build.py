"""python -m bt.build [id ...]   renders pieces into app/public/content. Without ids, those whose recipe has changed."""

import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from . import adapted, guest, level, library, orchestra, render, score, tidy, voice
from .arrange import arrange
from .recipe import fingerprint

OUT = Path(os.environ.get("BT_CONTENT", render.ROOT.parent / "app/public/content"))
TEXTS = Path(__file__).resolve().parent.parent / "texts"
# Our pieces are published as anybody else's: with the card of a library beside the list
WHO = {
    "id": "tutti",
    "name": "Tutti Academy",
    "about": "The pieces that come with Tutti Academy, which any instrument can play.",
    "by": "Tutti Academy",
    "contact": "https://github.com/tutti-academy/tutti-academy.github.io/issues",
    "languages": ["en", "es"],
    "licence": "GPL-3.0-only",
}
# What only a flute would play goes with its teacher, to https://github.com/tutti-academy/tutti-flute (bt/shelf.py). The app keeps what any instrument can.
THEIRS = {
    "Repertoire",
    "Arrangements",
    "Counterpoint",
    "Sonatas",
    "Solo flute",
    "Studies",
    "Flute duets",
    "With the teacher",
    "For the recorder",
}
CREDITS = "Sounds: Piano in 162 (Ivy Audio), Cams Flute (Campbell Barton) and VSCO 2 Community Edition (Versilian Studios, CC0)."
CREDITS_ORCHESTRA = "Sounds: Piano in 162 (Ivy Audio), Cams Flute (Campbell Barton), VSCO 2 Community Edition and Versilian Community Sample Library (Versilian Studios, CC0), and Meta Open Sound (CC0)."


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


def sounds(id):
    """Whose are the sounds of a piece of ours"""
    if not orchestra.source(id):
        return CREDITS
    more = guest.credits(orchestra.load(id))
    return CREDITS_ORCHESTRA + (f" With {' and '.join(more)}." if more else "")


def recipe(p):
    # v: the flute is played by the app
    written = orchestra.source(p.id)
    if written:
        text = written.read_text(encoding="utf-8")
        shared = (
            ("patterns.py",)
            if "bt.patterns" in text
            else ("patterns.py", "small.py")
            if "bt.small" in text
            else ()
        )
        return fingerprint(vars(p), ("band.py", "players.py", "render.py", *shared, str(written)), kind="v")
    return fingerprint(vars(p), ("arrange.py", "render.py"), kind="v")


def one(p):
    t0 = time.time()
    d = OUT / p.id
    d.mkdir(parents=True, exist_ok=True)
    solo = p.notes()
    score.write(p, d / "score.musicxml")
    tidy.tidy(d / "score.musicxml")
    _, end, bars = score.verify(d / "score.musicxml", solo)
    assert abs(end - p.end) < 1e-6 and len(bars) == p.bars, (
        f"{p.id}: the score lasts {end} quarters in {len(bars)} bars, the music {p.end} in {p.bars}"
    )
    sec = render.clock(p)
    if orchestra.source(p.id):
        fl, acc, dry, parts, around = orchestra.perform(p, sec, solo)
    else:
        around = None
        parts = p.band or arrange(p)
        fl, acc, dry = render.perform(p, parts, sec, solo, p.id)
    err = render.onsets(dry, solo, sec)
    med = float(np.median(err))
    p90 = np.percentile(np.abs(err - med), 90)
    assert len(err) >= min(6, len(solo) // 6) and abs(med) < 30, (
        f"{p.id}: flute sounds {med:.0f} ms away from the score ({len(err)} notes measured)"
    )
    keep(d / "backing.mp3", acc)
    sample(d, fl, acc[: len(fl)], solo, sec)
    band = {render.INST[k][6] if k in render.INST else k: 0 for k in parts}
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
        instrument="Flute",
        palette=list(p.palette),
        ambience=p.ambience,
        fire=[b * p.bar for b in p.fire],
        about=p.about,
        rights=p.rights,
        credits=sounds(p.id),
        parts=list(band),
        band=[[k, round(q, 3), round(x, 3), n] for k, v in parts.items() for q, x, n in v],
        recipe=recipe(p),
        **({"round": around} if around else {}),
    )
    m = package(d, meta, solo, fl, sec, p.end)
    return f"{p.id:20} level {m['level']} ({m['points']}) {m['duration']:.0f}s  flute {med:+.0f}±{p90:.0f} ms ({len(err)}/{len(solo)})  {sum(f.stat().st_size for f in d.iterdir()) / 1e6:.1f} MB  {time.time() - t0:.0f}s  {'; '.join(m['reasons'])}"


def digest(f):
    return hashlib.sha1(f.read_bytes()).hexdigest()[:4]


def index():
    order = [
        "First steps",
        "Party",
        "Warm-ups",
        "Songs of the world",
        "Ireland and Scotland",
        "Dances",
        "Christmas",
        "Jazz and swing",
        "Great melodies",
        "Concert songs",
        "Sonatas",
        "Studies",
        "Solo flute",
        "Flute duets",
        "Counterpoint",
        "With the teacher",
        "For the recorder",
        "Early music",
        "Repertoire",
        "Arrangements",
    ]
    L, counted, kinds = [], forms(), versions()
    for f in OUT.glob("*/piece.json"):
        m = json.loads(f.read_text(encoding="utf-8"))
        if m["collection"] in THEIRS and not m.get("private"):
            continue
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
                "rev": m["recipe"] + digest(f.parent / "score.musicxml"),
                "words": digest(f),
            }
            | {x: True for x in ("alone", "duo") if m.get(x)}
            | ({"rounds": True} if m.get("round") else {})
            | ({"orchestra": True} if (orchestra.HERE / f"{m['id']}.py").exists() else {})
            | (
                {"voices": [[min(n[2] for n in m[x]), max(n[2] for n in m[x])] for x in ("solo", "second")]}
                if m.get("duo")
                else {}
            )
            | ({"version": kinds[m["id"]]} if m["id"] in kinds else {})
            | ({"forms": counted[m["id"]]} if m["id"] in counted else {})
        )
    L.sort(
        key=lambda m: (
            order.index(m["collection"]) if m["collection"] in order else 99,
            m["level"],
            m["title"],
        )
    )
    works = dict(lines("works.txt"))  # works in several movements: id|about
    (OUT / "index.json").write_text(
        json.dumps({"version": 1, "works": works, "pieces": L}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print(len(L), "pieces in the index")
    rows = [
        *lines("es.txt"),
        *adapted.texts(),
    ]  # id|title|subtitle|about, also for the works, which only have the last
    T = {r[0]: {k: v for k, v in zip(("title", "subtitle", "about"), r[1:], strict=True) if v} for r in rows}
    assert len(T) == len(rows), "repeated in es.txt"
    known = {m["id"] for m in L} | works.keys()
    (OUT / "es.json").write_text(
        json.dumps({k: v for k, v in T.items() if k in known}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    library.seal(OUT, WHO | {"instruments": sorted({m["instrument"] for m in L})})
    for w in {m["id"].rsplit("-", 1)[0] for m in L if m["title"].endswith(" · 1")} - works.keys():
        print("WITHOUT A TEXT (tools/texts/works.txt):", w)
    lack = sorted(known - T.keys())
    if lack:
        print("WITHOUT SPANISH (tools/texts/es.txt):", *lack)


def forms():
    """Those of counterpoint, and how their voices go together: id|two voices, canon"""
    return {k: v.split(", ") for k, v in lines("forms.txt")} | adapted.forms()


VERSIONS = ("easy", "short", "main", "whole")


def versions():
    """The works that have more than one version, or only a part of them here: id|the id that names the work|easy, short, main (that has no label) or whole.
    One alone is told only if it is short: that is what nobody would guess"""
    out = {k: {"of": of, "kind": kind} for k, of, kind in lines("versions.txt")}
    for k, v in out.items():
        same = [x["kind"] for x in out.values() if x["of"] == v["of"]]
        assert v["kind"] in VERSIONS and len(same) == len(set(same)), f"versions.txt: {k}"
        assert len(same) > 1 or v["kind"] == "short", f"versions.txt: {k} has no other version"
    return out


def lines(name):
    return [x.split("|") for x in (TEXTS / name).read_text(encoding="utf-8").splitlines() if x]


def main(ids):
    from . import check, folk, lied, pieces, school, world

    ALL = pieces.ALL + folk.pieces() + world.pieces() + school.pieces() + lied.pieces(ids)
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
