"""The Boatman: on getting into the boat he told me that pretty girls do not pay. I am not pretty, says she, nor do I want to be: take your money. It is
sung with a skipping rope, and the rope does not care who wins.

Who plays, and why. Harp: the river. Plucked cellos and violas: the oars. Clarinet: the boatman, who tries his luck. Oboe: she, who answers. Violins
and cellos: the other bank. Claves: the rope. Piano, horn and plucked basses: everybody in, and it does not sink."""

from bt.small import Small

HALL = 1.7
LOUDNESS = -20
ROUND = (52, 4)
WHY = "There is somebody else on the other bank who wants to cross. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", wave=True)
    k.wave("harp", 4, 20, 0.4)
    k.p("clarinet", "r:1 pp < (g4:.5 > c5:.4) r:.1", 11, level=0.22)
    k.level(4, 20, 1.12)
    k.duo("cellos_pizz", "violas_pizz", 20, 36, 0.42)
    k.duo("basses_pizz", "", 20, 36, 0.36)
    k.pad("violins", 20, 36)
    k.pad("cellos", 28, 36)
    k.p("oboe", "r:1 pp < (c5:.5 > g4:.4) r:.1", 27, level=0.22)
    k.level(20, 36, 0.96)
    k.tutti(36, 52, 0.6)
    k.drum(36, 51, claves="x...")
    k.close("harp", 52, "F C G7 C")
    k.done()
