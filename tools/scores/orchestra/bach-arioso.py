"""The opening of a cantata, in a church: one voice that prays, soft steps under it, and an organ that breathes.

Who plays, and why: those of the sinfonia. Violins and violas, plucked: the short chords after the beat, that the reduction gives to the right hand. Cellos:
the bass. Organ: a cantata has its bass filled in by the organ of the church, here as softly as it can. The flute has the line of the oboe."""

from bt.hands import Hands, gently, held, line, within
from bt.reband import joined

HALL = 3.0
LOUDNESS = -22.5


def write(s, p):
    h = Hands(p)
    rh, lh = h("rh"), h("lh", 0)
    s.add("violins_pizz", within(line(rh, -1), 57, 86))
    s.add("violas_pizz", within(line(rh, 0, 1), 50, 74))
    s.add("cellos", within(line(lh, 0), 36, 60))
    s.add("organ", within(held(h("rh", level=0.5), 2), 53, 67))
    joined(s, "organ", "cellos")
    gently(s, "organ", "cellos")
    s.dynamics([(0, 1), (15, 1), (16, 0.7), (19, 0.75), (21, 1)])
    s.trim |= {"violins_pizz": 1, "violas_pizz": 1, "cellos": 0, "organ": -3}
