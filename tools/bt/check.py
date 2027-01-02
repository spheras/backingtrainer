"""Reviews finished pieces as a music teacher and an engraver would, from the files that the app opens (not from the recipe: whatever made them, the rules are the same).
python -m bt.check [id ...] [--quick] [--all]     --quick: without opening the audio; --all: also the remarks
ERROR: it is wrong and must not be published. WARNING: look at it, and correct it or be able to say why not. Remark: worth knowing.
A rule that a piece breaks on purpose goes in EXCUSED, with the reason."""

import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as F
from pathlib import Path

from . import adapted, library, orchestra

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(
    os.environ.get("BT_CONTENT", ROOT.parent / "app/public/content")
)  # another folder, for the pieces that go to another library
TYPE = {
    "breve": 8,
    "whole": 4,
    "half": 2,
    "quarter": 1,
    "eighth": F(1, 2),
    "16th": F(1, 4),
    "32nd": F(1, 8),
    "64th": F(1, 16),
    "128th": F(1, 32),
}
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
SHARP, FLAT = "FCGDAEB", "BEADGCF"
ACC = {"sharp": 1, "flat": -1, "natural": 0, "double-sharp": 2, "sharp-sharp": 2, "flat-flat": -2}
LOW, HIGH = 59, 98  # B3 (with the B foot) and D7
REACH = {"With the teacher": (53, 84)}  # those of the melodica: F3 and C6
LONG_SLUR = 6  # bars
EXCUSED = {  # (id, rule): why
    ("rey-montana", "pulse"): "it goes faster and faster until the end: that is the piece",
    ("telemann-fantasia-4-1", "beat"): "slow, with demisemiquavers: quavers are counted",
    ("telemann-fantasia-7-1", "beat"): "slow and solemn: quavers are counted, and they fit its 3/8 as well",
    ("telemann-fantasia-9-3", "beat"): "after four bars in 3/2 it is all in 2/4",
    ("telemann-fantasia-11-3", "beat"): "a gigue in 6/4: two dotted minims in a bar",
    ("telemann-fantasia-12-1", "beat"): "3/2, 3/4 and 4/4 take turns: the crotchet is what they share",
    ("kohler-33-1-13", "beat"): "6/8 and then 2/4: the quaver is what they share",
    ("kohler-33-3-7", "beat"): "4/4 and then 3/8: the quaver is what they share",
    ("kohler-33-3-7", "slur-open"): "one slur over eight bars, as printed",
    ("kohler-33-3-8", "beat"): "an adagio with demisemiquavers and trills: quavers are counted",
    ("kohler-33-1-13", "slur-open"): "one slur over eight bars, as printed",
    ("kohler-33-2-5", "beat"): "4/4 and then 3/8: the quaver is what they share",
    ("kohler-33-2-10", "beat"): "an adagio with demisemiquavers and turns: quavers are counted",
    ("kohler-33-2-12", "beat"): "2/2 in triplets and then 2/4: the crotchet is what they share",
    ("philidor-re-5", "beat"): "a lively 4/8: two crotchets in a bar",
    (
        "flauta-para-hugo",
        "slur-open",
    ): "two slurs of its old file lack their end: they are not drawn, and nothing hangs",
    ("telemann-canon-3-2", "key"): "A major with two sharps in the key signature, as in the edition of 1738",
    ("gervaise-bransle-champagne", "key"): "G with one flat in the key signature, as in the print of 1555",
    (
        "so-treiben-wir-den-winter-aus",
        "key",
    ): "D without a flat in the key signature, as the old songs are written",
    ("susato-danserye-1", "key"): "G with one flat in the key signature, as in the print",
    ("susato-danserye-2", "key"): "D without flats in the key signature, as in the print",
    ("susato-danserye-3", "key"): "G with one flat in the key signature: the old Dorian mode",
    ("van-eyck-daphne-1", "key"): "Dorian on D, without a flat in the signature, as in the print of 1649",
    ("van-eyck-daphne-2", "key"): "Dorian on D, without a flat in the signature, as in the print of 1649",
    ("van-eyck-daphne-3", "key"): "Dorian on D, without a flat in the signature, as in the print of 1649",
    ("van-eyck-daphne-4", "key"): "Dorian on D, without a flat in the signature, as in the print of 1649",
}


