"""A walk in a garden in Mannheim, with a flute that somebody paid for and the composer did not even like.

Who plays, and why: the orchestra of the work. Violins and violas: the little waves that the reduction gives to the right hand, and the tune of the entrance and of
the answers, when the flute is silent. Cellos and basses: the bass in octaves. Oboe: with the violins in those answers, as Mozart's two oboes. Horn: one held note in the
middle of them."""

from bt.hands import besides, gently, line, moments, steady, within
from bt.reband import joined

HALL = 2.1
LOUDNESS = -21


def write(s, p):
    first = p.notes_of()
    # The trills of the print, written out note by note: here they are one note that stays
    first = [[q, 0.5, *n[2:]] if (n := x) and (q := x[0]) % 1 == 0.5 and x[1] < 0.1 else x for x in first]
    first = [n for n in first if n[1] >= 0.1]
    up, low = [n for n in first if n[2] > 56], [n for n in first if n[2] <= 56]
    tutti = [(0, 2), (20, 24), (32, 36), (54, 56), (74, 78), (86, 91), (92, 94)]
    loud = lambda n: any(a * 2 - 1e-6 <= n[0] < b * 2 - 1e-6 for a, b in tutti)  # noqa: E731
    top = besides(p, line(up, -1))
    s.add("violins", within(top, 57, 82), 0.42)
    s.add("violas", steady(within(line([x for v in moments(up) if len(v) > 1 for x in v], 0), 53, 72), 0.24), 0.4)
    s.add("cellos", within(line(low, -1), 38, 58), 0.45)
    s.add("basses", within([n for n in line(low, 0) if n[0] % 1 < 0.01], 28, 45), 0.35)
    s.add("oboe", within([n for n in top if loud(n) and n[1] >= 0.2], 64, 81), 0.3)
    for k in (1, 23, 55, 77, 93):
        s.play("horn", "pp < (g3:1 > c4:.9) r:.1" if k != 23 else "pp < (d4:1 > d4:.9) r:.1", k, level=0.3)
    for k in (33, 87):
        s.play("horn", "pp < (c4:2 | c4:2 | > g3:1.9) r:.1", k, level=0.3)
    joined(s, "cellos", "basses", most=4)
    joined(s, "violins", "violas", most=2)
    gently(s, "violins", "violas", "cellos", "basses", "oboe")
    s.dynamics([(0, 0.9), (4, 0.85), (16, 0.9), (20, 1), (24, 0.9), (32, 0.95), (36, 0.9), (54, 1), (56, 0.9), (60, 0.8), (64, 0.85), (74, 1), (78, 0.9), (86, 0.95), (91, 0.85), (98, 0.75)])
    s.trim |= {"violins": -1, "violas": -1, "cellos": 0, "basses": -4, "oboe": -7, "horn": -8}
