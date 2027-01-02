"""The air of the third suite: one voice that hangs in the air, two that sing quietly inside, and a bass that walks.

Nothing is added: they are the four voices of Bach, each in its place.

Who plays, and why. Violins and violas: the second violins and the violas of the suite, note by note; the flute has the line of the first violins. Cellos and
basses, plucked: the bass of Bach, in even quavers, plucked as so many orchestras do, so that it walks and does not weigh. A harpsichord, very far behind:
it kept the company of every bass in his time; it says the chord once in each half bar."""

from bt.hands import Hands, gently, marked, moved, sounding, within
from bt.reband import joined

HALL = 2.7
LOUDNESS = -20


def write(s, p):
    h = Hands(p)
    s.add("violins", h("rh", 0))
    s.add("violas", h("rh", 1))
    s.add("cellos_pizz", h("lh"))
    s.add("basses_pizz", within(moved(h("lh", a=12, level=0.7), -12), 28, 45))
    s.add("harpsichord", marked([n for n in sounding(h("rh", level=0.45), 2, h.end) if n[0] >= h.at(12)], "!"))
    joined(s, "violins", "violas")
    gently(s, "violins", "violas")
    s.trim |= {"violins": -1, "violas": 1, "cellos_pizz": 1, "basses_pizz": -3, "harpsichord": -7}