class Note:
    """One written note or rest: bar (its number as printed), t: quarters from the start of the bar, d: how long"""

    __slots__ = "bar t d midi name type dots tup num show rest acc tie beams grace voice chord size meter whole el measure".split()


def read(path):
    return load(path)[1:]


def load(path):
    """-> the file, [Note], [bar: number, length written, length it should have, meter]"""
    root = ET.parse(path).getroot()
    part = root.find("part")
    div, meter, sharps, notes, bars = 1, (4, 4), 0, [], []
    keys = []
    for m in part.findall("measure"):
        pos = top = F(0)
        last = F(0)
        mine = []
        open_ = {}
        for e in m:
            if e.tag == "attributes":
                div = int(e.findtext("divisions") or div)
                x = e.find("time")
                meter = (int(x.findtext("beats")), int(x.findtext("beat-type"))) if x is not None else meter
                k = e.find("key")
                sharps = int(k.findtext("fifths")) if k is not None else sharps
            elif e.tag == "backup":
                pos -= F(int(e.findtext("duration")), div)
            elif e.tag == "forward":
                pos += F(int(e.findtext("duration")), div)
            elif e.tag == "note":
                n = Note()
                n.el = e
                n.measure = m
                n.bar = m.get("number")
                n.grace = e.find("grace") is not None
                n.chord = e.find("chord") is not None
                n.d = F(0) if n.grace else F(int(e.findtext("duration") or 0), div)
                n.t = last if n.chord else pos
                n.voice = (e.findtext("staff") or "1") + "/" + (e.findtext("voice") or "1")
                n.type = e.findtext("type")
                n.dots = len(e.findall("dot"))
                n.rest = e.find("rest") is not None
                p = e.find("pitch")
                n.name = (
                    p is not None
                    and (p.findtext("step"), int(float(p.findtext("alter") or 0)), int(p.findtext("octave")))
                    or None
                )
                n.midi = PC[n.name[0]] + n.name[1] + 12 * (n.name[2] + 1) if n.name else None
                n.whole = n.rest and (e.find("rest").get("measure") == "yes" or n.type is None)
                a = e.findtext("accidental")
                n.acc = ACC.get(a, a) if a else None
                n.tie = {x.get("type") for x in e.findall("tie")}
                n.beams = {x.get("number"): x.text for x in e.findall("beam")}
                tm = e.find("time-modification")
                n.num = (
                    (int(tm.findtext("actual-notes")), int(tm.findtext("normal-notes")))
                    if tm is not None
                    else None
                )
                marks = e.findall(".//tuplet")
                for x in marks:
                    if x.get("type") == "start":
                        open_[n.voice] = x.get("show-number") != "none"
                n.tup = n.voice in open_
                n.show = open_.get(n.voice)
                n.meter = meter
                for x in marks:
                    if x.get("type") == "stop":
                        open_.pop(n.voice, None)
                if not n.grace and not n.chord:
                    last = pos
                    pos += n.d
                    top = max(top, pos)
                if e.get("print-object") != "no":
                    mine.append(n)
        size = F(meter[0] * 4, meter[1])
        bars.append([m.get("number"), top, size, meter, sharps])
        notes += mine
        keys.append(sharps)
    # An upbeat, and a bar that a repeat cuts in two, are counted from where they really start
    off = {}
    for i, (no, top, size, *_) in enumerate(bars):
        if top < size:
            off[no] = (
                size - top
                if i == 0
                or bars[i - 1][1] == size - top
                and i - 1 not in [j for j, b in enumerate(bars) if b[0] in off and off[b[0]]]
                else F(0)
            )
    for n in notes:
        n.t += off.get(n.bar, 0)
        n.size = F(n.meter[0] * 4, n.meter[1])
    return root, notes, bars


