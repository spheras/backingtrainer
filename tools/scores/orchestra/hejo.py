"""Hey Ho, Hitch Up the Cart: the sky over the hill is the colour of a plum. There is a field of wheat to bring in, two horses who have already
understood and a cousin who is asleep somewhere in the hay.

Who plays, and why. Plucked cellos and basses: hooves. Timpani: it, behind the hill. Frame drum: the wheels on the stones. Trombone and horn: those
who shout from one field to another. Violas that tremble: the wheat before the wind. Violins and piano: the first drops."""

from bt.small import Small

HALL = 1.9
LOUDNESS = -20
ROUND = (28, 4)
WHY = "It is a round, and the storm goes round as well. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("cellos_pizz", off="violas_pizz")
    k.p("timpani_roll", "ppp < a2:4 | pp > a2:3.5 r:.5", 0, level=0.2)
    k.duo("cellos_pizz", "violas_pizz", 4, 12, 0.44)
    k.drum(4, 12, frame_drum="x...x...")
    k.level(4, 12, 1.12)
    k.duo("cellos_pizz basses_pizz", "guitar", 12, 20, 0.42)
    k.p(
        "violas_tremolo",
        "ppp < c4:2 b3 | pp > c4:2 b3:1.6 r:.4 | ppp < c4:2 b3 | pp > c4:2 b3:1.6 r:.4",
        12,
        level=0.2,
    )
    k.pad("trombone", 16, 20, level=0.28)
    k.pad("violins", 16, 20)
    k.drum(12, 20, frame_drum="x.o.x.oo")
    k.level(12, 20, 0.95)
    k.tutti(20, 28, 0.6)
    k.pad("horn", 20, 28, "pp", "p")
    k.p(
        "timpani",
        "mp a2:1. r g2:1. r | a2:1. r e3:1. r | a2:1. r g2:1. r | a2:1. r e3:1. r | a2:1. r:3 | a2:1. r e3:1. r | a2:1. r g2:1. r | a2:1. r:3",
        20,
        level=0.3,
    )
    k.drum(20, 27, frame_drum="x.oox.oo", tambourine="..o...o.")
    k.close("violas_pizz", 28, "Dm Am E7 Am", 0.36, roll=False, bass=False)
    k.p(
        "cellos_pizz", "p d3:1. r a2:1. r | a2:1. r e3:1. r | > e3:1. r b2:1. r | pp a2:1. r:3", 28, level=0.4
    )
    k.p("timpani_roll", "ppp < a2:4 | pp > a2:3.5 r:.5", 28, level=0.16)
    k.done()
