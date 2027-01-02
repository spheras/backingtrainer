"""Forty-six bars, hardly louder than a breath, for a small church on a June afternoon.

Who plays, and why. Violins, violas, cellos and basses: the voices of the choir, which Mozart himself doubles with the strings from beginning to end, and the short
passages where they play alone. Organ: the other thing that he asks for; it keeps the chords very far behind. The choir itself is not here."""

from bt.hands import Hands, gently, line, moved, within
from bt.reband import joined

HALL = 3.2
LOUDNESS = -21


def write(s, p):
    h = Hands(p)
    rh, lh = h("rh"), h("lh")
    s.add("violins", within(line(rh, -1), 57, 79))
    s.add("violas", within(line(rh, 0), 50, 72))
    s.add("cellos", within(line(lh, -1), 38, 62))
    s.add("basses", within(moved(line(lh, 0), -12), 28, 45))
    s.add("organ", [[*n[:3], "", 0.3, 0.3] for n in within(h("rh"), 53, 72) + within(line(lh, 0), 40, 60)])
    joined(s, "violins", "violas", "cellos", "basses", "organ", most=8)
    gently(s, "violins", "violas", "cellos", "basses", "organ")
    s.trim |= {"violins": -2, "violas": 0, "cellos": 0, "basses": -4, "organ": -6}
