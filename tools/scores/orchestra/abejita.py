"""Buzz, Buzz, Little Bee: somebody has told her that she will do nobody any harm if nobody does any to her. She goes round the garden, visits each
flower for exactly two bars and wipes her feet.

Who plays, and why. Violas that tremble: the bee, and very softly. Plucked violins and cellos: the flowers, that bend a little when she lands.
Kalimba: dew. Clarinet, with short notes: the gardener, who steps aside. Violins: the morning. Piano and plucked basses: the whole garden."""

from bt.small import Small

HALL = 1.5
LOUDNESS = -20
ROUND = (40, 4)
WHY = "A bee does not know how to finish, and there is another flower. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("kalimba", level=0.36)
    k.p("violas_tremolo", "ppp < g3:2 | pp g3:2 | > g3:2 | f#3:1.5 r:.5", 0, level=0.07)
    k.duo("cellos_pizz", "kalimba", 4, 16, 0.4)
    k.level(4, 16, 1.12)
    k.duo("cellos_pizz", "violins_pizz", 16, 28)
    k.p(
        "violas_tremolo",
        "ppp < b3:2 | pp b3:2 | c4:2 | > b3:1.5 r:.5 | ppp < b3:2 | pp c4:2 | b3:2 | > c4:1.5 r:.5",
        16,
        level=0.18,
    )
    k.p("clarinet_short", "r:1 p d4:.5. r | r:1 g4:.5. r | r:2 | r:2", 24, level=0.26)
    k.duo("basses_pizz", "", 20, 28, 0.36)
    k.level(16, 28, 1)
    k.tutti(28, 40, 0.62, horn=False)
    k.drum(28, 39, triangle="..o.")
    k.close("kalimba", 40, "C G D7 G", 0.34)
    k.p("violas_tremolo", "ppp < c4:2 | pp > b3:1.5 r:.5", 40, level=0.08)
    k.done()
