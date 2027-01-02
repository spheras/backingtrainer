"""Rain outside, and inside a fire. “To spend by the hearth quiet, contented days, while the rain outside soaks a hundred”: the sonnet that Vivaldi wrote over
these bars says it all.

Who plays, and why: his own score. Violins, plucked: the drops, the first ones and the second ones, each with its own. Violas: one note that lasts and hardly
moves, which is the peace of the house. Cellos: the bass, long here; a double bass plucks it in quavers, as he wrote it."""

from bt.hands import Hands, moved, within
from bt.reband import joined

HALL = 2.0
LOUDNESS = -22


def write(s, p):
    h = Hands(p)
    s.add("violins_pizz", [n for n in h("rh", 0) + h("rh", 1) if n[2] >= 57])
    s.add("violas_pizz", [n for n in h("rh", 0) + h("rh", 1) if n[2] < 57])
    s.add("violas", h("lh", 0))
    s.add("cellos", h("lh", 1))
    s.add("basses_pizz", within(moved(h("lh", 1), -12), 28, 45))
    joined(s, "violas", "cellos", most=4)
    s.trim |= {"violins_pizz": 0, "violas_pizz": 0, "violas": 0, "cellos": 1, "basses_pizz": -2}
