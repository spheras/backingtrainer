"""Für Elise, its first page: the piano alone, with the left hand of Beethoven, and the strings that come closer little by little, as somebody who opens the door not to miss it.

Who plays, and why. Piano: it is a piece for piano, and its left hand is half of it. Cellos, violas and violins with long notes: they are what a pedal does, chords that
stay in the air, and here they can grow. Nobody else: it is a secret."""

from bt.band import legato

HALL = 1.8
LOUDNESS = -21
ROUND = (41, 2)
WHY = "It is the theme of a rondo, that in the work comes back twice more. The last bar, with its chord, is for the last time only."
CODA = "ours"

A, E, C, G = ("a2:.25 e3 a3 r:.75", "e2:.25 e3 g#3 r:.75", "c3:.25 g3 c4 r:.75", "g2:.25 g3 b3 r:.75")
HUSH = "r:1.5"


def write(s, _):
    p = s.play
    bars = " | ".join
    for at in (1, 9, 21, 33):
        p("piano", "p " + bars([HUSH, A, E, A, HUSH, A, E, A]), at, level=0.5)
    for at in (17, 29):
        p("piano", "mp " + bars([C, G, A, "e2:.25 e3 e4 r:.75"]), at, level=0.52)
    p("cellos", legato("ppp < e3:1.5 | pp d3 | > c3 | b2:1.2 r:.3"), 17)
    for at in (22, 26, 34):
        p("violas", legato("ppp < c4:1.5 | > b3 | a3:1 r:.5"), at)
        p("cellos", legato("ppp < e3:1.5 | > e3 | c3:1 r:.5"), at)
    p("violins", legato("ppp < c5:1.5 | p b4 | > a4 | g#4:1.2 r:.3"), 29)
    p("violas", legato("ppp < e4:1.5 | p d4 | > c4 | b3:1.2 r:.3"), 29)
    p("cellos", legato("ppp < g3:1.5 | p g3 | > e3 | e3:1.2 r:.3"), 29)
    p("violas", legato("ppp < c4:1.5 | > b3 | c4:1 r:.5"), 38)
    p("cellos", legato("ppp < e3:1.5 | > e3 | a2:1 r:.5"), 38)

    # 41: the last time
    p("piano", "p [a2 e3 a3 c4]!:1.5", 41, level=0.44)
    p("cellos", "ppp > a2:1.3 r:.2", 41)
    p("violas", "ppp > c4:1.3 r:.2", 41)
    s.trim |= {"violins": -5, "violas": -3, "cellos": -2}
    s.dynamics([(0, 1.15), (16, 1.15), (17, 0.85), (20, 0.85), (21, 1.1), (28, 1.1), (29, 0.8), (32, 0.8), (33, 1.15), (42, 1.15)])  # fmt: skip
