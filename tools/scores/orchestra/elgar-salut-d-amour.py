"""A present for a fiancée: a tune that waits half a beat before every step, as somebody who does not dare.

Who plays, and why: the small orchestra for which Elgar wrote it himself a year later. Violins and violas: the chords that arrive late, which are all the tenderness
of the piece; the violins take the tune when the flute is silent. Cellos and basses: the ground. Clarinet: the sixths that answer in the middle. Horn: only at
the top. A harp says good night."""

from bt.hands import Hands, besides, gathered, gently, line, marked, moved, within
from bt.reband import joined

HALL = 2.3
LOUDNESS = -21


def write(s, p):
    h = Hands(p)
    for k in range(len(h.starts)):
        up, late = h("rh", 0, k, k + 1), h("rh", 1, k, k + 1)
        if late:
            tune = besides(p, line(up, -1))
            s.add("clarinet" if 46 <= k < 54 else "violins", within(tune, 57, 82))
            s.add("violas", within(line(late, 0, -1), 50, 74))
        elif up and k < 92:
            s.add("violins", within(besides(p, line(up, -1)), 57, 82))
            s.add("violas", within(line(up, 0), 50, 74))
    low = [n for n in line(h("lh", 0), 0) if n[2] < 55]
    s.add("basses", within(moved(low, -12), 28, 45))
    s.add("cellos", within(line(h("lh", 0), -1), 36, 60))
    s.add("cellos", within(line(h("lh", 1, level=0.7), 0, -1), 45, 62))
    s.add("horn", within(line(gathered(h("rh", a=72, b=80, level=0.8), 1), 0), 55, 67))
    s.add("harp", marked(h("rh", a=90) + within(h("lh", a=90), 33, 60), "!"), 0.4)
    joined(s, "basses", "horn")
    joined(s, "violins", most=2)
    joined(s, "violas", "cellos", most=1)
    gently(s, "basses", "horn", "violins", "clarinet")
    s.trim |= {"violins": -1, "violas": -2, "cellos": -1, "basses": -5, "clarinet": -5, "horn": -8, "harp": -3}
