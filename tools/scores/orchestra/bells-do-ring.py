"""Bells Do Ring: two bells in a school reader of 1886, a low one and a high one. The one who pulls the rope is small, and each time it goes up so do the
shoes.

Who plays, and why. Marimba: the wooden beam. Plucked cellos: the feet, when they touch the floor. Bells, real ones, when the tune is already known.
Violas and cellos: the air of the tower. Glockenspiel: a sparrow that has a nest there and is used to it. Piano and plucked basses: the whole town
looking up."""

from bt.small import Small

HALL = 1.9
LOUDNESS = -20
ROUND = (28, 4)
WHY = "The rope goes up again by itself, and there is always somebody hanging from it. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("marimba", level=0.36)
    k.duo("cellos_pizz", "marimba", 4, 12, 0.4)
    k.level(4, 12, 1.15)
    k.duo("cellos_pizz", "violas_pizz", 12, 20)
    k.pad("violas cellos", 12, 20)
    k.p("bells", "p g4:2 | r:2 | r:2 | r:2 | g4:2 | r:2 | r:2 | r:2", 12, level=0.14)
    k.p("glockenspiel", "r:1 p (d6:.25 b5) r:.5", 19, level=0.14)
    k.level(12, 20, 1)
    k.tutti(20, 28, 0.62)
    k.drum(20, 27, triangle="..o.")
    k.close("marimba", 28, "C G D7 G", 0.34, roll=False)
    k.p("bells", "r:2 | r:2 | r:2 | pp g4:2", 28, level=0.1)
    k.done()
