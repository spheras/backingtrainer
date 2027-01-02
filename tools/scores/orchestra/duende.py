"""A Goblin Dances in Our House: he shakes, he leaps and he throws his little sack over his shoulder. It happens in the kitchen, at night, among the
chairs. In the morning there is a spoon where there should not be a spoon.

Who plays, and why. Short bassoon: the goblin, who weighs more than he thinks. Xylophone: spoons. Plucked violas and cellos: tiptoes. Clarinet, with
short notes: he laughs. Violins: the curtains. Frame drum: a pan. Piano, horn and plucked basses: now the chairs dance too."""

from bt.small import Small

HALL = 1.5
LOUDNESS = -20
ROUND = (52, 4)
WHY = "He still has the little sack, and nobody knows what is in it. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("cellos_pizz", off="violas_pizz")
    k.duo("bassoon_short", "violas_pizz", 4, 20, 0.42)
    k.p("xylophone", "r:1 p d6:.25 b5 g5:.5", 11, level=0.18)
    k.p("xylophone", "r:1 p d6:.25 b5 g5:.5", 15, level=0.18)
    k.level(4, 20, 1.15)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 20, 36, 0.4)
    k.pad("violins", 20, 36)
    k.p("clarinet_short", "r:1 p d5:.25 d5 b4:.5", 27, level=0.24)
    k.p("clarinet_short", "r:1 p d5:.25 d5 b4:.5", 31, level=0.24)
    k.drum(20, 36, frame_drum="x.o.")
    k.level(20, 36, 0.95)
    k.tutti(36, 52)
    k.drum(36, 51, frame_drum="x.oo", tambourine="..o.")
    k.close("violas_pizz", 52, "C G D7 G", 0.36, roll=False, bass=False)
    k.p(
        "bassoon_short",
        "p c3:.5. r g2:.5. r | g2:.5. r d3:.5. r | > d3:.5. r a2:.5. r | pp g2:.5. r:1.5",
        52,
        level=0.36,
    )
    k.p("xylophone", "r:2 | r:1 p d6:.25 b5 g5:.5", 52, level=0.14)
    k.done()
