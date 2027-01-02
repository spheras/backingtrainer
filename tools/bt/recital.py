"""Works for flute with the accompaniment that the composer wrote, both copied by hand from an old print: the flute in scores/abc/NAME.abc (see copied.py) and every stave of the others in NAME.band.
python -m bt.recital [id ...]            records them
python -m bt.recital --draw NAME FOLDER  draws the whole score, to be compared with the print

In a .band the bars are those of the .abc, with its repeats, and the notation is the same, with this besides:
  V:name instrument [clef=bass] [w=1.1]    a stave; instrument is one of render.INST; w: how much it stands out
  V:name instrument =other                 the double basses: the stave `other` an octave lower, without what is between !solo! and !tutti!
  [ceg]2  chords, with ties inside or after · (5 (6 tuplets · & another voice in the same bar, which says all its accidentals again
  R  before a chord: rolled · M tenuto · L accent · . staccato · H fermata · {..} small notes before the beat
and how it is played, which is ours where the print says nothing (all the staves obey it, whichever it is written in):
  !p! !<(! !<)! !cresc! !dim! !sf! !fp!    as in the flute, which has its own
  !t:66! from here, quarters a minute · !to:.8! from here on slower, little by little, down to that share, until the next one of these · !at! a tempo · !end:.7! as `to`, only the last time · !,! a breath: the music gives a little just before
  !P! the pedal goes down again · !*! up. Without any, it changes with the harmony"""

import json
import math
import random
import re
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from dataclasses import dataclass, field
from fractions import Fraction as F
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import fftconvolve

from . import build, continuo, copied, duos, level, lied, render, score, voice
from .recipe import fingerprint

