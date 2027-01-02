"""Let Us Dance the Capucine: there is no bread at home. At the neighbour's there is, but it is not for us. It was sung in Paris by people who were
hungry, and children kept it because at the end one is allowed to fall on the floor.

Who plays, and why. Guitar: the courtyard. Plucked violas and cellos: clogs. Marimba: an empty larder. Violins: the smell of the neighbour's bread.
Clarinet: the neighbour. Tambourine, piano, horn and plucked basses: everybody hand in hand, and down."""

from bt.small import Small

HALL = 1.5
LOUDNESS = -20
ROUND = (28, 4)
WHY = "At the word “you” everybody falls down, and then one has to get up. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar")
    k.duo("guitar", "guitar", 4, 12)
    k.level(4, 12, 1.15)
    k.duo("cellos_pizz", "marimba", 12, 20, 0.4)
    k.pad("violins", 12, 20)
    k.p("clarinet", "r:1 p (d5:.5 > b4:.4) r:.1 | r:2 | r:2 | r:2 | r:1 (b4:.5 > d5:.4) r:.1", 15, level=0.22)
    k.level(12, 20, 1.02)
    k.tutti(20, 28)
    k.drum(20, 27, tambourine="..o.", claves="x.x.")
    k.close("guitar", 28, "C G D7 G")
    k.done()
