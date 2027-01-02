"""Cuckoo, Calls from the Woods: it is hidden, and it says so. Everybody in the village runs to the window, because whoever hears the first one with
money in the pocket will have it there all year.

Who plays, and why. Clarinet: another cuckoo, that answers with the same two notes. Plucked strings: those who go into the wood without stepping on a
branch. Guitar: the bench in the sun. Violins and cellos: the snow that melts. Glockenspiel: coins in the pocket. Piano, horn and plucked basses:
spring."""

from bt.small import Small

HALL = 1.8
LOUDNESS = -20
ROUND = (40, 4)
WHY = "The cuckoo does not know that it has already said it. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar")
    k.p("clarinet", "r:3 | p d5:1. b4:1. r | r:3", 0, level=0.24)
    k.duo("cellos_pizz", "violas_pizz", 4, 16)
    k.level(4, 16, 1.15)
    k.duo("guitar", "guitar", 16, 28)
    k.duo("basses_pizz", "", 16, 28, 0.38)
    k.pad("violins cellos", 16, 28)
    k.p("clarinet", "r:2 p b4:1. | r:3 | r:3 | p d5:1. b4:1. r", 20, level=0.22)
    k.level(16, 28, 0.95)
    k.tutti(28, 40)
    k.p("glockenspiel", "p (d6:.5 b5) r:2 | r:3 | r:3 | r:3", 39, level=0.13)
    k.close("guitar", 40, "C G D7 G")
    k.p("clarinet", "r:3 | r:3 | r:3 | pp d5:1. b4:1. r", 40, level=0.18)
    k.done()
