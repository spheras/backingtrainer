"""Two dancers, a drum and a whole opera looking at them. The rondeau comes back four times, and between one and another the wind players tell something else.

Who plays, and why. Harpsichord: Rameau wrote it first for it, and it keeps all that he wrote. Violins, violas, cellos and basses: ten years later he took it to
the opera, to *Les Indes galantes*, and they are who play the rondeau there. Oboe, clarinet and bassoon: the couplets, which in a French opera were for the winds alone. Drum:
it is the dance of the great pipe of peace, and somebody has to beat it."""

from bt.hands import Hands, line, moved, within

HALL = 1.9


def write(s, p):
    h = Hands(p)
    for a, b, level in ((0, 16, 0.6), (16, 29, 0.42), (29, 45, 0.6), (45, 61, 0.42), (61, 80, 0.6)):
        s.add("harpsichord", h("rh", a=a, b=b, level=level) + within(h("lh", a=a, b=b, level=level), 33, 84))

    def bows(a, b, level=1.0):
        rh, lh = h("rh", a=a, b=b, level=level), h("lh", a=a, b=b, level=level)
        s.add("violins_short", within([[n[0], min(1, n[1]), *n[2:]] for n in line(rh, -1)], 57, 80))
        s.add("violas_short", within(line(rh, 0, 1), 50, 74))
        s.add("cellos_short", within(line(lh, 0), 36, 60))
        s.add("basses_short", within(moved([n for n in line(lh, 0) if n[0] % 4 < 0.01], -12), 28, 45))

    for a, b in ((0, 16), (29, 45), (61, 80)):
        bows(a, b)
        s.beat("frame_drum", "x..o|x.oo", a, b - a, level=0.4)
    bows(45, 48, 0.8)
    bows(57, 61, 0.6)

    def winds(a, b):
        rh, lh = h("rh", a=a, b=b, level=0.9), h("lh", a=a, b=b, level=0.9)
        s.add("oboe", [[n[0], n[1] * (0.9 if n[1] > 1 else 1), *n[2:]] for n in within(line(rh, -1), 62, 80)])
        s.add("clarinet", [[n[0], n[1] * (0.9 if n[1] > 1 else 1), *n[2:]] for n in within(line(rh, 0), 55, 74)])
        s.add("bassoon", [[n[0], n[1] * (0.9 if n[1] > 1 else 1), *n[2:]] for n in within(line(lh, 0), 36, 60)])

    winds(16, 29)
    winds(48, 57)
    s.trim |= {
        "harpsichord": -2, "violins_short": -1, "violas_short": -1, "cellos_short": 0, "basses_short": -4, "oboe": -5, "clarinet": -5, "bassoon": -3,
        "frame_drum": -4,
    }  # fmt: skip
