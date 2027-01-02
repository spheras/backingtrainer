"""A prince who has been turned into a bumblebee flies over the sea to his father. The orchestra only has to get out of his way.

Who plays, and why: that of the opera, as light as it is there. Violins, violas, cellos and basses, plucked: a dry point at each step. Violas that tremble: the
wings, when the tune shakes on two notes. Violins with the bow: the answers in the middle, where the bumblebee goes behind something. Horn: the long notes that wait for it."""

from bt.hands import Hands, besides, brief, line, within

HALL = 1.6
LOUDNESS = -23


def write(s, p):
    h = Hands(p)
    up, low = besides(p, h("rh")), h("lh")
    dots = [n for n in up if n[1] >= 0.9 and n[1] < 1.5 or n[3] == "."]
    s.add("violins_pizz", brief(within(line(dots, -1), 57, 84)))
    s.add("violas_pizz", brief(within(line(dots, 0), 50, 76)))
    s.add("cellos_pizz", brief(within([n for n in line(low, -1) if n[1] >= 0.9 and n[1] < 1.9], 36, 62)))
    s.add("basses_pizz", brief(within([n for n in line(low, 0) if n[1] >= 0.9 and n[1] < 1.9], 28, 45)))
    # A bar where two notes shake: the chord, trembling
    for k in range(len(h.starts)):
        v = [n for n in h("rh", a=k, b=k + 1) if n[1] <= 0.3]
        pitches = sorted({n[2] for n in v})
        if len(v) >= 6 and len(pitches) <= 3:
            q, end = v[0][0], v[-1][0] + 0.25
            s.add("violas_tremolo", [[q, end - q, m, "", v[0][4], v[-1][5]] for m in (pitches[0], pitches[-1]) if 50 <= m <= 76])
        elif len(v) >= 6:
            run = within(besides(p, v), 57, 84)
            s.add("violins_quick", [[*n[:3], "s" if i else "", *n[4:]] for i, n in enumerate(run)], 0.4)
    s.add("horn", [[*n[:3], "", n[4] * 0.4, n[5] * 0.8] for n in within([n for n in h("rh") + low if n[1] >= 1.9], 53, 67)])
    s.trim |= {
        "violins_pizz": 1, "violas_pizz": 0, "cellos_pizz": 1, "basses_pizz": -2, "violas_tremolo": -3, "violins_quick": -5, "horn": -8,
    }  # fmt: skip
    s.dynamics([(0, 1.25), (50, 1.15), (60, 1), (78, 0.95), (90, 0.85), (94, 0.6), (96, 1)])
