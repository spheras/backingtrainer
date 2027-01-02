"""Matarile: two rows of children, and one comes forward to ask for something that nobody has ever understood. Where are the keys? At the bottom of the
sea. Who will go for them? All the rest of the game is to decide that.

Who plays, and why. Guitar: the row that asks. Marimba: the row that answers. Plucked basses and cellos: three steps forward and three back. Claves:
hands. Violins and cellos: the bottom of the sea. Short trumpet: the one who is chosen. Piano and horn: both rows at once."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (19, 2)
WHY = "There is always somebody else who has not had a turn, and somebody in front to answer. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar", 2)
    k.duo("guitar", "guitar", 2, 6)
    k.level(2, 6, 1.15)
    k.duo("cellos_pizz", "marimba", 6, 10, 0.4)
    k.drum(6, 10, claves="x..x..x.")
    k.level(6, 10, 1.08)
    k.duo("guitar basses_pizz", "guitar", 10, 14, 0.4)
    k.pad("violins cellos", 10, 14)
    k.drum(10, 14, claves="x..x..x.")
    k.p("trumpet_short", "r:4 | r:4 | r:4 | r:3 mp d5:.5. d5.", 10, level=0.18)
    k.level(10, 14, 0.9)
    k.tutti(14, 19, last=2)
    k.drum(14, 17, claves="x..x..x.", tambourine="..o...o.")
    k.close("marimba", 19, "C G D7 G", 0.34, roll=False, bass=False)
    k.p("cellos_pizz", "p c3:1. r:3 | g2:1. r:3 | d3:1. r:3 | pp g2:1. r:3", 19, level=0.4)
    k.done()