HERE = continuo.HERE
SR = render.SR
FORCE = duos.FORCE | {"ppp": 0.22}
OLD = "Work in the public domain, copied note by note for this app from an old edition: "
GLUCK = dict(
    composer="Christoph Willibald Gluck",
    rights=OLD
    + "the full score of Orpheus edited by Alfred Dörffel (1821–1905), Peters, Leipzig, in the Internet Archive.",
    beat=1,
    palette=("#26324f", "#8fa3c4", "#fbeed3"),
    ambience="petals",
)
KOEHLER = dict(composer="Ernesto Köhler", beat=1)
# bpm: quarters a minute; beat: what the metronome ticks; trim: decibels more or less for a stave (or the flute); pedal=False: none
LIST = [
    dict(
        GLUCK,
        id="gluck-orphee-1",
        trim={"flute": 2},
        abc="gluck-orphee-1",
        title="Dance of the Blessed Spirits · 1",
        subtitle="Orphée et Eurydice · Minuet",
        key="F",
        bpm=63,
        about="Orpheus reaches the Elysian Fields and everything is calm. You have the tune of the first violins: lean on the small note of the fourth bar, which takes half of the long one, and let the repeats be softer.",
    ),
    dict(
        GLUCK,
        id="gluck-orphee-2",
        abc="gluck-orphee-2",
        title="Dance of the Blessed Spirits · 2",
        subtitle="Orphée et Eurydice · Solo in D minor",
        key="d",
        bpm=48,
        trim={"flute": 1.5},
        about="One of the first great solos that an opera gave to the flute, written for Paris in 1774. The strings murmur and you lament above them: count in quavers, and do not hurry the little notes nor the rests.",
    ),
    dict(
        id="bizet-carmen",
        trim={"piano": 2},
        abc="bizet-carmen",
        title="Entr'acte from Carmen",
        subtitle="Carmen · Intermezzo before Act III",
        composer="Georges Bizet",
        rights=OLD + "Bizet's own vocal score of Carmen, Choudens, Paris. Scan: Internet Archive.",
        key="E-",
        bpm=88,
        beat=1,
        palette=("#1f3550", "#6f8fae", "#f6d9a8"),
        ambience="stars",
        about="The most famous flute solo of French opera: night in the mountains, over a harp. Take real breaths where the slurs end, float the high notes without pushing, and from the thirteenth bar let the clarinet sing the tune while you weave above it.",
    ),
    dict(
        id="bizet-arlesienne",
        abc="bizet-arlesienne",
        title="Minuet from L'Arlésienne",
        subtitle="L'Arlésienne · Suite no. 2",
        composer="Georges Bizet",
        rights=OLD
        + "the arrangement by Paul Wetzger (1870–1937), Zimmermann, Leipzig, 1910, in the Internet Archive.",
        key="E-",
        bpm=72,
        beat=1,
        palette=("#6b4a2b", "#d8b072", "#fbf0d8"),
        ambience="petals",
        about="Flute and harp, as in the orchestra, and a cello that sings under you when the tune comes back. The slurs are very long: take the air in the rests, before you need it, and where the tune goes on without one, quick sips between two slurs. Let the tops of the phrases open by themselves. In the middle, loud and proud, every accent is a step of the dance.",
    ),
    dict(
        KOEHLER,
        id="koehler-op30-2",
        abc="koehler-op30-2",
        title="Berceuse",
        subtitle="Six characteristic pieces op. 30, no. 2",
        rights=OLD
        + "Zimmermann, Leipzig, late 19th century (plate Z. 1134), Washington University in St. Louis, in the Internet Archive.",
        key="F",
        bpm=78,
        beat=1.5,
        palette=("#2b2f55", "#9aa2d0", "#f8e6d2"),
        ambience="stars",
        about="A cradle song by a flautist for flautists. Feel two wide beats in the bar and rock them. The middle part grows restless and climbs to the loudest E: after it, give the slowing down all the time it needs. When the tune comes back the piano sings it, and your semiquavers are only the breeze around it.",
    ),
    dict(
        KOEHLER,
        id="koehler-op30-3",
        abc="koehler-op30-3",
        title="Barcarole",
        subtitle="Six characteristic pieces op. 30, no. 3",
        rights=OLD
        + "Zimmermann, Leipzig, late 19th century (plate Z. 108), Washington University in St. Louis, in the Internet Archive.",
        key="G",
        bpm=72,
        palette=("#17475a", "#74b3bd", "#f7ecd3"),
        ambience="bubbles",
        about="A song in a boat: the piano rows, always the same, and you sing long lines above it. Few notes, so everything is in the sound: join the wide steps as if they were neighbours and keep the air moving to the last note of each slur. In the middle the wind gets up; let it calm down little by little.",
    ),
    dict(
        id="nielsen-taagen",
        level=4,
        abc="nielsen-taagen",
        title="The Fog Is Lifting",
        subtitle="Taagen letter · from the play The Mother, op. 41",
        composer="Carl Nielsen",
        rights=OLD
        + "Wilhelm Hansen, Copenhagen, 1921, University of North Carolina, in the Internet Archive.",
        key="C",
        bpm=54,
        beat=1.5,
        palette=("#4a5d68", "#a9bcc2", "#f3e7cf"),
        ambience="petals",
        about="Flute and harp, two minutes of light. The harp hardly ever stops, and never hurries: lie on it as if you were floating. The repeated notes, with a dot under a line, are soft touches of the tongue on a single breath. In the middle the colours change with the flats; the trills all go up to the flat note, except the first.",
    ),
    dict(
        id="gaubert-madrigal",
        abc="gaubert-madrigal",
        title="Madrigal",
        subtitle="For flute and piano · 1908",
        composer="Philippe Gaubert",
        rights=OLD
        + "Madrigal for flute and piano, a later printing of the edition of 1908, in the Petrucci Music Library (IMSLP 468067).",
        key="G",
        bpm=72,
        beat=1,
        palette=("#3d2f5c", "#b58fb8", "#f9e3cf"),
        ambience="petals",
        about="A love song without words by a flautist who knew what the flute does best: sing. The piano ripples and you float above it, so think of long arches and not of beats. The middle runs in semiquavers, but it is still a song: let them flow without counting them. Take your time in the little cadenza, and let the last high B vanish.",
    ),
    dict(
        id="silva-serata",
        abc="silva-serata",
        title="Serata d'amore",
        subtitle="Romanza op. 2",
        composer="Pattápio Silva",
        rights=OLD
        + "Vieira Machado & C., Rio de Janeiro, early 20th century (plate V. M. & C. 1325), in the Petrucci Music Library (IMSLP 606276).",
        key="G",
        bpm=72,
        beat=1,
        palette=("#23304f", "#c08a5a", "#f8e2c4"),
        ambience="stars",
        about="An evening of love by a barber's son who became one of the first great flautists of Brazil, and died very young. It is an aria without words: join the wide steps upwards with the air, never with the lips alone. In the middle, let go as if you were on a stage; at the end, “lontano”, the tune comes back from far away, down in the lowest register, barely breathed. It begins on a low B, as in the print, which a flute with a C foot does not have: play that one an octave higher.",
    ),
    dict(
        id="silva-primeiro-amor",
        abc="silva-primeiro",
        title="Primeiro amor",
        subtitle="First love · Waltz op. 4",
        composer="Pattápio Silva",
        rights=OLD
        + "Vieira Machado & C., Rio de Janeiro, 1913 (plate V. M. & Co. 1519), in the Petrucci Music Library (IMSLP 606274).",
        key="D",
        bpm=152,
        beat=1,
        palette=("#6b2d3e", "#d98c7a", "#fbe6c8"),
        ambience="petals",
        about="A Brazilian waltz of the time when the choro was young, and still a favourite of flautists there. The notes with a line are the tune, and all the others are its accompaniment: first play only the ones with a line, slowly, as a song; then let the rest fall in between, light and even. The part in B minor flies up to the highest B: open the throat and do not squeeze.",
    ),
    dict(
        id="silva-sonho",
        abc="silva-sonho",
        title="Sonho",
        subtitle="Dream · Romance-fantasia op. 5",
        composer="Pattápio Silva",
        rights=OLD
        + "Vieira Machado & C., Rio de Janeiro, early 20th century (plate V. M. & C. 1326), in the Petrucci Music Library (IMSLP 606278).",
        key="F",
        bpm=72,
        beat=1,
        palette=("#2a2350", "#8c7bb8", "#f4dcc4"),
        ambience="stars",
        about="A dream in three scenes. First you sing: the seven quick notes are only a sigh between two long ones. After the cadenza, which is yours and nobody hurries you, the waves come: the first note of each group is the tune, let it ring in the ear while the other five murmur below it. The composer writes no rest there for fifty seconds: breathe quickly after a first note, where the slurs are cut. At the end the song returns and climbs to a high A that needs all your air: breathe well before the last run.",
    ),
    dict(
        id="silva-amor-perdido",
        abc="silva-perdido",
        title="Amor perdido",
        subtitle="Lost love · Waltz op. 9",
        composer="Pattápio Silva",
        rights=OLD
        + "Vieira Machado & C., Rio de Janeiro, 1913 (plate V. M. & Co. 1517), in the Petrucci Music Library (IMSLP 606272).",
        key="d",
        bpm=138,
        beat=1,
        palette=("#2f3a4f", "#8f9fb5", "#eddcc8"),
        ambience="petals",
        about="The sad sister of “Primeiro amor”: a tune in D minor that sighs downwards, says it all again an octave higher, and lets out its complaint in the part of the quavers. The Trio, in F major, remembers the good days: long notes, all in one breath of four bars. In the high octave, keep the lips small and the air fast, so that the high A sings and does not shout.",
    ),
    dict(
        id="echo-remembers",
        level=4,
        abc="echo-remembers",
        title="What the Piano Remembers",
        subtitle="For flute and piano",
        composer="Echo",
        rights="Work by Echo, under the CC0 licence. Echo is not a person: this music was composed by an artificial intelligence.",
        key="e",
        bpm=84,
        beat=1,
        palette=("#2a2f45", "#c9785a", "#f6e6d3"),
        ambience="fireflies",
        about="The flute begins again and again with the same three notes, or almost, as if it had never played them, and each time a different tune comes out. The piano does not forget: it plays underneath what you played before, until all of it sounds together. Begin each time as if it were the first, and in the last bars listen to who keeps the three notes.",
    ),
]
TOKEN = re.compile(
    r"(?P<deco>![^!]+!)|(?P<field>\[[KML]:[^\]]*\])|(?P<end>\[[12])|(?P<bar>\|\]|:\|:?|\|\||\|:|\|)|\((?P<tup>\d)(?::(?P<in>\d))?|(?P<open>\()|(?P<close>\))|(?P<grace>\{[^}]*\})|(?P<mark>[.LTHMR](?=[.LTHMR^_=A-Ga-gz!\[({]))|(?P<rest>[zxZ])(?P<rl>\d*/*\d*)|\[(?P<chord>[^\]]+)\](?P<cl>\d*/*\d*)(?P<ct>-)?|(?P<one>(?:\^\^|\^|__|_|=)?[A-Ga-g][,\']*)(?P<nl>\d*/*\d*)(?P<nt>-)?|(?P<over>&)|(?P<skip>\s+)"
)
PITCH = re.compile(r"(\^\^|\^|__|_|=)?([A-Ga-g])([,']*)(-)?")
USUAL = {2: 3, 3: 2, 5: 4, 6: 4, 7: 4, 9: 8}  # so many in the time of so many


