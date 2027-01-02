"""A pavane that a little princess could have danced, long ago, at the court of Spain. Ravel said that no princess had died: he liked the sound of the words.

Who plays, and why: the small orchestra for which he wrote it ten years after the piano; the flute has the tune that there begins with a horn. Violas and violins,
plucked: the quavers of the beginning. Bassoon: the line that goes down inside. Clarinet and violas, short: the far away chords. Harp: each time that the tune
comes back, as in his score. Violins, violas and cellos, held: the harmony under the harp, and the whole of the loud places. Horn: one
long note at the end."""

from bt.hands import Hands, besides, brief, gathered, gently, line, marked, within
from bt.reband import joined

HALL = 2.6
LOUDNESS = -24


def write(s, p):
    h = Hands(p)

    def plucked(a, b):
        up = h("rh", 0, a, b)
        s.add("violins_pizz", brief(within([n for n in line(up, -1) if n[2] >= 59], 57, 84), 1))
        s.add("violas_pizz", brief(within([n for n in line(up, 0) if n[2] < 67], 50, 74), 1))

    def floor(a, b, level=1.0):
        low = line(h("lh", 0, a, b, level), 0)
        s.add("cellos", within([n for n in low if n[1] >= 1] or low, 36, 58))
        s.add("basses", within([n for n in low if n[1] >= 1 and n[2] < 50], 28, 45))

    def strings(a, b, level=1.0):
        up = besides(p, h("rh", a=a, b=b, level=level))
        s.add("violins", within(line(up, -1), 57, 79))
        s.add("violas", within(line(up, 0, 1), 53, 72))

    plucked(0, 7)
    s.add("cellos_pizz", brief(within(line(h("lh", 0, 0, 4), 0), 36, 60), 1))
    floor(4, 9)
    s.add("bassoon", within(line(h("lh", 1, 4, 9), -1), 43, 64))
    strings(7, 9)
    for a, b in ((9, 14), (16, 21)):
        up = h("rh", a=a, b=b, level=1.1)
        s.add("clarinet_short", brief(within(line(up, -1), 57, 80)))
        s.add("violas_short", brief(within(line(up, 0, 1), 50, 72)))
        floor(a, b, 0.9)
    for a, b in ((14, 16), (21, 24)):
        strings(a, b)
        floor(a, b)
    for a, b, size in (
        (24, 31, 2),
        (31, 35, 4),
        (56, 63, 2),
        (63, 67, 4),
    ):  # the harp, and who holds under it
        both = h("rh", a=a, b=b) + h("lh", a=a, b=b)
        s.add("harp", marked([n for n in both if 33 <= n[2] <= 88], ""))
        floor(a, b, 0.9)
        hold = gathered([n for n in both if 55 <= n[2] <= 76], size, h.end)
        s.add("violins", [[*n[:3], "", n[4] * 0.8, n[5] * 0.8] for n in within(line(hold, -1), 62, 76)])
        s.add("violas", [[*n[:3], "", n[4] * 0.8, n[5] * 0.8] for n in within(line(hold, 0), 55, 67)])
    strings(35, 36)
    floor(35, 36)
    for a, b in ((36, 46), (46, 56)):  # in minor
        up = besides(p, h("rh", a=a, b=b))
        s.add("clarinet" if a == 36 else "violins", within(line(up, -1), 60, 82))
        s.add("violas", within(line(up, 0), 55, 74))
        s.add("bassoon", within([n for n in line(h("lh", 1, a, b), -1) if n[1] >= 0.45], 43, 64))
        floor(a, b)
    strings(67, 72)
    floor(67, 72)
    s.add("harp", marked([n for n in h("rh", a=68) + h("lh", a=68) if 33 <= n[2] <= 88], "!"))
    s.add("horn", within(line(gathered(h("rh", a=67, b=70, level=0.9), 4, h.end), 0), 55, 67))
    joined(s, "violins", "violas", "cellos", "basses", "bassoon", "clarinet", "horn", most=4)
    gently(s, "violins", "violas", "cellos", "basses", "bassoon", "clarinet", "horn")
    s.trim |= {
        "violins_pizz": 0, "violas_pizz": 0, "cellos_pizz": 0, "violins": -3, "violas": -2, "cellos": -1, "basses": -5, "bassoon": -6, "clarinet": -6,
        "clarinet_short": -4, "violas_short": -3, "harp": -1, "horn": -7,
    }  # fmt: skip
    s.dynamics([(0, 1), (33, 1), (35, 0.9), (46, 0.95), (60, 0.95), (63, 0.8), (72, 0.75)])
