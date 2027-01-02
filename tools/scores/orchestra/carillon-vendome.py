"""The Bells of Vendôme: the prince has been left with Orléans, Beaugency, Notre-Dame de Cléry and Vendôme. That is all. The bells say it in order, six
hundred years later, and it still sounds as if somebody had forgotten something on a table.

Who plays, and why. Bells: the four towns. Harp: the wind in the tower. Plucked cellos: the ropes. Oboe: a page who counts on his fingers. Cellos,
violas and horn: the river. Violins, piano and plucked basses: all the towers together, and then it seems that he has a kingdom."""

from bt.small import Small

HALL = 2.1
LOUDNESS = -20
ROUND = (64, 4)
WHY = "It is a round of bells, and the prince counts his towns again in case there is one more. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", wave=True)
    k.p("bells", "p g4:2 | r:2 | d4:2 | r:2", 0, level=0.13)
    k.duo("cellos_pizz", "harp", 4, 24, 0.4)
    k.pad("cellos", 12, 24)
    k.level(4, 12, 1.05)
    k.level(12, 24, 1)
    k.duo("cellos_pizz basses_pizz", "harp", 24, 44, 0.4)
    k.pad("violas violins", 24, 44)
    k.p("oboe", "r:2 | pp < (d5:1 > b4:.6) r:.4 | r:2 | pp < (b4:1 > d4:.6) r:.4", 28, level=0.24)
    k.p("bells", "p d5:2 | r:2 | d5:2 | r:2 | d5:2 | r:2 | d5:2 | r:2", 36, level=0.12)
    k.level(24, 44, 0.88)
    k.tutti(44, 64, 0.66, off="harp")
    k.p("bells", "p d5:2 | r:2 | d5:2 | r:2 | d5:2 | r:2 | d5:2 | r:2", 56, level=0.14)
    k.close("harp", 64, "C G D7 G")
    k.p("bells", "r:2 | r:2 | r:2 | pp g4:2", 64, level=0.1)
    k.done()