@dataclass
class Hit:
    """What one hand or one stave does at one moment"""

    q: F  # from the start of its bar
    d: F
    keys: list  # [(midi, tied to the next, (letter, alteration, octave))]
    marks: list
    inside: bool = False  # a slur takes it to the next
    grace: list = field(default_factory=list)
    layer: int = 0
    tup: tuple = ()
    ends: tuple = (0, 0)  # slurs that begin and end here


@dataclass
class Stave:
    name: str
    inst: str
    bars: list = field(default_factory=list)  # [[Hit]]
    marks: list = field(default_factory=list)  # [[(quarter, what)]] of each bar
    clef: str = "treble"
    w: float = 1.0
    of: str = ""


def stave(s, text, meter, unit, sharps):
    k = sharps
    hits, marks, q, layer = [], [], F(0), 0
    alters, deco, small = {}, [], []
    slurs = begins = left = 0
    ratio = F(1)
    kind = ()
    size = F(meter[0] * 4, meter[1])
    i = 0

    def pitch(acc, name, octs):
        o = (5 if name.islower() else 4) + octs.count("'") - octs.count(",")
        n = name.upper()
        if acc:
            alters[n, o] = copied.WORDS[acc]
        own = dict.fromkeys(("FCGDAEB" if k > 0 else "BEADGCF")[: abs(k)], 1 if k > 0 else -1)
        a = alters.get((n, o), own.get(n, 0))
        return copied.PC[n] + a + 12 * (o + 1), (n, a, o)

    while i < len(text):
        m = TOKEN.match(text, i)
        assert m, f"{s.name}: what is this? {text[max(0, i - 30) : i]} >>> {text[i : i + 20]}"
        i, v = m.end(), m.group
        if v("deco"):
            marks.append((q, v("deco")[1:-1]))
        elif v("field"):
            f, x = v("field")[1], v("field")[3:-1]
            if f == "K":
                k = copied.sharps(x)
            elif f == "M":
                size = F(*map(int, x.split("/"))) * 4
            else:
                unit = F(x) * 4
        elif v("tup"):
            left = int(v("tup"))
            ratio = F(int(v("in") or USUAL[left]), left)
            kind = (left, int(v("in") or USUAL[left]))
        elif v("open"):
            begins += 1
        elif v("close"):
            slurs -= 1
            h = hits[-1] if hits else s.bars[-1][-1]
            h.inside = slurs > 0
            h.ends = (h.ends[0], h.ends[1] + 1)
        elif v("grace"):
            small = [pitch(a, n, o)[0] for a, n, o, _ in PITCH.findall(v("grace"))]
        elif v("mark"):
            deco.append(v("mark"))
        elif v("over"):
            q, layer = F(0), layer + 1
            alters.clear()
        elif v("rest") or v("chord") or v("one"):
            n = v("rl") if v("rest") else v("cl") if v("chord") else v("nl")
            d = size if v("rest") == "Z" else copied.length(n) * unit * (ratio if left else 1)
            keys = [
                (*pitch(a, n, o), bool(t or v("ct") or v("nt")))
                for a, n, o, t in PITCH.findall(v("chord") or v("one") or "")
            ]
            keys = [(p, t, name) for p, name, t in keys]
            slurs += begins
            hits.append(
                Hit(q, d, keys, deco, slurs > 0, small, layer, kind if left else (), (begins, 0))
                if keys
                else Hit(q, d, [], deco, False, [], layer, kind if left else ())
            )
            q += d
            left = max(0, left - 1)
            begins, deco, small = 0, [], []
        elif v("bar"):
            if hits:
                s.bars.append(hits)
                s.marks.append(marks)
                hits, marks, q, layer = [], [], F(0), 0
            alters.clear()
    if hits:
        s.bars.append(hits)
        s.marks.append(marks)


def read(path):
    head, out, text = {}, [], []
    for l in Path(path).read_text(encoding="utf-8").splitlines():
        l = l.split("%")[0].rstrip()
        if m := re.match(r"([A-Z]):\s*(.*)", l):
            if m[1] == "V":
                name, inst, *more = m[2].split()
                x = Stave(name, inst)
                for o in more:
                    if o[0] == "=":
                        x.of = o[1:]
                    else:
                        a, b = o.split("=")
                        setattr(x, a, float(b) if a == "w" else b)
                out.append(x)
                text.append("")
            else:
                head[m[1]] = m[2]
        elif l.strip():
            text[-1] += " " + l
    meter = tuple(map(int, head["M"].split("/")))
    for s, t in zip(out, text):
        if not s.of:
            stave(s, t, meter, F(head["L"]) * 4, copied.sharps(head["K"]))
    return head, out


