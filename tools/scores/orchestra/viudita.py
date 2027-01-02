"""The Little Widow and the Count: she is nine, and a widow since this morning, when they shared out the parts. They want to marry her to the Count of
Cabra. She says that she would rather have the one who is holding her other hand.

Who plays, and why. Guitar: the square, with its fountain. Plucked violas and cellos: the ring, going round. Oboe: the widow, very dignified. Short
trumpet: the Count, who was not warned. Violins and cellos: the long skirts of somebody's mother. Tambourine, piano, horn and plucked basses: the
wedding."""

from bt.small import Small

HALL = 1.7
LOUDNESS = -20
ROUND = (52, 4)
WHY = "She has refused the Count, but another one will come forward: there are more children than counts. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar")
    k.duo("cellos_pizz", "guitar", 4, 20)
    k.p("oboe", "r:2 | pp < (b4:1 > g4:.6) r:.4", 11, level=0.22)
    k.level(4, 20, 1.12)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 20, 36, 0.4)
    k.pad("violins", 20, 36)
    k.pad("cellos", 28, 36)
    k.p("trumpet_short", "r:1 mp g4:.5. g4. | d5:1. r", 26, level=0.16)
    k.level(20, 36, 0.96)
    k.tutti(36, 52, 0.66)
    k.drum(36, 51, tambourine="..o.")
    k.close("guitar", 52, "C G D7 G")
    k.done()
