"""Rice Pudding: I want to get married, says the one in the middle, who is seven, to a young lady who knows how to sew, how to embroider and how to put
the needle in its place. The young ladies of the ring are thinking about it, and have some questions.

Who plays, and why. Guitar: the patio. Marimba: cinnamon. Plucked cellos and violas: the ring. Clarinet: the one in the middle. Violins and cellos:
the door that opens to go and play. Maracas, that here are a shaker, piano, horn and plucked basses: the wedding."""

from bt.small import Small

HALL = 1.7
LOUDNESS = -20
ROUND = (52, 4)
WHY = "There is always somebody left in the middle of the ring, and somebody to marry. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar")
    k.duo("guitar", "guitar", 4, 20)
    k.p("clarinet", "r:3 | pp < (d5:1 b4 > g4:.6) r:.4", 12, level=0.22)
    k.level(4, 20, 1.12)
    k.duo("cellos_pizz basses_pizz", "marimba", 20, 36, 0.4)
    k.pad("violins", 20, 36)
    k.pad("cellos", 28, 36)
    k.drum(20, 36, shaker="x.xxx.")
    k.level(20, 36, 0.95)
    k.tutti(36, 52, 0.64)
    k.drum(36, 51, shaker="x.xxx.", tambourine="..o.o.")
    k.close("guitar", 52, "C G D7 G")
    k.done()