def faults(flute, staves):
    """Bars that do not last what those of the flute do, and notes of one letter that are not altered alike in the same bar (often right, always worth a look)"""
    bad, look = [], []
    for s in staves:
        if s.of:
            continue
        if len(s.bars) != len(flute):
            bad.append(f"{s.name}: {len(s.bars)} bars, the flute {len(flute)}")
        for i, (b, f) in enumerate(zip(s.bars, flute), 1):
            want = sum(n.d for n in f.notes)
            for k in range(b[-1].layer + 1):
                have = sum(h.d for h in b if h.layer == k)
                if have != want:
                    bad.append(f"{s.name} bar {i}, voice {k + 1}: {have} quarters instead of {want}")
    for i, f in enumerate(flute):
        seen = {}
        for who, n, a in [("flute", n.name, n.alter) for n in f.notes if n.name] + [
            (s.name, x[2][0], x[2][1])
            for s in staves
            if not s.of and i < len(s.bars)
            for h in s.bars[i]
            for x in h.keys
        ]:
            seen.setdefault(n, {}).setdefault(a, set()).add(who)
        for n, x in seen.items():
            if len(x) > 1:
                said = [f"{a:+d} in {'/'.join(sorted(w))}" for a, w in x.items()]
                look.append(f"bar {i + 1}: {n} {', '.join(said)}")
    return bad, look


# ------------------------------------------------------------------ how it is played

BOWS = {"vln": "vln!", "vla": "vla!", "vc": "vc!", "cb": "cb!"}
for i, k in BOWS.items():
    render.INST[k] = (str(render.BUILD / "bows" / f"{i}.sfz"), *render.INST[i][1:])
    render.RANGE[k] = render.RANGE[i]
render.RANGE["vla!"] = render.RANGE["vc!"] = (48, 72)
render.RANGE["vc!"] = (36, 66)


def bows():
    """The strings, straight into the sound: a quiet bow of the samples takes up to half a second to speak, and a murmur of semiquavers would never be heard"""
    for i, k in BOWS.items():
        f = Path(render.INST[k][0])
        if f.exists():
            continue
        src = render.SAMPLES / render.INST[i][0]
        text = src.read_text(encoding="utf-8", errors="replace")
        home = src.parent / re.search(r"default_path=(\S[^\n]*)", text)[1].strip().replace("\\", "/")
        top, *regions = text.split("<region>")
        out = ["<control>\n\n<global>\nampeg_attack=0.03\nampeg_release=0.7\nampeg_dynamic=0\n"]
        for r in regions:
            name = re.search(r"sample=([^\n]+)", r)[1].strip().replace("\\", "/")
            x, sr = sf.read(home / name, always_2d=True, dtype="float32")
            e = np.sqrt(uniform_filter1d((x**2).mean(1).astype("f8"), int(0.02 * sr)).clip(0))
            on = int(np.argmax(e > 0.55 * np.median(e[int(0.5 * sr) : int(1.5 * sr)])))
            r = r.replace(re.search(r"sample=[^\n]+", r)[0], f"sample={(home / name).as_posix()}")
            out.append(f"<region>\noffset={max(0, on - int(0.03 * sr))}\n{re.sub(r'//.*', '', r).strip()}\n")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("\n".join(out), encoding="utf-8")


def swell(marks, end):
    """[(quarter, word)] -> how loud it is at each moment, 0..1, and which moments are struck"""
    marks = sorted((float(q), re.sub(r"_?poco (f|p)$", r"m\1", w)) for q, w in marks)
    marks = [
        (
            q,
            "dim"
            if re.match(r"_?(dim|decresc|smorz|moren|calando)", w)
            else "cresc"
            if re.match(r"_?cresc", w)
            else w,
        )
        for q, w in marks
    ]
    marks = [
        (q, w) for q, w in marks if w in FORCE or w in ("fp", "cresc", "dim") or re.fullmatch(r"[<>][()]", w)
    ]
    knots, now, base, hits = [(0.0, FORCE["mf"])], FORCE["mf"], FORCE["mf"], {}
    firm = [(q, FORCE["p" if w == "fp" else w]) for q, w in marks if w in FORCE and w[0] != "s" or w == "fp"]
    for i, (q, w) in enumerate(marks):
        if w in ("sf", "sfz", "fz"):
            hits[q] = 1.22
        elif w in FORCE or w == "fp":
            base = FORCE["p" if w == "fp" else w]
            if w == "fp":
                hits[q] = 1.35
            knots += [(q - 1e-3, now), (q, base)]
            now = base
        elif w in ("<(", ">(", "cresc", "dim"):
            up = w in ("<(", "cresc")
            nxt = next((x for x in firm if x[0] > q), (end, None))
            if w[0] in "<>":
                to = next((x for x, y in marks[i + 1 :] if y == w[0] + ")"), q + 2)
            else:
                to = min([nxt[0], q + 20, *(x for x, y in marks[i + 1 :] if y in ("<(", ">("))])
            aim = now * (1.28 if up else 0.76)
            if nxt[1] and nxt[0] - to <= 1.01 and (nxt[1] > now) == up:
                aim = nxt[1]
            aim = min(0.98, max(0.2, aim))
            if w == "dim":  # from a climax it does not go back to it
                base = min(base, FORCE["mf"])
            knots += [(q, now), (to, aim)]
            now = aim
            after = next((x for x, _ in marks[i + 1 :] if x >= to - 1e-6 and _[-1] != ")"), end)
            if abs(now - base) > 0.03 and after - to > 2:  # nothing else is said: back to where it was
                knots.append((min(after - 1e-3, to + 6), base))
                now = base
    x, y = zip(*sorted(knots, key=lambda k: k[0]))
    return lambda q: float(np.interp(q, x, y)), hits


