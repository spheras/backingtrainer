"""Pirolito: a pirolito is a lollipop, and it beats, it beats. Two children face to face, palms together, then crossed, then nobody knows. Whoever likes
me is she, and whoever likes her is me; it has been explained many times and it is still not clear.

Who plays, and why. Claps: hands. Guitar: a step at the door of a house in Porto. Marimba: the sweet against the teeth. Plucked cellos and violas:
knees. Clarinet: the other one, who laughs. Violins, piano, horn and plucked basses: the whole street clapping."""

from bt.small import Small

HALL = 1.5
LOUDNESS = -20
ROUND = (52, 4)
WHY = "It is clapped faster each time, and whoever makes a mistake pays with a sweet. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar")
    k.duo("guitar", "guitar", 4, 20)
    k.p("clarinet", "r:3 | r:3 | r:3 | r:1.5 pp < (f#4:.5 > a4:.6) r:.4", 4, level=0.22)
    k.drum(4, 20, clap="...x..")
    k.level(4, 20, 1.1)
    k.duo("cellos_pizz basses_pizz", "marimba", 20, 36, 0.4)
    k.pad("violins", 20, 36)
    k.pad("cellos", 28, 36)
    k.drum(20, 36, clap="...x.x")
    k.level(20, 36, 0.94)
    k.tutti(36, 52, 0.64)
    k.drum(36, 51, clap="...x.x", tambourine="..o..o")
    k.close("guitar", 52, "C G D7 G")
    k.done()
