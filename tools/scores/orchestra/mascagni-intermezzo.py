"""The square is empty: everybody is at mass. The violins pray on their own, and then the organ comes out through the door of the church with a tune that is not
for God.

Who plays, and why: what Mascagni wrote. Strings alone in the first part, four voices of a hymn; an oboe answers them twice. Organ and harp: they come in with the
great tune, the harp with its chords after the beat and the organ holding, because what we see is the door of a church. Horn: it thickens the loudest bars. Cellos and basses: the bass in octaves, more
and more weight."""

from bt.hands import Hands, gathered, gently, line, moved, within
from bt.reband import joined

HALL = 2.9
LOUDNESS = -21


def write(s, p):
    h = Hands(p)
    up, low = h("rh", 0, 0, 16), h("lh", a=0, b=16)
    s.add("violins", within(line(up, -1), 57, 79))
    s.add("violas", within(line(up, 0), 53, 72))
    s.add("cellos", within(line(low, -1), 41, 62))
    s.add("basses", within(moved(line(low, 0), -12), 28, 46))
    s.add("violas", within(h("rh", 1, 0, 8), 53, 72))
    s.add("oboe", h("rh", 1, 8, 13, level=1.2))
    both = h("rh", a=16) + h("lh", 1, 16)
    s.add("harp", within(both, 33, 90), 0.5)
    pad = gathered([n for n in both if n[1] < 2], 2, h.end)
    s.add("organ", [[*n[:3], "", n[4] * 0.75, n[5] * 0.75] for n in within(line(pad, 0, 1, -1), 53, 72)])
    s.add("cellos", within(line(h("lh", 0, 16), -1), 36, 58))
    s.add("basses", within(line(h("lh", 0, 16, level=0.9), 0), 28, 46))
    full = [[*n[:3], "", n[4] * 0.9, n[5] * 0.9] for n in pad if h.at(28) <= n[0] < h.at(44)]
    s.add("violins", within(line(full, -1), 65, 77))
    s.add("violas", within(line(full, 1), 57, 69))
    s.add("horn", within(line([n for n in full if n[0] < h.at(38)], 2), 53, 67))
    joined(s, "violins", "violas", "cellos", "basses", "organ", "horn", most=6)
    gently(s, "violins", "violas", "cellos", "basses", "organ", "horn", "oboe")
    s.trim |= {"violins": -2, "violas": -1, "cellos": 0, "basses": -4, "oboe": -4, "harp": 0, "organ": -3, "horn": -6}
    s.dynamics([(0, 1), (28, 0.9), (32, 0.75), (38, 0.8), (42, 1), (48, 1)])
