"""Come to the Grove: on the other side of the field some children are singing under the trees. First one hears only that they are there; then what they
say; and then they have gone on, and the trees are still there.

Who plays, and why. Harp: the leaves. Cellos, held: the wood, before it has people. Clarinet: the first one who sees them. Plucked strings: shoes on
the grass. Glockenspiel: the sun between the branches. Violins, piano and horn: when they are all here."""

from bt.small import Small

HALL = 1.8
LOUDNESS = -20
ROUND = (28, 4)
WHY = "They come near and go away again, and so does the song. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", wave=True)
    k.wave("harp", 4, 12, 0.4)
    k.level(4, 12, 1.12)
    k.duo("cellos_pizz", "violas_pizz", 12, 20)
    k.pad("cellos", 12, 20)
    k.p("clarinet", "r:3 | pp < (f#4:1 a4 > d4:.6) r:.4 | r:3 | pp < (g4:1 d4 > g4:.6) r:.4", 12, level=0.24)
    k.level(12, 20, 1)
    k.tutti(20, 28, 0.66, off="harp")
    k.p("glockenspiel", "r:1 p (b5:.5 d6) r:1 | r:3 | r:3 | r:1 (d6:.5 b5) r:1", 20, level=0.14)
    k.close("harp", 28, "C G D7 G")
    k.done()
