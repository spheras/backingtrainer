"""A Little Bird Comes Flying: it lands on a shoe, which is not a usual place for a bird. It has a letter in its beak, from mother, and a kiss folded
inside so that it does not get wet.

Who plays, and why. Kalimba: the feet of the bird. Plucked cellos and violas: the child, who does not move so that it does not fly off. Glockenspiel:
the envelope. Clarinet: who reads it aloud. Violins and cellos: mother, who is far away. Piano, horn and plucked basses: home."""

from bt.small import Small

HALL = 1.7
LOUDNESS = -20
ROUND = (28, 4)
WHY = "The letter has to be answered, and the bird knows the way. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar")
    k.duo("cellos_pizz", "kalimba", 4, 12)
    k.level(4, 12, 1.15)
    k.p("glockenspiel", "r:3 | r:1 p (d6:.5 b5) r:1", 7, level=0.16)
    k.duo("cellos_pizz", "violas_pizz", 12, 20)
    k.duo("basses_pizz", "", 12, 20, 0.38)
    k.pad("violins", 12, 20)
    k.p("clarinet", "r:3 | r:3 | r:3 | pp < (g4:1 b4 > d5:.6) r:.4", 12, level=0.24)
    k.level(12, 20, 0.98)
    k.tutti(20, 28)
    k.close("guitar", 28, "C G D7 G")
    k.p("glockenspiel", "r:3 | r:1 p (d6:.5 b5) r:1", 28, level=0.14)
    k.done()
