"""Twinkle, Twinkle, Little Star: somebody who should be in bed has both elbows on the window sill. Mozart heard this tune in Paris and wrote twelve
variations on it. The one at the window has not got that far, and does not need to.

Who plays, and why. Glockenspiel and vibraphone: the stars, the near ones and the far ones. Harp: the curtain. Plucked cellos: whoever walks down the
corridor to see if there is a light. Violas and violins: the night. Clarinet: a yawn that is not admitted. Piano, horn and plucked basses: the whole
sky."""

from bt.small import Small

HALL = 2.1
LOUDNESS = -20
ROUND = (25, 2)
WHY = "There are more stars, and one has to ask each of them the same thing. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", 2, wave=True)
    k.p("glockenspiel", "r:2 p d6:.5 g6 r:1 | r:4", 0, level=0.14)
    k.duo("cellos_pizz", "harp", 2, 6, 0.42)
    k.level(2, 6, 1.15)
    k.wave("harp", 6, 10, 0.4)
    k.pad("cellos violas", 6, 10)
    k.p("vibraphone", "r:4 | r:3 p d5:1 | r:4 | r:3 d5:1", 6, level=0.16)
    k.level(6, 10, 1)
    k.duo("cellos_pizz basses_pizz", "harp", 10, 14, 0.4)
    k.pad("violins violas", 10, 14)
    k.level(10, 14, 0.92)
    k.wave("harp", 14, 16, 0.42)
    k.p("clarinet", "pp < (d5:1 b4 > c5:1.6) r:.4 | pp < (b4:1 g4 > a4:1.6) r:.4", 14, level=0.26)
    k.level(14, 16, 1.02)
    k.duo("basses_pizz", "harp", 16, 20, 0.42)
    k.pad("violins violas cellos", 16, 20, "pp", "p")
    k.level(16, 20, 0.8)
    k.tutti(20, 25, 0.57)
    k.p("glockenspiel", "r:4 | r:2 p d6:.5 g6 r:1 | r:4 | r:2 b5:.5 d6 r:1", 20, level=0.13)
    k.close("harp", 25, "C G D7 G")
    k.p("glockenspiel", "r:4 | r:2 p d6:.5 g6 r:1", 25, level=0.1)
    k.done()