def groups(notes):
    """The brackets of the triplets and their like: [[note, ...], ...]"""
    out, g = [], None
    for n in notes:
        if n.grace:
            continue
        if n.num is None:
            g = None
            continue
        kinds = {x.get("type") for x in n.el.findall(".//tuplet")}
        if "start" in kinds:
            g = []
        if g is not None:
            g.append(n)
        if "stop" in kinds and g:
            out.append(g)
            g = None
    return out


def cuts(g):
    """Where a bracket ought to be two: the notes on a pulse in the middle of it"""
    return [n for n in g[1:] if n.t % pulse(n.meter) == 0]


def pulse(meter):
    """How long each pulse is, in quarters: three quavers in 6/8, 9/8 and 12/8"""
    return (
        F(3, 2)
        if meter[1] == 8 and meter[0] % 3 == 0
        else F(6, 8)
        if meter[1] == 16 and meter[0] % 3 == 0
        else F(4, meter[1])
    )


def hides(n):
    """Whether a rest or a note covers the beginning of a pulse that the reader needs to see"""
    p = pulse(n.meter) if n.meter[1] != 2 else F(1)
    a, b = n.t, n.t + n.d
    first = (a // p + 1) * p
    if n.whole or n.d >= n.size or b <= first:
        return p == F(3, 2) and n.rest and n.d == 1 and a % p == F(1, 2)
    if a % p == 0:
        whole = n.d % p == 0
        if p == F(3, 2):
            return not whole
        half = n.meter in ((4, 4), (2, 2), (12, 8)) and a < 2 < b and a % 2 != 0
        return n.rest and (not whole or half) or not n.rest and half and n.d not in (2, 3)
    if n.rest or p == F(3, 2):
        return True
    return (
        a % p != F(1, 2) * p or b - first > first - a or n.meter in ((4, 4), (2, 2)) and first == 2
    )  # a short syncopation is the only thing that may cross


def ours(m):
    """Whether we wrote the score. The one of an edition keeps its long notes and its beams as they were"""
    return not (
        m.get("duo")
        or m["recipe"].startswith("legacy")
        or m["recipe"].endswith("r")  # recital.py: copied note by note from an old edition
        or m["collection"] in ("Sonatas", "Studies", "Solo flute", "Flute duets")
    )


def notation(path, say, mine=True, reach=(LOW, HIGH)):
    notes, bars = read(path)
    by = defaultdict(list)
    for n in notes:
        by[n.bar, n.voice].append(n)
    for bar, _ in by:
        if len({x.voice for x in notes if x.bar == bar}) == 1:
            want = next(b for b in bars if b[0] == bar)
            i = bars.index(want)
            short = want[1] != want[2]
            pair = short and (
                i
                and bars[i - 1][1] + want[1] == want[2]
                or i + 1 < len(bars)
                and bars[i + 1][1] + want[1] == want[2]
            )
            edge = i in (0, len(bars) - 1) and want[1] < want[2]
            if short and not pair and not edge and abs(want[1] - want[2]) > F(1, 32):
                say(
                    "ERROR",
                    "bar-length",
                    bar,
                    f"{float(want[1]):g} quarters in a bar of {want[3][0]}/{want[3][1]}",
                )
    for n in notes:
        if n.grace:
            continue
        if n.type and not n.whole:
            k = TYPE[n.type] * (2 - F(1, 2**n.dots))
            k = k * n.num[1] / n.num[0] if n.num else k
            if abs(k - n.d) > F(1, 40):
                say("ERROR", "length", n.bar, f"drawn as {float(k):g}, lasts {float(n.d):g}")
        if n.num and not n.tup:
            say("ERROR", "tuplet", n.bar, "a note of a tuplet outside its group")
        elif n.num and not n.show:
            say(
                "REMARK",
                "tuplet-hidden",
                n.bar,
                "the number of the tuplet is hidden in the file (the app shows it)",
            )
        if n.num is None and hides(n):
            say(
                "WARNING" if mine or n.rest else "REMARK",
                "rest-hides-beat" if n.rest else "note-hides-beat",
                n.bar,
                f"{'rest' if n.rest else 'note'} of {float(n.d):g} at {float(n.t):g} in {n.meter[0]}/{n.meter[1]}",
            )
    for g in groups(notes):
        if mine and cuts(g):
            say("WARNING", "tuplet-wide", g[0].bar, "a single bracket over several beats")
    # What the reader would play, from the key and the accidentals of the bar, against what the note is
    key = {b[0]: b[4] for b in bars}
    state, bar = {}, None
    for n in notes:
        if n.name is None:
            continue
        if n.bar != bar:
            bar = n.bar
            s = key[bar]
            sig = dict.fromkeys(SHARP[: max(0, s)], 1) | dict.fromkeys(FLAT[: max(0, -s)], -1)
            state = {}
        l, alt, o = n.name
        if mine and n.acc is not None and state.get((l, o)) == n.acc and not n.el.find("accidental").attrib:
            say("WARNING", "said-twice", bar, f"{l}{o}: the accidental was already in this bar")
        if n.acc is not None:
            state[l, o] = n.acc
        shown = state.get((l, o), sig.get(l, 0))
        if shown != alt and "stop" not in n.tie:
            say("ERROR", "accidental", bar, f"{l}{o} reads as {shown:+d} and is {alt:+d}")
        elif n.acc is not None and shown != alt:
            say("ERROR", "accidental", bar, f"{l}{o}: the written accidental is not that of the note")
        if abs(alt) > 1:
            say("REMARK", "double", bar, f"{l}{alt:+d}")
    # Ties go to the same note, just after
    line = [n for n in notes if not n.grace and not n.chord and n.voice == notes[0].voice]
    for a, b in zip(line, line[1:]):
        if (
            "start" in a.tie
            and (b.midi != a.midi or "stop" not in b.tie)
            and not any(x.bar == b.bar and x.midi == a.midi and "stop" in x.tie for x in notes)
        ):
            say("ERROR", "tie", a.bar, "a tie does not reach the same note")
    # A slur that nobody closed hangs over everything that follows
    open_, places = {}, list(dict.fromkeys(n.measure for n in notes))
    for n in notes:
        for x in sorted(n.el.findall(".//slur"), key=lambda x: x.get("type") == "start"):
            if x.get("type") == "start":
                if a := open_.get((n.voice, x.get("number"))):  # its number is taken again before it ends
                    say("ERROR", "slur-open", a.bar, "a slur that never ends")
                open_[n.voice, x.get("number")] = n
            elif x.get("type") == "stop" and (a := open_.pop((n.voice, x.get("number")), None)):
                bars_ = places.index(n.measure) - places.index(a.measure)
                if bars_ > LONG_SLUR:
                    say("WARNING", "slur-open", a.bar, f"a slur over {bars_} bars: was it left open?")
    for a in open_.values():
        say("ERROR", "slur-open", a.bar, "a slur that never ends")
    # Beams open and close, and do not run over the middle of the bar
    for (bar, _), L in by.items():
        L = [n for n in L if not n.grace and not n.chord]
        on = None
        for n in L:
            k = n.beams.get("1")
            if k == "begin":
                on = n
            elif k in ("continue", "end") and on is None:
                say("ERROR", "beam", bar, "a beam that never begins")
            if k and on is not None:
                p = pulse(n.meter)
                mid = p == F(3, 2) and on.t // p != n.t // p or n.meter == (4, 4) and on.t < 2 <= n.t
                if mid and k == "end":
                    say(
                        "WARNING" if mine else "REMARK",
                        "beam-hides-beat",
                        bar,
                        "the beam runs over a beat",
                    )
            if k == "end":
                on = None
        if on is not None:
            say("ERROR", "beam", bar, "a beam that never ends")
        flags = [n for n in L if n.midi and n.type in ("eighth", "16th", "32nd")]
        p = pulse(bars[0][3])
        for a, b in zip(L, L[1:]):
            if (
                a in flags
                and b in flags
                and not a.beams
                and not b.beams
                and a.t % p == 0
                and b.t // p == a.t // p
                and b.d <= F(1, 2)
            ):
                say("WARNING", "unbeamed", bar, "loose quavers that read better beamed")
                break
    ms = [n.midi for n in notes if n.midi]
    lo, hi = min(ms), max(ms)
    if lo < reach[0] or hi > reach[1]:
        say("ERROR", "range", "", f"beyond the instrument: from {lo} to {hi}")
    elif lo < 60 or hi > 96:
        say("REMARK", "range", "", f"at the edge of the flute: from {lo} to {hi}")
    return notes, bars


def on_time(seen, notes):
    """Verovio cannot take small notes from the bar before: when they open a bar, they fall on the beat and the note after them comes that much later. Here it is put back in its place"""
    want = {(round(n[0], 2), n[2]) for n in notes}
    small = {round(q, 2) for q, d, _ in seen if d < 0.1}
    out = []
    for q, d, p in seen:
        if (round(q, 2), p) not in want:
            q = next(
                (
                    q - k * 0.0586
                    for k in range(1, 5)
                    if round(q - k * 0.0586, 2) in small and (round(q - k * 0.0586, 2), p) in want
                ),
                q,
            )
        out.append([q, d, p])
    return out


def app_reads(path, m, k, say):
    """What the app will draw, against what will sound"""
    import verovio

    from . import score

    seen, end, bars = score.verify(path)
    solo = [n[:3] for n in (m["second"] if k else m["solo"])]
    want = {(round(q, 2), p) for q, _, p in solo}
    seen = on_time(seen, solo)
    got = {(round(q, 2), p) for q, _, p in seen}
    if want - got:
        say("ERROR", "sound", "", f"notes that sound and are not written: {sorted(want - got)[:4]}")
    more = [
        x
        for x in seen
        if x[1] > 0.1
        and (round(x[0], 2), x[2]) not in want
        and not any(q - 0.01 < x[0] < q + d + 0.01 and p == x[2] for q, d, p in solo)
    ]
    if more:
        say("ERROR", "sound", "", f"written notes that do not sound: {more[:4]}")
    if abs(end - m["end"]) > 0.01 or len(bars) != m["bars"]:
        say(
            "ERROR",
            "size",
            "",
            f"the score lasts {end} quarters in {len(bars)} bars; the card says {m['end']} in {m['bars']}",
        )
    v = verovio.toolkit()
    v.setOptions(
        {
            "breaks": "auto",
            "pageWidth": 2500,
            "pageHeight": 100,
            "adjustPageHeight": True,
            "header": "none",
            "footer": "none",
        }
    )
    v.loadFile(str(path))
    junk = re.compile(r">[^<]*(dynamics|undefined|NaN)[^<]*<")
    for i in range(v.getPageCount()):
        if junk.search(re.sub(r"<desc>.*?</desc>", "", v.renderToSVG(i + 1), flags=re.S)):
            say("ERROR", "junk", "", "there is junk text in the score")
            break


# A slow 3/8 may be counted in quavers
def struck(solo, notes, bars):
    """Which notes of `solo` are only the end of a tie: {its place: that of the note it goes on from}"""
    ends = defaultdict(list)
    at, k, measure = F(0), 0, notes[0].measure
    for n in notes:
        if n.measure is not measure:
            at, k, measure = at + bars[k][1], k + 1, n.measure
        if "stop" in n.tie and not n.grace:
            ends[n.midi].append(float(at + n.t))
    out, last = {}, {}
    for i, (q, d, n, *_) in enumerate(solo):
        if n in last and abs(last[n][1] - q) < 0.03 and any(abs(x - q) < 0.03 for x in ends[n]):
            out[i] = last[n][0]
        last[n] = (out.get(i, i), q + d)
    return out


def joined(solo, notes, bars):
    """What is tied sounds once"""
    ends = struck(solo, notes, bars)
    out = [list(x) for x in solo]
    for i, k in ends.items():
        out[k][1] = round(solo[i][0] + solo[i][1] - solo[k][0], 4)
    return [x for i, x in enumerate(out) if i not in ends]


def airs(notes, bars):
    """Where a comma tells to breathe: the end of each note that has one"""
    at, k, measure, out = F(0), 0, notes[0].measure, []
    for n in notes:
        if n.measure is not measure:
            at, k, measure = at + bars[k][1], k + 1, n.measure
        if n.el.find(".//breath-mark") is not None:
            out.append(float(at + n.t + n.d))
    return out


def airless(solo, commas, sec):
    """-> the longest stretch without air, in seconds, and where it begins. One breathes in a rest, in a long note, and where a comma says so"""
    since, worst, where = solo[0][0], 0, 0
    for a, b in zip(solo, solo[1:]):
        gap = sec(b[0]) - sec(a[0] + a[1])
        if (
            gap > 0.12
            or sec(a[0] + a[1]) - sec(a[0]) > 0.9
            or any(a[0] + 0.03 < q < b[0] + 0.03 for q in commas)
        ):
            since = b[0]
        s = sec(b[0]) - sec(since)
        if s > worst:
            worst, where = s, since
    return worst, where


def music(m, notes, bars, xml, say):
    from music21 import key as mkey

    k = mkey.Key(m["key"])
    solo = m["solo"]
    t = m["map"]
    twice = struck(solo, notes, bars)
    if twice:
        say(
            "ERROR",
            "struck",
            "",
            f"{len(twice)} tied notes are played again, the first at quarter {solo[min(twice)][0]:g}",
        )

    def sec(q):
        return next(
            (
                a + (b - a) * (q - x) / (y - x)
                for x, y, a, b in zip(t["q"], t["q"][1:], t["t"], t["t"][1:])
                if x <= q <= y
            ),
            t["t"][-1],
        )

    if bars[0][4] != k.sharps:
        say("WARNING", "key", "", f"the key signature has {bars[0][4]:+d}; the card says {m['keyName']}")
    scale = {p.pitchClass for p in k.pitches} | (
        {(k.tonic.pitchClass + 11) % 12, (k.tonic.pitchClass + 9) % 12} if k.mode == "minor" else set()
    )
    out = sum(n[2] % 12 not in scale for n in solo) / len(solo)
    if out > 0.25:
        say("WARNING", "key", "", f"{out:.0%} of the notes do not belong to {m['keyName']}")
    if (solo[-1][2] - k.tonic.pitchClass) % 12 not in (0, 3, 4, 7):
        say("REMARK", "ending", "", "does not end on a note of the tonic chord")
    if [bars[0][3][0], bars[0][3][1]] != m["meter"]:
        say("WARNING", "meter", "", f"{bars[0][3]}; the card says {m['meter']}")
    if (
        float(pulse(bars[0][3])) != m["beat"]
        and not (bars[0][3][1] == 4 and m["beat"] == 2)
        and not (bars[0][3] == (3, 8) and m["beat"] == 0.5)
    ):
        say(
            "WARNING",
            "beat",
            "",
            f"the metronome ticks every {m['beat']:g} quarters in {bars[0][3][0]}/{bars[0][3][1]}",
        )
    # Somebody has to breathe: how long the flute goes on without a rest or a moment to steal
    worst, where = airless(solo, airs(notes, bars), sec)
    if worst > 14:
        say(
            "REMARK",
            "breath",
            next((b[0] for b, q in zip(bars, spots(bars)) if q + float(b[1]) > where), ""),
            f"{worst:.0f} seconds with nowhere to breathe",
        )
    short = min((sec(q + d) - sec(q) for q, d, *_ in solo), default=1)
    if short < 0.055:
        say(
            "WARNING" if ours(m) else "REMARK",
            "too-fast",
            "",
            f"the shortest note lasts {short * 1000:.0f} ms: nobody can play it",
        )
    if m["duration"] < 45:
        say("REMARK", "short", "", f"lasts {m['duration']:.0f} seconds: is it complete?")
    if not re.search(r"<(slur|dynamics|staccato|tenuto|accent|wedge|breath-mark|fermata)\b", xml):
        say("REMARK", "bare", "", "no slurs, dynamics or articulation")
    if not 1 <= m["level"] <= 5:
        say("ERROR", "level", "", str(m["level"]))


def spots(bars):
    q = 0.0
    out = []
    for b in bars:
        out.append(q)
        q += float(b[1])
    return out


def card(m, d, texts, say):
    for k in ("title", "composer", "collection", "about", "rights"):
        if not str(m.get(k, "")).strip():
            say("ERROR", "card", "", f"“{k}” is missing")
    if m["id"] not in texts:
        say("ERROR", "spanish", "", "no texts in Spanish (tools/texts/es.txt)")
    if len(set(m["palette"])) < 3:
        say("WARNING", "palette", "", "colours are missing")
    if m.get("ambience", "none") not in library.MOODS:
        say("ERROR", "card", "", f"“{m['ambience']}” is not an ambience of the app")
    if m.get("alone") or m.get("duo"):
        if not (d / "sample.mp3").exists():
            say("ERROR", "audio", "", "no sample")
    for f in (
        ([] if m.get("alone") or m.get("duo") else ["backing.mp3"])
        + ["sample.mp3", "score.musicxml"]
        + (["score2.musicxml"] if m.get("duo") else [])
    ):
        if not (d / f).exists():
            say("ERROR", "files", "", f"{f} is missing")


def keyboard(m, say):
    """The chords that the hand plays in a sonata are those of its .chords file: a hand that finds no room must not play another one"""
    from . import continuo, copied, sonatas

    o = next((o for o in sonatas.LIST if o["id"] == m["id"]), None)
    if not o:
        return
    _, raw = copied.read(continuo.HERE / f"{o['abc']}.abc")
    rows, step = continuo.read(continuo.HERE / f"{o['abc']}.chords")
    rows = [rows[i] for i in copied.unfold(raw[0])]
    flute, bass = map(continuo.laid, raw)
    piano = [n[1:] for n in m["band"] if n[0] == "piano"]
    up = sum(n.d for n in flute[0].notes) < flute[0].size
    for q, c, v in continuo.astray(piano, rows, step, flute, bass, F(m["beat"]).limit_denominator(4)):
        k = sum(b.q <= q + 0.01 for b in flute) - up
        what = " ".join(copied.names(x) for x in v) or "nothing"
        say("ERROR", "chord", str(k), f"{what} sounds where the chord is {c}")


CLOSE = 4  # bars at the end of a piece where it may slow down


def steady(m, say):
    """The pulse of what we arrange does not move until the piece closes: it is studied with a metronome and played with in games of rhythm, and what is recorded
    cannot be taken away. (The pieces with the time of their composer, or of an edition, do not come from here: what changes in them is in the score.)"""
    if not str(m.get("recipe", "")).endswith("v"):
        return
    bar = m["meter"][0] * 4 / m["meter"][1]
    q, t = m["map"]["q"], m["map"]["t"]
    lasts, i, was = [], 0, t[0]
    for b in range(1, round(q[-1] / bar) - CLOSE + 1):
        while q[i + 1] < b * bar - 1e-6:
            i += 1
        now = t[i] + (t[i + 1] - t[i]) * (b * bar - q[i]) / (q[i + 1] - q[i])
        lasts.append(now - was)
        was = now
    if not lasts:
        return
    usual = sorted(lasts)[len(lasts) // 2]
    odd = [str(b + 1) for b, x in enumerate(lasts) if abs(x / usual - 1) > 0.01]
    for b in odd:
        say("ERROR", "pulse", b, "the pulse moves before the end of the piece")


def audio(m, d, say):
    import numpy as np
    import soundfile as sf

    f = d / "backing.mp3"
    if not f.exists():
        return
    x, sr = sf.read(f, always_2d=True, dtype="float32")
    n = len(x) / sr
    peak = float(np.abs(x).max())
    if "round" in m:  # after the piece comes the link between two rounds
        r = m["round"]
        if orchestra.rounds(m | {"round": None})[0] == "no":
            say(
                "ERROR",
                "round",
                "",
                "it can be played round and round, and texts/no-rounds.txt says that it must not",
            )
        if r.get("coda") not in ("ours", "work"):
            say("ERROR", "round", "", "it does not say whose is the ending that comes after the last round")
        starts = spots(
            read(d / "score.musicxml")[1]
        )  # as they are written: there are tunes with a bar that is longer
        if any(min(abs(q - float(x)) for x in starts) > 1e-3 for q in (r["to"], r["until"])):
            say("ERROR", "round", "", "it goes round in the middle of a bar")
        ends = r["at"] + float(np.interp(r["until"], m["map"]["q"], m["map"]["t"]))
        if not 0 < r["until"] < r["to"] < m["end"] or ends > n or r["at"] < m["duration"] - 5:
            say("ERROR", "audio", "", f"the link between two rounds is not where the card says: {r}")
    elif abs(n - m["duration"]) > 0.3:
        say("ERROR", "audio", "", f"the backing lasts {n:.1f} s; the card says {m['duration']}")
    if m["map"]["t"][-1] > n + 0.05:
        say("ERROR", "audio", "", "the backing ends before the score")
    if peak > 1.02:
        say("WARNING", "audio", "", f"it clips ({peak:.2f})")
    tail = float(np.sqrt((x[-int(0.08 * sr) :] ** 2).mean()))
    loud = float(np.sqrt((x**2).mean()))
    if tail > 0.05 * loud + 1e-4:
        say("WARNING", "ending-cut", "", "the ending does not reach silence")
    if not 0.02 < loud < 0.3:
        say("WARNING", "audio", "", f"odd volume ({loud:.3f})")


def one(job):
    id, quick, texts = job
    excused = adapted.excused()
    d = OUT / id
    out = []
    m = json.loads((d / "piece.json").read_text(encoding="utf-8"))

    def say(kind, rule, bar, what):
        if (id, rule) not in EXCUSED and (id, rule) not in excused:
            out.append((kind, rule, bar, what))

    try:
        card(m, d, texts, say)
        for k, f in enumerate(("score.musicxml", "score2.musicxml")):
            if not (d / f).exists():
                continue
            notes, bars = notation(d / f, say, ours(m), REACH.get(m["collection"], (LOW, HIGH)))
            if not k:
                music(m, notes, bars, (d / f).read_text(encoding="utf-8"), say)
            app_reads(d / f, m, k, say)
        if m["collection"] == "Sonatas":
            keyboard(m, say)
        steady(m, say)
        if not quick:
            audio(m, d, say)
    except Exception as e:
        out.append(("ERROR", "crash", "", f"{type(e).__name__}: {e}"))
    return id, m["title"], out


def main(args):
    quick, every = "--quick" in args, "--all" in args
    ids = [a for a in args if a[:2] != "--"] or sorted(p.parent.name for p in OUT.glob("*/piece.json"))
    texts = {x.split("|")[0] for x in (ROOT / "texts/es.txt").read_text(encoding="utf-8").splitlines()}
    texts |= {x[0] for x in adapted.texts()}
    total = Counter()
    pieces = defaultdict(set)
    bad = 0
    with ProcessPoolExecutor(4) as ex:
        for id, title, out in ex.map(
            one, [(i, quick, texts) for i in ids], chunksize=4 if len(ids) > 20 else 1
        ):
            groups = defaultdict(list)
            for kind, rule, bar, what in out:
                groups[kind, rule].append((bar, what))
                total[kind, rule] += 1
                pieces[kind, rule].add(id)
            show = {k: v for k, v in groups.items() if every or k[0] != "REMARK"}
            bad += any(k[0] == "ERROR" for k in groups)
            if show:
                print(f"\n{id} · {title}")
            for (kind, rule), L in sorted(show.items()):
                b = list(dict.fromkeys(x for x, _ in L if x))
                print(
                    f"   {kind:8} {rule}: {L[0][1]}{f'   [{len(L)}] bars ' + ', '.join(b[:14]) + (' …' if len(b) > 14 else '') if b else ''}"
                )
    print(f"\n{len(ids)} pieces, {bad} with errors")
    for (kind, rule), n in sorted(total.items(), key=lambda x: (x[0][0], -x[1])):
        print(f"   {kind:8} {rule:18} {n:5} in {len(pieces[kind, rule])} pieces")
    return bad


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(1 if main(sys.argv[1:]) else 0)
