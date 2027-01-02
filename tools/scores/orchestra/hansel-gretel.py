"""Hansel and Gretel: they left crumbs so as not to get lost, which is a good idea in a forest without birds. At the end of the path there is a house
that can be eaten, and the one who opens the door is very, very kind.

Who plays, and why. Plucked cellos and violas: two pairs of small feet. Bassoon, with short notes: the broom behind the door. Harpsichord: sugar
windows. Cellos: the forest. Clarinet: a bird that is still hungry. Violins, horn, piano and plucked basses: they run home with their pockets full."""

from bt.small import Small

HALL = 1.8
LOUDNESS = -20
ROUND = (36, 4)
WHY = "The birds ate the crumbs, and they come to the same house again. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("cellos_pizz", off="violas_pizz")
    k.duo("cellos_pizz", "violas_pizz", 4, 12)
    k.level(4, 12, 1.15)
    k.duo("bassoon_short", "violas_pizz", 12, 20, 0.4)
    k.pad("cellos", 12, 20)
    k.p(
        "clarinet",
        "r:2 p (c5:.5 a4 > c5:.6) r:.4 | r:4 | r:4 | r:2 p (c5:.5 a4 > f4:.6) r:.4",
        12,
        level=0.24,
    )
    k.level(12, 20, 1.05)
    k.duo("harpsichord", "harpsichord", 20, 28, 0.4)
    k.duo("basses_pizz", "", 20, 28, 0.38)
    k.pad("violins violas", 20, 28)
    k.level(20, 28, 0.92)
    k.tutti(28, 36)
    k.drum(28, 35, tambourine="..o...o.")
    k.close("harpsichord", 36, "Bb F C7 F", 0.38)
    k.done()
