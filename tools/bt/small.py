"""The bands of the tunes for the smallest: few chords, one thing at a time, and somebody new at each turn. What they share is here, so that each one only has to
say who plays, when and why. It works out the voices of the strings from the chords: each one goes to the nearest note, as people who sing by ear do."""

import re

from .abc import STEP
from .patterns import patterns

KINDS = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10)}
NAMES = "c c# d eb e f f# g g# a bb b".split()
# How much louder or softer each one goes, beside the others
TRIM = {"guitar": -10, "harpsichord": -8, "harp": -4, "folk_harp": -4, "glockenspiel": -8, "bells": -8, "marimba": -5, "xylophone": -9, "vibraphone": -6, "kalimba": -6, "harmonica": -8,
        "clarinet": -5, "oboe": -7, "bassoon": -5, "bassoon_short": -7, "clarinet_short": -7, "trumpet_short": -8, "trumpet_muted": -8, "trombone": -3, "tuba": -4, "tuba_short": -5, "timpani": -4, "violins": -2,
        "violas": 0, "cellos": 2, "horn": -3, "violins_pizz": -2, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip

# These have no low notes: the plucked cellos play their bass. The value: how much higher their chords are
HIGH = {"vibraphone": 0, "strumstick": 0, "marimba": 0, "violas_pizz": 0, "kalimba": 12}


def name(m):
    return f"{NAMES[m % 12]}{m // 12 - 1}"


def tones(c):
    """A chord -> its pitch classes and that of its bass"""
    r, kind, _, low = re.fullmatch(r"([A-G][#b]?)(m|7|)(/([A-G][#b]?))?", c).groups()

    def pc(x):
        return (STEP[x[0]] + x.count("#") - x.count("b")) % 12

    return [(pc(r) + x) % 12 for x in KINDS[kind]], pc(low or r)


def voicing(c, up=0):
    """A chord -> its bass, its other bass and the chord itself, without the root when it has four notes. `up`: semitones, for the chord"""
    pcs, b = tones(c)
    low = next(m for m in range(43, 55) if m % 12 == b)
    fifth = pcs[2] if b == pcs[0] else pcs[0]
    other = next((m for m in range(low - 1, 42, -1) if m % 12 == fifth), None) or next(
        m for m in range(low + 1, 60) if m % 12 == fifth
    )
    chord = [m + up for m in range(54, 70) if m % 12 in (pcs[1:] if len(pcs) == 4 else pcs)][:3]
    return name(low), name(other), "[" + " ".join(map(name, chord)) + "]"


class Small:
    def __init__(self, s, piece):
        self.s, self.piece = s, piece
        self.V = {c: voicing(c) for x in piece.chords.split("|") for c in x.split()}
        self.p, self.bars, self.song, self.low, self.feet, self.off, self.wave, self.hold = patterns(
            s, piece, self.V
        )
        self.high = patterns(s, piece, {c: voicing(c, 12) for c in self.V})[5]
        self.long = piece.bar
        self.curve = []

    def level(self, a, b, much):
        """How much is heard of everybody, from bar a to bar b"""
        self.curve += [(a, much), (b - 1, much)] if b - 1 > a else [(a, much)]

    def groups(self, h):
        """The chords of a bar -> each one once, and how long it lasts"""
        out = []
        for c in h:
            if out and out[-1][0] == c:
                out[-1][1] += self.long / len(h)
            else:
                out.append([c, self.long / len(h)])
        return out

    def pad(self, who, a, b, soft="ppp", loud="pp", level=None):
        """Long notes, each voice going to the nearest note of the chord that comes. The seventh is for whoever plucks: held, it rubs against the tune"""
        span = {
            "violins": (59, 69, 62),
            "violas": (54, 62, 58),
            "horn": (54, 62, 58),
            "cellos": (36, 57, 50),
            "bassoon": (40, 57, 50),
            "trombone": (43, 57, 50),
            "clarinet": (59, 69, 64),
        }
        for inst in who.split():
            lo, hi, last = span[inst]
            line = []
            for h in self.song[a:b]:
                out = []
                for c, much in self.groups(h):
                    pcs, low = tones(c)
                    if lo < 50:  # the bass
                        last = min((m for m in range(43, 57) if m % 12 == low), key=lambda m: abs(m - last))
                    else:
                        pcs = (
                            pcs[:3] if inst in ("violins", "clarinet") else pcs[1:3] if len(pcs) == 4 else pcs
                        )
                        last = min((m for m in range(lo, hi) if m % 12 in pcs), key=lambda m: abs(m - last))
                    if out and out[-1][0] == last:
                        out[-1][1] += much
                    else:
                        out.append([last, much])
                line.append(" ".join(f"{name(m)}:{much:g}" for m, much in out))
            self.hold(inst, a, " | ".join(line), soft, loud, level)

    def duo(self, feet, off, a, b, level=0.42, dyn="p"):
        """One has the bass, and another (or the same one) the chord"""
        for inst in feet.split():
            self.feet(inst, a, b, level, dyn)
        for inst in off.split():
            (self.high if HIGH.get(inst) else self.off)(inst, a, b, level - 0.06, dyn)

    def drum(self, a, b, **who):
        """`frame_drum="x..o"`: a pattern for each bar"""
        for inst, x in who.items():
            self.s.beat(inst, x, a, b - a, level=0.16 if "drum" in inst else 0.12)

    def chord(self, inst, c, much, short=0.5):
        """A whole chord, from its bass"""
        v = voicing(c, HIGH.get(inst, 0))
        notes = ([] if inst in HIGH else [v[0]]) + [x for x in v[2][1:-1].split() if x != v[0]]
        if inst == "cellos_pizz":  # up there they have no body
            notes = notes[:3]
        return f"[{' '.join(notes)}]!:{much - short:g} r:{short:g}"

    def tutti(self, a, b, much=0.64, horn=True, off="piano", last=None):
        """Everybody, from a to b; `last`: how many bars the last note of the tune has, 1 or 2"""
        last = last or 1
        end = b - last
        self.duo("piano", off, a, end, 0.47, "mp")
        self.feet("basses_pizz", a, end, 0.46, "mp")
        self.pad("violins violas cellos", a, end + 1, "pp", "mp")
        if horn:
            self.pad("horn", a + (b - a) // 2 // 4 * 4, end + 1, "pp", "p")
        g = self.groups(self.song[end])
        self.p(
            "piano",
            "mp " + " ".join(self.chord("piano", c, x, 0.5 if x > 1 else 0.25) for c, x in g),
            end,
            level=0.48,
        )
        self.level(a, b, much)

    def start(self, inst, n=4, level=0.42, much=1.1, wave=False, off=None):
        """The bars before the tune: the last one is a chord that waits"""
        if wave:
            self.wave(inst, 0, n - 1, level)
        else:
            self.duo("cellos_pizz" if inst in HIGH else inst, off or inst, 0, n - 1, level)
        g = self.groups(self.song[n - 1])
        self.p(inst, "> " + " ".join(self.chord(inst, c, x) for c, x in g), n - 1, level=level)
        self.level(0, n, much)

    def close(self, inst, a, chords, level=0.4, much=1.1, roll=True, bass=True):
        """The bars after the tune: each chord note after note, or struck, and the last one stays. `bass=False`: somebody else has it"""
        out = []
        chords = chords.split()
        for c in chords:
            v = voicing(c, HIGH.get(inst, 0))
            notes = v[2][1:-1].split()
            notes = [*notes, notes[1]] if inst in HIGH else [v[0], *notes]
            if c is chords[-1] and len(out) == len(chords) - 1:
                out.append("pp " + self.chord(inst, c, self.long, 0.3))
            elif roll and self.long >= 2:
                out.append(" ".join(f"{x}:.5" for x in notes[:3]) + f" {notes[3]}:{self.long - 1.5:g}")
            elif roll:
                out.append(f"{notes[0]}:.5 {notes[1]} {notes[2]}")
            else:
                out.append(self.chord(inst, c, self.long, self.long / 2))
        self.p(inst, "p " + " | ".join(out), a, level=level)
        if inst in HIGH and bass:
            short = min(1, self.long / 2)
            self.p(
                "cellos_pizz",
                "p " + " | ".join(f"{voicing(c)[0]}:{short:g}. r:{self.long - short:g}" for c in chords),
                a,
                level=0.4,
            )
        self.level(a, a + len(chords), much)

    def done(self):
        self.s.trim |= {k: v for k, v in TRIM.items() if (k, "all") in self.s.parts}
        self.s.dynamics(self.curve)
