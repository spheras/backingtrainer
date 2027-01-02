"""One voice sings, and the orchestra says the same after it, so that nobody doubts. Mozart wrote it two months before he died, for a friend.

Who plays, and why: his own orchestra, note by note. Violins and violas: the quavers that rock under the tune, and the tune itself when the orchestra answers.
Cellos and basses: the bass. Two horns and a bassoon: in the answers, where he brings them in. The flute has the line of the clarinet, and that is why there is no
clarinet here."""

from bt.hands import Hands, besides, gathered, gently, line, moved, within
from bt.reband import joined

HALL = 2.3
LOUDNESS = -21


def write(s, p):
    h = Hands(p)
    for k in range(len(h.starts)):
        up, mid = h("rh", 0, k, k + 1), h("rh", 1, k, k + 1)
        if mid:
            s.add("violins", within(besides(p, line(up, -1)), 57, 84))
            s.add("violas", within(line(mid, 0, 1), 50, 72))
        elif up:
            s.add("violins", within(line([n for n in up if n[2] >= 57] or up, -1), 57, 84))
            s.add("violas", within(line(up, 0), 50, 72))
    lh = h("lh")
    s.add("cellos", within(line(lh, 0), 36, 62))
    for a, b in ((8, 16), (24, 30), (50, 57), (72, 80), (86, 98)):
        s.add("basses", within(moved([n for n in line(h("lh", a=a, b=b, level=0.8), 0) if n[0] % 1 < 0.01], -12), 28, 45))
    for a, b in ((8, 15), (24, 30), (72, 80)):
        s.add("bassoon", within(line(h("lh", a=a, b=b, level=0.9), -1), 43, 64))
        s.add("horn", [[*n[:3], "", 0.36, 0.33] for n in within(line(gathered(h("rh", 1, a, b), 1, h.end), 1), 55, 67)])
    joined(s, "bassoon", "horn", "basses")
    joined(s, "violins", "violas", "cellos", most=1)
    gently(s, "bassoon", "horn", "basses")
    s.trim |= {"violins": -1, "violas": -1, "cellos": 0, "basses": -6, "bassoon": -7, "horn": -9}
