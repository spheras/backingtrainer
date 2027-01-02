"""A waltz that somebody plays sitting down, with a foot on a stool.

Who plays, and why. Guitar: it is a piece for the guitar, by a guitarist; it keeps his bass and his chords, and has given its tune to the flute. Cellos: under the two songs of the middle they hold
the bass that a string lets go too soon."""

from bt.hands import Hands, held, line, within
from bt.reband import joined

HALL = 1.7
LOUDNESS = -21


def write(s, p):
    h = Hands(p)
    s.add("guitar", within(h("lh", level=1.15), 40, 62) + within(h("rh"), 50, 79))
    for a, b in ((20, 30), (62, 78), (78, 94), (126, 142)):
        s.add("cellos", within(line(held(h("lh", a=a, b=b, level=0.7), 3), 0), 40, 60))
    joined(s, "cellos")
    s.dynamics([(0, 1), (99, 1), (100.5, 0.7), (103.5, 0.75), (104.5, 1), (115, 1), (116.5, 0.7), (119.5, 0.75), (120.5, 1), (161, 1)])
    s.trim |= {"guitar": 1, "cellos": 6}
