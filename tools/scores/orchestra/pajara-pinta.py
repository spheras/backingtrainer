"""The Painted Bird: she sits in the shade of a green lemon tree, picks the branch with her beak, and with the branch the flower. Underneath there is a
ring of children, and in the middle one who has to choose somebody, kneeling, and would rather be the bird.

Who plays, and why. Guitar: the courtyard with the lemon tree. Harp: the shade. Clarinet: the bird. Plucked violas and cellos: the ring. Violins and
cellos: the smell of lemon flowers. Tambourine, piano, horn and plucked basses: now everybody is in the middle."""

from bt.small import Small

HALL = 1.7
LOUDNESS = -20
ROUND = (36, 4)
WHY = "She picks another flower, and there is still somebody to ask when they will see each other. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar")
    k.duo("guitar", "guitar", 4, 12)
    k.p("clarinet", "r:3 | r:3 | r:1.5 pp < (b4:.5 d5 > g4:.4) r:.1", 9, level=0.22)
    k.level(4, 12, 1.12)
    k.duo("cellos_pizz", "harp", 12, 20, 0.4)
    k.pad("violins", 12, 20)
    k.level(12, 20, 1)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 20, 28, 0.42)
    k.pad("violins cellos", 20, 28)
    k.drum(20, 28, tambourine="..o..o")
    k.level(20, 28, 0.9)
    k.tutti(28, 36)
    k.drum(28, 35, tambourine="x.ox.o")
    k.close("guitar", 36, "C G D7 G")
    k.done()
