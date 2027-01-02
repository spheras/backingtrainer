"""Frère Jacques: the friar is asleep, and it is his turn to ring for matins. The whole monastery is awake for that reason, standing around his bed in
their sandals, singing at him so as not to shout.

Who plays, and why. Bells: the ones that he should be ringing. Plucked cellos and violas: sandals. Clarinet: the second friar, who begins the same
tune two bars later and never catches up. Bassoon: he snores. Violins and horn: the sun, that has come up without waiting for him. Piano and plucked
basses: now he is awake."""

from bt.small import Small

HALL = 1.8
LOUDNESS = -20
ROUND = (23, 2)
WHY = "It is a round, and a round has no end: somebody has to decide it. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("violas_pizz", 2, 0.4)
    k.p("bells", "p g4:4", 0, level=0.12)
    k.duo("cellos_pizz", "violas_pizz", 2, 10)
    k.p("bassoon", "r:4 | r:4 | r:2 p < g3:1 > d3:.7 r:.3 | r:4 | r:2 p < g3:1 > d3:.7 r:.3", 2, level=0.24)
    k.level(2, 10, 1.15)
    k.duo("cellos_pizz", "violas_pizz", 10, 12)
    k.p("bells", "p g4:4", 10, level=0.12)
    k.level(10, 12, 1.1)
    k.duo("piano", "piano", 12, 22, 0.44)
    k.duo("basses_pizz", "", 12, 22, 0.42)
    k.pad("violins cellos", 12, 22)
    k.p(
        "clarinet",
        "p g4:1 a4 b4 g4 | g4 a4 b4 g4 | b4 c5 d5:2 | b4:1 c5 d5:1.7 r:.3 | d5:.5 e5 d5 c5 b4:1 g4 | d5:.5 e5 d5 c5 b4:1 g4 | g4:1 d4 g4:1.7 r:.3 | g4:1 d4 g4:1.7 r:.3",
        14,
        level=0.42,
    )
    k.level(12, 22, 0.78)
    k.p("piano", "mp [g2 d3 g3 b3]!:1. r [g2 d3 g3 b3]!:1. r", 22, level=0.46)
    k.level(22, 23, 0.74)
    k.p(
        "violas_pizz",
        "p [g3 c4 e4]:1. r:1 [g3 c4 e4]:1. r | [g3 b3 d4]:1. r:1 [g3 b3 d4]:1. r | > [f#3 a3 c4]:1. r:1 [f#3 a3 c4]:1. r | pp [g3 b3 d4]:1. r:3",
        23,
        level=0.38,
    )
    k.p(
        "cellos_pizz",
        "p c3:1. r g2:1. r | g2:1. r d3:1. r | > d3:1. r a2:1. r | pp g2:1. r:3",
        23,
        level=0.42,
    )
    k.p("bells", "r:4 | r:4 | r:4 | pp g4:4", 23, level=0.1)
    k.level(23, 27, 1.1)
    k.done()
