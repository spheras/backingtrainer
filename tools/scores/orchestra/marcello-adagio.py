"""The slow movement of a Venetian concerto: a line with its ornaments over chords that beat like a slow heart.

Who plays, and why: the strings of the concerto, that repeat the same chord six times in each bar while the soloist, an oboe, embroiders. Violins and violas
above, cellos and basses below. Harpsichord: the bass of a concerto of that time had it, and the ornaments of the tune are those that Bach wrote for it; it
breaks a chord at the beginning of each bar."""

from bt.hands import Hands, line, marked, moved, sounding, within
from bt.reband import joined

HALL = 2.4
LOUDNESS = -20


def write(s, p):
    h = Hands(p)
    rh, lh = h("rh"), h("lh")
    # The bows keep the chord, and the pulse is plucked under them: so it beats without a saw
    s.add("violins", within(line(rh, -1), 57, 76))
    s.add("violas", within(line(rh, 0), 50, 72))
    s.add("violas_pizz", within(line(rh, 0, 1), 50, 72))
    s.add("cellos", within(line(lh, -1), 38, 60))
    s.add("cellos_pizz", within(line(lh, 0), 36, 60))
    s.add("basses_pizz", within(moved([n for n in line(lh, 0) if n[0] % 3 < 0.01], -12), 28, 45))
    s.add("harpsichord", marked(within(sounding(h("rh", level=0.7) + h("lh", level=0.7), 3, h.end), 45, 72), "!"))
    joined(s)
    s.dynamics([(0, 0.75), (4, 0.95), (33, 0.95), (36, 0.65), (41, 0.6)])
    s.trim |= {"violins": -3, "violas": -2, "cellos": -2, "violas_pizz": 1, "cellos_pizz": 1, "basses_pizz": -3, "harpsichord": -4}
