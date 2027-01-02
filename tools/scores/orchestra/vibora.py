"""The Viper: two make a bridge with their arms, and the others go through it in a line, holding on to somebody's shirt. Those in front run a lot, and
those behind will stay. Everybody knows it, and everybody wants to be last.

Who plays, and why. Shaker: the viper, in the grass. Guitar: the school yard. Plucked cellos and violas: the line, that runs. Clarinet: the one in
front. Violins: the shirts, stretched. Claves, piano, horn and plucked basses: the bridge comes down."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (29, 4)
WHY = "The bridge has caught one, and the rest of the line wants to pass. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar")
    k.drum(0, 4, shaker="x.xx")
    k.duo("guitar", "guitar", 4, 12)
    k.drum(4, 12, shaker="x.xx")
    k.level(4, 12, 1.12)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 12, 20, 0.42)
    k.pad("violins", 12, 20)
    k.p("clarinet", "r:1 pp < (g4:.5 > e5:.4) r:.1", 15, level=0.22)
    k.drum(12, 20, shaker="x.xx", claves="x..x")
    k.level(12, 20, 0.98)
    k.tutti(20, 29, last=2)
    k.drum(20, 27, claves="x..x", tambourine="..o.")
    k.close("guitar", 29, "F C G7 C")
    k.done()