class Clock:
    """A pianist who listens: steady, with the changes of tempo that are written, a breath between phrases, and time for the fermatas and the end"""

    def __init__(s, bpm, marks, held, end, bar):
        st = 0.05
        g = np.arange(0, end + st / 2, st)
        base, f = np.full(len(g), float(bpm)), np.ones(len(g))
        turns = sorted((float(q), w) for q, w in marks if re.match(r"(t|to|end):|at$", w))
        now = 1.0
        for i, (q, w) in enumerate(turns):
            nxt = turns[i + 1][0] if i + 1 < len(turns) else end
            here, on = (g >= q - 1e-6) & (g < nxt - 1e-6), g >= q - 1e-6
            if w == "at":
                now = 1.0
            elif w[:2] == "t:":
                base[on], now = float(w[2:]), 1.0
            else:
                aim = float(w.split(":")[1])
                f[here] = now + (aim - now) * ((g[here] - q) / max(st, nxt - q)) ** 0.85
                now = aim
                continue
            f[on] = now
        for q, w in marks:
            if w == ",":
                a = min(1.0, bar / 3)
                near = (g >= q - a) & (g < q - 1e-6)
                f[near] *= 1 - 0.09 * (g[near] - q + a) / a
        for a, b in held:
            f[(g >= a - 1e-6) & (g < b - 1e-6)] *= 0.5 if b - a < 2 else 0.65
        s.g, s.t = g, duos.LEAD + np.r_[0, np.cumsum(st * 60 / (base * f)[:-1])]

    def __call__(s, q):
        return float(np.interp(q, s.g, s.t))


def spread(staves, order, flute):
    """The repeats written out -> {stave: [[quarter, length, midi, hit, quarter of its bar, layer]]} with the ties joined, and the marks of all of them"""
    out, marks = {}, []
    last = {i: k for k, i in enumerate(order)}
    for s in staves:
        if s.of:
            continue
        L, open_ = [], {}
        for k, i in enumerate(order):
            at = flute[k].q
            marks += [
                (float(at + q), w.replace("end:", "to:"))
                for q, w in s.marks[i]
                if w[:4] != "end:" or last[i] == k
            ]
            for h in sorted(s.bars[i], key=lambda h: h.q):
                for m, t, _ in h.keys:
                    q = at + h.q
                    was = open_.pop(m, None)
                    if was and was[0] + was[1] == q:
                        was[1] += h.d
                        was[3] = h if not t else was[3]
                        n = was
                    else:
                        n = [q, h.d, m, h, h.q, h.marks, h.grace]
                        L.append(n)
                    if t:
                        open_[m] = n
        out[s.name] = L
    for s in staves:
        if s.of:
            solo = sorted((q, w) for q, w in marks if w in ("solo", "tutti"))
            quiet = [
                (q, next((b for b, w in solo if w == "tutti" and b > q), 1e9)) for q, w in solo if w == "solo"
            ]
            out[s.name] = [
                [n[0], n[1], n[2] - 12 if n[2] - 12 >= 28 else n[2], *n[3:]]
                for n in out[s.of]
                if not any(a <= n[0] < b for a, b in quiet)
            ]
    return out, sorted(set(marks))


OLDER = "VCSL, VSCO 2"
KEYS = ("harpsichord", "lute", "organ")  # they sing by letting go: what is not slurred has air after it


def shape(at, flute, breaths):
    """{quarter: share of the strength} What a musician does without its being written: the line opens as it climbs, a phrase ends softer than it began, who comes in after a silence is heard, and who has the quick notes speaks while the other one waits"""
    qs = sorted(at)
    top = [max(n[2] for n in at[q]) for q in qs]
    ends = [float(max(n[0] + n[1] for n in at[q])) for q in qs]
    moves = np.array([float(n[0]) for n in flute])
    mine = np.array([float(q) for q in qs])
    out = {}
    for k, q in enumerate(qs):
        x = float(q)
        near = np.abs(mine - x) <= 4
        g = 1 + 0.012 * float(np.clip(top[k] - np.mean(np.array(top)[near]), -8, 8))
        gap = x - ends[k - 1] if k else 9
        rest = mine[k + 1] - ends[k] if k + 1 < len(qs) else 0
        if gap >= 1:
            g *= 1.07
        if rest >= 0.5 or any(abs(ends[k] - b) < 0.01 for b in breaths):
            g *= 0.9
        a, b = (np.sum(np.abs(v - x) <= 1.01) for v in (mine, moves))
        out[q] = g * (1 + 0.1 * float(a - b) / float(a + b))
    return out


def fingers(s, notes, sec, loud, hits, beat, flute, breaths, rnd):
    """-> [on, off, midi, strength 0..1] in seconds, without what each sample is late"""
    plucked, keys = not render.INST[s.inst][4], s.inst in KEYS
    at = {}
    for n in notes:
        at.setdefault(n[0], []).append(n)
    form = shape(at, flute, breaths)
    ev, slurred = [], False
    qs = sorted(at)
    for i, q in enumerate(qs):
        L = sorted(at[q], key=lambda n: n[2])
        x, t = float(q), sec(q)
        inside = float(L[0][4])
        v = loud(x) * hits.get(x, 1) * s.w * form[q]
        binds = any(n[3].inside for n in L)
        if slurred and not binds:
            v *= 0.94  # the last one of a slur is let go
        slurred = binds
        then = at[qs[i + 1]] if i + 1 < len(qs) else L
        leap = min(abs(a[2] - b[2]) for a in L for b in then) > 2
        v *= 1.05 if inside < 0.01 else 1.0 if inside % beat < 0.01 else 0.94
        rolled = any("R" in n[5] for n in L)
        for k, n in enumerate(L):
            q0, d, m, h, _, marks, small = n
            g = v * (1.12 if "L" in marks else 1.04 if "M" in marks else 1)
            if plucked and len(L) > 1:
                g *= 1.05 if k == len(L) - 1 else 1.02 if k == 0 else 0.93
            a = t + rnd.gauss(0, 0.004)
            if rolled:
                a += (k - (len(L) - 1) * 0.6) * min(0.055, 0.3 / len(L))
            b = sec(q0 + d)
            if "." in marks:
                b = a + max(0.09, (b - t) * 0.45)
            elif h.inside or "M" in marks:
                b += 0.03
            elif keys:
                b = t + (b - t) * (0.72 if leap and d < 1 else 0.84 if d < 2 else 0.93)
            else:
                b -= min(0.09, 0.1 * (b - t)) if not plucked else 0.02
            w = min(0.09, 0.3 * (b - t) / max(1, len(small)))
            for j, y in enumerate(small if k == 0 else []):
                ev.append([a - w * (len(small) - j), a - w * (len(small) - j - 1) + 0.02, y, g * 0.8])
            ev.append([a, max(b, a + 0.06), m, g])
    return ev


