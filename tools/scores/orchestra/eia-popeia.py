"""Hush-a-bye, Says the Cat: there is no milk in the house, so they have decided to milk the cat. The cat has heard it. If there is no cat, the song
says, the mouse; and the mouse has gone to live with the neighbours.

Who plays, and why. Harp: the cradle. Plucked violas: the cat, along the wall. Kalimba: the mouse, packing. Cellos and violins: the blanket. Bassoon:
whoever goes for the bucket. Plucked basses and horn: the night."""

from bt.small import Small

HALL = 2
LOUDNESS = -20
ROUND = (36, 4)
WHY = "There is still no milk, and the cat has hidden. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", wave=True)
    k.wave("harp", 4, 20, 0.4)
    k.level(4, 12, 1.12)
    k.pad("cellos", 12, 20)
    k.level(12, 20, 1.02)
    k.duo("cellos_pizz", "violas_pizz", 20, 28, 0.4)
    k.p(
        "kalimba",
        "p g4:.5. b4. d5. | r:1.5 | r:1.5 | r:1.5 | g4:.5. b4. d5. | r:1.5 | r:1.5 | r:1.5",
        20,
        level=0.24,
    )
    k.pad("violins", 20, 28)
    k.level(20, 28, 0.98)
    k.wave("harp", 28, 35, 0.4)
    k.duo("basses_pizz", "", 28, 36, 0.4)
    k.pad("violins violas cellos", 28, 36, "pp", "p")
    k.pad("horn", 28, 36)
    k.p("harp", "p [g2 d3 g3 b3]!:1.3 r:.2", 35, level=0.4)
    k.level(28, 36, 0.78)
    k.close("harp", 36, "C G D7 G")
    k.done()
