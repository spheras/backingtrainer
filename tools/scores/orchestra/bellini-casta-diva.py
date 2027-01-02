"""A prayer to the moon, in a wood, at night: one voice, and the strings that move under it like leaves. The people of the forest answer in a murmur, and it goes on.

Who plays, and why: the orchestra of Bellini. Violas: the broken chords in triplets, slurred, which are his whole accompaniment. Cellos and basses: one note for
each chord. Clarinet and horn: the murmur of the choir, which here nobody sings. Violins: only where the voice climbs to the top, and there they hold. A roll of the
timpani under those two places."""

from bt.band import legato
from bt.hands import Hands, gathered, gently, line, moved, within
from bt.reband import joined

HALL = 2.8
LOUDNESS = -21


def write(s, p):
    h = Hands(p)
    for a, b, layer in ((0, 3, 1), (3, 10, 0), (11, 23, 0), (24, 26, 0), (36, 48, 0), (49, 55, 0)):
        s.add("violas", within(line(h("rh", layer, a, b), 0), 50, 74))
    low = [n for a, b in ((0, 26), (36, 57)) for n in line(h("lh", a=a, b=b), 0)]
    s.add("cellos", within(low, 36, 60))
    s.add("basses", within(moved([n for n in low if n[0] >= h.at(12)], -12), 28, 45))
    s.add("violins", within(h("rh", 0, 0, 2), 57, 76))
    # The chords that push, twice, and the top
    for a in (23, 48):
        s.add("violas", h("rh", a=a, b=a + 1))
        s.add("violins", [[*n[:3], "", 0.4, 0.5] for n in within(line(h("rh", a=a, b=a + 1), -1), 62, 79)])
        s.add("violins", [[*n[:3], "", 0.55, 0.45] for n in within(line(gathered(h("rh", a=a + 1, b=a + 3), 3), -1), 60, 76)])
        s.add("horn", [[*n[:3], "", 0.5, 0.45] for n in within(line(gathered(h("rh", a=a, b=a + 3), 3), 0, 1), 53, 67)])
        s.play("timpani_roll", "pp < [d3]:5.9 r:.1", a, level=0.5)
    # The people, in a murmur
    s.add("clarinet", h("rh", a=26, b=36, level=1.1) and line(h("rh", a=26, b=36, level=1.1), -1))
    s.add("horn", line([n for n in h("rh", a=26, b=36, level=0.9) if n[2] < 70], 0))
    s.add("cellos", within(h("lh", a=26, b=36, level=0.9), 36, 60))
    s.add("basses_pizz", within([n for n in h("lh", a=26, b=36, level=0.8) if n[0] % 3 < 0.01], 28, 41))
    # Two breaths of the winds at the end
    s.play("clarinet", legato("pp < (a4:3 > c5:3)' | r:6"), 54)
    for a in (10, 55, 56):
        s.add("violas", h("rh", a=a, b=a + 1))
    joined(s, "violas", "cellos", "basses")
    joined(s, "violins", most=3)
    gently(s, "violas", "cellos", "basses", "violins", "horn")
    s.trim |= {"violas": 0, "cellos": 0, "basses": -5, "violins": -4, "clarinet": -2, "horn": -4, "timpani_roll": -6, "basses_pizz": -3}
    s.dynamics([(0, 1), (22, 1), (24, 0.75), (26, 1), (47, 1), (49, 0.7), (51, 1), (57, 0.9)])