def pedals(marks, notes, sec, end):
    own = [(float(q), w) for q, w in marks if w in ("P", "*")]
    if own:
        cc = []
        for q, w in own:
            t = sec(q)
            cc += (
                [(max(0, t - 0.05), 64, 0)] if w == "*" else [(max(0, t - 0.03), 64, 0), (t + 0.06, 64, 110)]
            )
        return cc
    band = sorted((float(q), float(d), m) for q, d, m, *_ in notes)
    return render.pedal(lied.pedal(band, end), sec) if band else []


def breathe(x, ev, loud, sec, end):
    """Bows and breath do not hold a note as a machine does: it opens and closes, follows the crescendo while it sounds, and at the end of a phrase it dies away. `ev` with the moments when it is heard"""
    g = np.arange(0, end + 0.05, 0.05)
    q = lambda t: float(np.interp(t, [sec(v) for v in g], g))  # noqa: E731
    T, G = [0.0], [1.0]
    ev = sorted(ev)
    for k, (a, b, *_) in enumerate(ev):
        if a <= T[-1]:
            continue
        nxt = ev[k + 1][0] if k + 1 < len(ev) else b + 1
        b = min(b, nxt)
        long = min(1.0, max(0.0, (b - a - 0.35) / 0.9))
        v0 = loud(q(a))
        grown = [loud(q(a + (b - a) * u)) / v0 for u in (0.35, 0.7, 1)]
        last = nxt - b > 0.18
        T += [a, a + (b - a) * 0.35, a + (b - a) * 0.7, b - 0.001]
        G += [
            1 - 0.1 * long,
            grown[0] * (1 + 0.08 * long),
            grown[1] * (1 + 0.02 * long),
            grown[2] * (1 - (0.42 if last else 0.12) * long),
        ]
    t = np.arange(len(x)) / SR
    c = uniform_filter1d(np.interp(t, T, G), int(0.03 * SR))
    return x * c.astype("f4")[:, None]


def play(o, staves, played, marks, sec, end, flute):
    """-> what goes with the flute, stereo; {instrument: [[q, d, midi]]}"""
    bows()
    for s in staves:
        s.inst = BOWS.get(s.inst, s.inst)
    rnd = random.Random(zlib.crc32(o["id"].encode()))
    loud, hits = swell(marks, end)
    breaths = [float(q) for q, w in marks if w == ","]
    stems, band = {}, {}
    for s in staves:
        together = s.inst in ("piano", "harp", *KEYS)
        k = s.inst if together else s.name
        x = stems.setdefault(k, [s, [], []])
        x[1] += fingers(s, played[s.name], sec, loud, hits, o["beat"], flute, breaths, rnd)
        x[2] += played[s.name]
        band.setdefault(s.inst, []).extend([float(q), float(d), m] for q, d, m, *_ in played[s.name])
    atk = render.attacks(sorted({s.inst for s in staves}))
    last = max(sec(n[0] + n[1]) for L in played.values() for n in L)
    N = int((sec(end) + 6) * SR)
    ir = render.hall()
    share = {x[0].inst: sum(y[0].inst == x[0].inst for y in stems.values()) for x in stems.values()}

    def one(k):
        s, ev, notes = stems[k]
        i, late = s.inst, atk[s.inst]
        part = render.INST[i][5]
        mine = []
        for a, b, m, g in ev:
            w = late.get(m) or late[min(late, key=lambda x: abs(x - m))]
            v = 127 * part * (0.16 + 0.72 * min(1, g)) + rnd.gauss(0, 1.5)
            mine.append(
                [
                    max(0, a - w),
                    max(b - w + (0.05 if render.INST[i][4] else 0), a - w + 0.06),
                    m,
                    int(min(118, max(16, v))),
                ]
            )
        mine = render.restrike(mine, 0.015)
        mine, goes = render.farewell(i, mine, last)
        cc = pedals(marks, notes, sec, end) if i in ("piano", "harp") and o.get("pedal", True) else []
        cc = [c for c in cc if c[1] != 64 or c[0] < last - 0.3]
        x = render.play(i, mine, f"{o['id']}-{k.strip('!')}", cc)[:N].copy()
        if goes:
            a = int(goes * SR)
            z = np.arange(max(0, len(x) - a)) / SR / render.FADE.get(i, 1.9)
            x[a:] *= (np.cos(np.minimum(1, z) * math.pi / 2) ** 2).astype("f4")[:, None]
        if render.INST[i][4]:
            gone = render.missing(x, mine)
            assert not gone, f"{k}: {len(gone)} of {len(mine)} notes cannot be heard: {gone[:6]}"
            if i not in KEYS:
                x = breathe(x, ev, loud, sec, end)
        return np.pad(x, ((0, N - len(x)), (0, 0)))

    with ThreadPoolExecutor(2) as ex:
        raw = dict(zip(stems, ex.map(one, stems)))
    acc = np.zeros((N, 2), "f4")
    turn = {}
    for k, x in raw.items():
        i = stems[k][0].inst
        _, g, pan, wet, *_ = render.INST[i]
        n = turn[i] = turn.get(i, -1) + 1
        pan += 0.25 * n  # the second violins sit further in
        x = x * 10 ** ((g + o.get("trim", {}).get(k, 0) - 10 * math.log10(share[i]) - render.level(x)) / 20)
        x = x * np.array([math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)], "f4") * 1.414
        acc += (x + wet * np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)).astype("f4")
    return acc, {k.strip("!"): sorted(v) for k, v in band.items()}


