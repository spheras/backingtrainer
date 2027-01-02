"""A garden at dusk, and people who walk two by two, very straight, and say cruel things to each other without raising their voice.

Who plays, and why: the orchestra of Fauré. Cellos and violas, plucked: the quavers that do not stop from the first bar to the last; the whole piece walks on them.
Clarinet and oboe: the tune when the flute leaves it, and the thirds under it. Violins and violas with the bow: they come in with the great phrase, and have the
word when it gets angry. Bassoon and horn: the long notes under that anger. Basses: each step."""

from bt.hands import Hands, besides, brief, gently, line, steady, within
from bt.reband import joined

HALL = 2.4
LOUDNESS = -23.5


def write(s, p):
    h = Hands(p)
    bass = h("lh", 0)
    s.add("cellos_pizz", brief(within([n for n in line(bass, -1) if n[2] < 52], 36, 60), 1))
    s.add("violas_pizz", brief(within([n for n in line(bass, -1) if n[2] >= 52], 50, 74), 1))
    s.add("basses_pizz", brief(within([n for n in line(bass, 0) if n[2] < 46], 28, 45), 2))
    for a, b in ((39, 56), (64, 82)):  # what holds under them
        s.add("bassoon", steady(within(h("lh", 1, a, b), 38, 62)))
    for a, b in ((39, 55),):
        s.add("cellos", within([n for n in line(h("lh", 0, a, b), 0) if n[1] >= 2], 36, 55))

    def split(a, b, tune, chord):
        up = besides(p, h("rh", 0, a, b))
        long = [n for n in up if n[1] >= 0.75 or n[3] == ""]
        keep = {round(n[0], 2) for n in long if n[1] >= 0.45}
        s.add(tune, within(line([n for n in up if round(n[0], 2) in keep], -1), 62 if tune == "oboe" else 57, 84))
        s.add(chord, brief(within(line(h("rh", 1, a, b), 0, -1), 50, 74)))

    split(0, 22, "clarinet", "violas_pizz")
    split(22, 30, "violins", "violas_pizz")
    split(30, 35, "oboe", "violas_pizz")
    split(35, 39, "violins", "violas_pizz")
    split(39, 56, "violins", "violas")
    split(56, 72, "clarinet", "violas_pizz")
    split(72, 84, "violins", "violas_pizz")
    split(84, 105, "clarinet", "violas_pizz")
    s.add("violins", within(line(h("rh", 0, 30, 34, level=0.8), 0), 57, 76))
    s.add("horn", within([n for n in h("rh", 1, 39, 56, level=0.9) if n[1] >= 2], 55, 67))
    joined(s, "violins", "clarinet", "bassoon", "cellos", "horn", "oboe", most=8)
    gently(s, "violins", "clarinet", "bassoon", "cellos", "horn", "oboe", "violas")
    s.trim |= {
        "cellos_pizz": 1, "violas_pizz": -1, "basses_pizz": -3, "violins": -2, "violas": -4, "clarinet": -4, "oboe": -5, "bassoon": -6, "cellos": -3, "horn": -7,
    }  # fmt: skip
    s.dynamics([(0, 1), (30, 1), (32, 0.8), (40, 0.85), (55, 0.9), (57, 1), (105, 1)])
