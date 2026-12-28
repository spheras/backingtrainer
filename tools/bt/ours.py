"""Pieces for flute alone written by friends of this app, copied from their own sheets as duos.py does with the old editions, with the signs that no old edition has asked for.
python -m bt.ours [id ...]"""

import re
import sys

from . import build, check, duos, score

LIST = [
    dict(
        id="dos-voces-enamoradas",
        abc="dos-voces-enamoradas",
        title="Two Voices in Love",
        subtitle="In the murmur of the night",
        composer="José Amuedo",
        collection="Repertoire",
        key="a",
        bpm=80,
        tempo={17: 120, (21, 2): 80},
        brief=[16],
        palette=("#1b1f4a", "#8a5fa8", "#ffd9c4"),
        ambience="fireflies",
        rights="Work by José Amuedo, under the CC BY-SA licence.",
        about="A flute alone that plays two people: one speaks down low, the other answers an octave higher, and at the end they say it together. Give each a colour of its own. After the long note it grows restless, with short notes that climb a step each time; then everything stops, and the tune comes back very softly. Leave a real silence before the last two notes.",
    ),
]


def mark(bpm):
    return f'<direction placement="above"><direction-type><metronome><beat-unit>quarter</beat-unit><per-minute>{bpm}</per-minute></metronome></direction-type></direction>'


def signs(file, o):
    """What copied.py does not write: two strokes instead of a comma, the speeds, and a bar that is short without saying it"""
    s = file.read_text(encoding="utf-8")
    s = re.sub(r"<breath-mark[^>]*?(/>|>[^<]*</breath-mark>)", "<caesura/>", s)
    bars = re.split(r"(?=<measure )", s)
    for at, bpm in {1: o["bpm"], **o["tempo"]}.items():
        n, into = at if isinstance(at, tuple) else (at, 0)
        notes = [m.start() for m in re.finditer(r"<(?:direction|note)\b", bars[n])]
        if into:  # before the last note of the bar and what is said of it
            last = bars[n].rindex("<note")
            before = [m.start() for m in re.finditer(r"<direction\b", bars[n][:last])]
            notes = [before[-1] if before and "<note" not in bars[n][before[-1] : last] else last]
        bars[n] = bars[n][: notes[0]] + mark(bpm) + bars[n][notes[0] :]
    for n in o.get("brief", ()):  # a pointed fermata: a short stop
        bars[n] = re.sub(
            r"<fermata[^>]*?(/>|>[^<]*</fermata>)", '<fermata type="upright">angled</fermata>', bars[n]
        )
    bars[2:] = [re.sub(r"<time(?: [^>]*)?>", '<time print-object="no">', b) for b in bars[2:]]
    file.write_text("".join(bars), encoding="utf-8")


def one(o):
    said = duos.one(o)
    f = build.OUT / o["id"] / "score.musicxml"
    was = score.verify(f)
    signs(f, o)
    assert score.verify(f) == was, f"{o['id']}: the signs have changed the notes"
    return said


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ids = sys.argv[1:] or [o["id"] for o in LIST]
    for o in LIST:
        if o["id"] in ids:
            print(one(o), flush=True)
    build.index()
    sys.exit(check.main(ids))
