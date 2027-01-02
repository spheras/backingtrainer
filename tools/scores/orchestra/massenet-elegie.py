"""Somebody who has lost something says it, and behind them a cello says it again, lower.

Who plays, and why. Strings, and nothing but strings: Massenet wrote this tune first for the piano, and then gave it to a cello and a string orchestra in the
music of *Les Érinnyes*. Violins and violas: the chords that arrive late, always after the beat. Cellos: the other voice, that answers the tune from below.
Basses: the ground. A clarinet begins, and a harp is there for the only two chords that are loud."""

from bt.hands import Hands, gently, line, marked, moved, within
from bt.reband import joined

HALL = 2.6
LOUDNESS = -21


def write(s, p):
    h = Hands(p)
    s.add("clarinet", line(h("rh", a=0, b=2), -1))
    s.add("violas", within(line(h("rh", a=0, b=2), 0), 50, 74))
    rh, lh = h("rh", a=2, b=26), h("lh")
    # The same chord struck again and again on the off-beat: said again each time, and only what changes is slurred
    s.add("violins", within(line(rh, -1), 57, 79))
    s.add("violas", within(line(rh, 0), 50, 74))
    s.add("cellos", within(line(lh, -1), 36, 64))
    s.add("basses", within(moved([n for n in line(lh, 0) if n[2] <= 50 and n[1] >= 1], -12), 28, 43))
    s.add("harp", marked(within(h("rh", a=24, b=26) + h("lh", a=24, b=26), 33, 86), "!"))
    joined(s, "cellos", "basses")
    joined(s, "violins", "violas", most=1)
    gently(s, "cellos", "basses", "clarinet")
    s.trim |= {"violins": -2, "violas": -1, "cellos": 1, "basses": -5, "clarinet": -3, "harp": -4}