def whole(bars):
    """A trill over tied notes is one, and it ends with the small notes that come after it"""
    notes = [(b, n) for b in bars for n in b.notes]
    for i, (_, n) in enumerate(notes):
        if "trill" not in n.marks:
            continue
        for b, x in notes[i + 1 :]:
            if n.tie and "trill" not in x.marks and not x.grace:
                n.d, n.tie = n.d + x.d, x.tie
                n.opens, n.closes = n.opens + x.opens, n.closes + x.closes
                b.notes.remove(x)
                continue
            if x.grace and not x.lean and not n.after:
                n.after, x.grace = x.grace, []
            break


def sing(bars, sec, beat, sh, end):
    """The flute: duos.performed with a steady strength, and over it the dynamics that are written, all of them"""
    from copy import deepcopy

    marks = [(float(n.q), w) for b in bars for n in b.notes for w in n.words]
    loud, hits = swell(marks, end)
    plain, soft = deepcopy(bars), set()  # soft: a dot under a line, almost joined
    for b in plain:
        for n in b.notes:
            n.words = []
            if "staccato" in n.marks and "tenuto" in n.marks:
                n.marks.remove("staccato")
                soft.add(float(n.q))
    whole(plain)
    out = []
    for L in duos.performed(plain, sec, beat, sh):
        out.append([[q, d, m, g * loud(q) / FORCE["mf"] * hits.get(q, 1)] for q, d, m, g in L])
    out[1] = [[q, d * (0.8 if q in soft else 1), m, g] for q, d, m, g in out[1]]
    return out


