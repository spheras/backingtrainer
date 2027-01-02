"""Elgar was about to give up, and a friend talked to him for a whole evening of Beethoven's slow movements. This is that evening: it begins in a whisper and ends
with everybody on their feet.

Who plays, and why: the orchestra of the variation. Strings alone at first, each voice in its place; clarinet and bassoon in the middle, where he leaves them alone;
then horns, trombones, tuba and a roll of the timpani that grows for six bars. The flute has the line of the first violins."""

from bt.hands import Hands, besides, gently, line, moved, within
from bt.reband import joined

HALL = 2.9
LOUDNESS = -22


def write(s, p):
    h = Hands(p)
    for a, b in ((0, 20), (24, 44)):
        up, low = h("rh", a=a, b=b), h("lh", a=a, b=b)
        s.add("violins", within(besides(p, line(up, -1)), 57, 82))
        s.add("violas", within(line(up, 0), 53, 74))
        s.add("cellos", within(line(low, -1), 38, 62))
        s.add("basses", within(moved(line(low, 0), 0), 28, 46))
    s.add("clarinet", within(line(h("rh", a=20, b=24, level=1.5), -1, -2), 55, 79))
    s.add("bassoon", within(line(h("lh", a=20, b=24, level=1.5), -1), 41, 64))
    s.add("violas", [[*n[:3], "", 0.2, 0.2] for n in within(line(h("rh", a=20, b=24), 0), 53, 70)])
    s.add("horn", within(line(h("rh", a=28, b=44, level=0.9), 1), 53, 68))
    s.add("clarinet", within(besides(p, line(h("rh", a=28, b=44, level=0.8), -1)), 62, 82))
    s.add("trombone", within(line(h("lh", a=34, b=42, level=0.85), -1), 41, 63))
    s.add("tuba", within(line(h("lh", a=34, b=42, level=0.85), 0), 31, 50))
    s.play("timpani_roll", "ppp < bb2:3 | bb2:3 | mp bb2:3 | bb2:2.9 r:.1", 34)
    s.play("timpani_roll", "mf bb2:3 | bb2:2.9 r:.1 | f eb3:3 | > bb2:3 | pp eb3:2.9 r:.1", 38)
    joined(s, "violins", "violas", "cellos", "basses", "horn", "trombone", "tuba", "clarinet", "bassoon", most=6)
    gently(s, "violins", "violas", "cellos", "basses", "horn", "clarinet", "trombone", "tuba", "bassoon")
    s.trim |= {
        "violins": -1, "violas": 0, "cellos": 0, "basses": -4, "clarinet": -6, "bassoon": -5, "horn": -5, "trombone": -6, "tuba": -7, "timpani_roll": -6,
    }  # fmt: skip
    s.dynamics([(0, 1), (28, 0.9), (34, 0.75), (39, 0.62), (41, 0.8), (44, 1)])
