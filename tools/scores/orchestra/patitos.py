"""All My Little Ducks: heads in the water, tails in the air. From the bank one sees five tails and nobody at all. They call that swimming lessons.

Who plays, and why. Short bassoon: mother, in front. Plucked violas and cellos: feet, under the water, where nobody sees how fast they go. Kalimba:
bubbles. Clarinet: the last one, who calls. Violins: the surface of the lake. Piano, horn and plucked basses: everybody out, and they shake
themselves."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (20, 4)
WHY = "There is always one left behind, and they all go back for it. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("cellos_pizz", off="violas_pizz")
    k.duo("bassoon_short", "violas_pizz", 4, 9, 0.42)
    k.p("kalimba", "r:3 p c5:.5. f5.", 8, level=0.22)
    k.level(4, 9, 1.15)
    k.duo("cellos_pizz basses_pizz", "kalimba", 9, 14, 0.4)
    k.pad("violins", 9, 14)
    k.p("clarinet", "r:4 | r:3 pp < (a4:.5 > c5:.4) r:.1 | r:4 | r:4", 10, level=0.24)
    k.level(9, 14, 1)
    k.tutti(14, 20, 0.66, last=2)
    k.close("kalimba", 20, "Bb F C7 F", 0.34, bass=False)
    k.p(
        "bassoon_short",
        "p bb2:1. r f2:1. r | f2:1. r c3:1. r | > c3:1. r g2:1. r | pp f2:1. r:3",
        20,
        level=0.32,
    )
    k.done()
