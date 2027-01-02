"""Goodbye, Winter: parting hurts, says the song, and then it says that in this case it does not. The snowman is not taking it well. Somebody has already
left his hat on the fence so that he can find it in December.

Who plays, and why. Harp: what drips from the roofs. Plucked violas and cellos: the snowman, who gets thinner. Clarinet: the first blackbird, rather
hoarse. Violins: the light that stays a little longer. Sleigh bells: winter, putting its things away. Piano, horn and plucked basses: all the windows
open."""

from bt.small import Small

HALL = 1.8
LOUDNESS = -20
ROUND = (40, 4)
WHY = "Winter has said goodbye, and has come back for its scarf. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", wave=True)
    k.drum(0, 3, sleigh_bells="o.....")
    k.wave("harp", 4, 10, 0.4)
    k.duo("cellos_pizz", "harp", 10, 16, 0.42)
    k.level(4, 16, 1.12)
    k.duo("cellos_pizz", "violas_pizz", 16, 28)
    k.duo("basses_pizz", "", 16, 28, 0.38)
    k.pad("violins cellos", 16, 28)
    k.p("clarinet", "r:3 | pp < (d5:1 b4 > g4:.6) r:.4 | r:3 | pp < (d4:1 g4 > b4:.6) r:.4", 16, level=0.22)
    k.level(16, 28, 0.95)
    k.tutti(28, 40)
    k.close("harp", 40, "C G D7 G")
    k.drum(40, 43, sleigh_bells="o.....")
    k.done()