def one(o):
    head, voices = copied.read(HERE / f"{o['abc']}.abc")
    raw = voices[0]
    _, staves = read(HERE / f"{o['abc']}.band")
    bad = copied.faults(voices) + faults(raw, staves)[0]
    assert not bad, bad
    d = build.OUT / o["id"]
    d.mkdir(parents=True, exist_ok=True)
    num, den = map(int, head["M"].split("/"))
    sh = copied.sharps(head["K"])
    order = copied.unfold(raw)
    bars = continuo.laid(raw)
    end = float(bars[-1].q + sum(n.d for n in bars[-1].notes))
    beat = o["beat"]
    played, marks = spread(staves, order, bars)
    held = {(float(n.q), float(n.q + n.d)) for b in bars for n in b.notes if "fermata" in n.marks} | {
        (float(n[0]), float(n[0] + n[1])) for L in played.values() for n in L if "H" in n[5] and order
    }
    sec = Clock(o["bpm"], marks, held, end, num * 4 / den)
    f = d / "score.musicxml"
    copied.musicxml(head, bars, f)
    solo, sung = sing(bars, sec, beat, sh, end)
    seen, last, drawn = score.verify(f)
    duos.same(
        o["id"],
        seen,
        solo,
        sum(len(n.after) + (0 if n.lean else len(n.grace)) for b in bars for n in b.notes),
    )
    assert abs(last - end) < 1e-3 and len(drawn) == len(bars), (last, end, len(drawn), len(bars))
    acc, band = play(o, staves, played, marks, sec, end, solo)
    fl = voice.live(sung, sec, len(acc) / SR)
    fl = np.pad(fl, (0, max(0, len(acc) - len(fl))))[: len(acc)]
    g = 10 ** ((render.INST["flute"][1] + o.get("trim", {}).get("flute", 0) - render.level(fl[:, None])) / 20)
    a, acc = render.master((fl * g).astype("f4"), acc)
    on = np.abs(fl) > np.abs(fl).max() * 0.1
    g *= float(np.median(a[on] / (fl[on] * g)))
    e = render.envelope(acc + a[:, None])
    stop = int(max(np.nonzero(e > e.max() * 10 ** (-52 / 20))[0][-1] + 0.15 * SR, (sec(end) + 1.2) * SR))
    a, acc = a[:stop], acc[:stop].copy()
    n = min(len(acc), int(0.6 * SR))
    acc[-n:] *= (np.linspace(1, 0, n, dtype="f4") ** 2)[:, None]
    solo, sung = (
        [[round(q, 4), round(x, 4), m, round(float(v * g), 3)] for q, x, m, v in L] for L in (solo, sung)
    )
    build.keep(d / "backing.mp3", acc)
    build.sample(d, a, acc, solo, sec)
    q, t = build.quarters(sec, end, 0.25)
    key = o["key"]
    lvl, why, pts, rng = level.grade([x[:3] for x in solo], sec, key)
    meta = dict(
        id=o["id"],
        title=o["title"],
        subtitle=o["subtitle"],
        composer=o["composer"],
        collection=o.get("collection", "Repertoire"),
        kids=False,
        level=o.get("level") or lvl,
        bpm=o["bpm"],
        meter=[num, den],
        beat=beat,
        swing=False,
        key=key,
        bars=len(bars),
        duration=round(len(acc) / SR, 2),
        instrument="Flute",
        palette=list(o["palette"]),
        ambience=o["ambience"],
        fire=[],
        about=o["about"],
        rights=o["rights"],
        credits=build.CREDITS.replace("VSCO 2", OLDER if any(i in KEYS for i in band) else "VSCO 2"),
        parts=[render.INST[i][6] for i in band],
        band=[[i, round(a, 3), round(b, 3), m] for i, v in band.items() for a, b, m in v],
        recipe=recipe(o),
        reasons=why,
        points=pts,
        range=rng,
        keyName=score.keyname(key),
        end=end,
        map={"q": q, "t": t},
        solo=solo,
        played=[sung],
    )
    (d / "piece.json").write_text(
        json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    return f"{o['id']:20} level {lvl} ({pts}) {meta['duration']:.0f}s {len(bars)} bars {score.keyname(key)} {sum(x.stat().st_size for x in d.iterdir()) / 1e6:.1f} MB  {'; '.join(why)}"


def recipe(o):
    return fingerprint(
        o,
        ("copied.py", "duos.py", "recital.py", "render.py"),
        tuple(HERE / f"{o['abc']}.{x}" for x in ("abc", "band")),
        "r",
    )


# ------------------------------------------------------------------ to compare with the print


def draw(name, folder):
    """The flute and every stave, as they are written, without unfolding the repeats"""
    import resvg_py
    import verovio
    from music21 import articulations, bar, chord, clef, duration, key, meter, note, spanner, stream, tie
    from music21 import expressions as E

    head, voices = copied.read(HERE / f"{name}.abc")
    _, staves = read(HERE / f"{name}.band")
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    bad, look = faults(voices[0], staves)
    print(*bad, *look, sep="\n")
    s = stream.Score()

    def word(x):
        n, a, o = x
        return f"{n}{'#' * a if a > 0 else '-' * -a}{o}"

    def part(name, bars, sign):
        p = stream.Part(id=name)
        p.partName = name
        open_, tied = [], set()
        for i, hits in enumerate(bars):
            m = stream.Measure(number=i + 1)
            f = voices[0][i]
            if not i:
                m.insert(0, sign())
                m.insert(0, key.KeySignature(copied.sharps(head["K"])))
                m.insert(0, meter.TimeSignature(head["M"]))
            elif f.key is not None:
                m.insert(0, key.KeySignature(f.key))
            if i and f.meter:
                m.insert(0, meter.TimeSignature("/".join(map(str, f.meter))))
            if f.end:
                m.rightBarline = bar.Repeat("end") if f.end == "repeat" else bar.Barline("double")
            top = max(h.layer for h in hits) + 1
            for k in range(top):
                v = stream.Voice() if top > 1 else m
                for h in (h for h in hits if h.layer == k):
                    y = (
                        note.Rest()
                        if not h.keys
                        else note.Note(word(h.keys[0][2]))
                        if len(h.keys) == 1
                        else chord.Chord([word(x[2]) for x in h.keys])
                    )
                    y.duration = duration.Duration(h.d)
                    for n, x in zip(y.notes if len(h.keys) > 1 else [y], h.keys):
                        was = x[0] in tied
                        if x[1] or was:
                            n.tie = tie.Tie("continue" if x[1] and was else "start" if x[1] else "stop")
                    tied = (tied - {x[0] for x in h.keys}) | {x[0] for x in h.keys if x[1]}
                    for w in h.marks:
                        if w and w in ".LM":
                            y.articulations.append(
                                {
                                    ".": articulations.Staccato,
                                    "L": articulations.Accent,
                                    "M": articulations.Tenuto,
                                }[w]()
                            )
                        elif w == "H":
                            y.expressions.append(E.Fermata())
                        elif w == "R":
                            y.expressions.append(E.ArpeggioMark())
                    if h.keys:
                        for _ in range(h.ends[0]):
                            open_.append(spanner.Slur())
                            p.insert(0, open_[-1])
                        for z in open_:
                            z.addSpannedElements(y)
                        for _ in range(h.ends[1]):
                            open_.pop(0 if h.ends[0] and len(open_) > 1 else -1)
                    v.insert(h.q, y)
                if top > 1:
                    m.insert(0, v)
            p.append(m)
        s.insert(0, p)

    def flute():
        for b in voices[0]:
            yield [
                Hit(
                    n.q - b.q,
                    n.d,
                    [(n.midi, n.tie, (n.name, n.alter, n.octave))] if n.name else [],
                    [
                        {"staccato": ".", "accent": "L", "tenuto": "M", "fermata": "H"}.get(w, "")
                        for w in n.marks
                    ],
                    ends=(n.opens, n.closes),
                )
                for n in b.notes
            ]

    part("flute", list(flute()), clef.TrebleClef)
    for x in staves:
        if not x.of:
            part(
                x.name,
                x.bars,
                {
                    "treble": clef.TrebleClef,
                    "bass": clef.BassClef,
                    "alto": clef.AltoClef,
                    "tenor": clef.TenorClef,
                }[x.clef],
            )
    f = folder / f"{name}.musicxml"
    s.write("musicxml", str(f))
    v = verovio.toolkit()
    v.setOptions(
        {
            "scale": 42,
            "pageWidth": 2900,
            "pageHeight": 2900,
            "adjustPageHeight": True,
            "header": "none",
            "footer": "none",
            "mnumInterval": 1,
            "breaks": "auto",
        }
    )
    v.loadFile(str(f))
    for k in range(v.getPageCount()):
        p = folder / f"{name}-full-{k + 1}.png"
        p.write_bytes(
            bytes(
                resvg_py.svg_to_bytes(
                    svg_string=v.renderToSVG(k + 1), background="white", font_family="Times New Roman"
                )
            )
        )
        print(p)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--draw" in sys.argv:
        draw(*[x for x in sys.argv[1:] if x != "--draw"])
        sys.exit()
    from .firsts import WITH

    LIST += WITH
    todo = [o for o in LIST if len(sys.argv) < 2 or o["id"] in sys.argv[1:]]
    bad = 0
    with ProcessPoolExecutor(1) as ex:
        for o, r in [(o, ex.submit(one, o)) for o in todo]:
            try:
                print(r.result(), flush=True)
            except Exception as e:
                import traceback

                bad += 1
                print("FAILED", o["id"], type(e).__name__, e, traceback.format_exc()[-900:], flush=True)
    from . import check, reband

    reband.written([o["id"] for o in todo])
    build.index()

    sys.exit(bad or check.main([o["id"] for o in todo]))
