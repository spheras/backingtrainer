"""This Old Man: he plays nick nack on a thumb, on a shoe, on a knee, on a door, and goes home rolling. There are ten of them, or there is one with a
great deal of free time. The dog gets a bone each time, so it has no complaints.

Who plays, and why. Xylophone and claves: the two bones that he plays with. Plucked cellos: his walk. Short bassoon: his cough. Violins and violas:
the neighbours, at their doors. Clarinet: the dog. Piano, horn and plucked basses: he goes rolling home."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (36, 4)
WHY = "After the old man number ten comes number one again, and he still has his bone. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("cellos_pizz", off="violas_pizz")
    k.p("xylophone", "r:2 p g5:.5 b5 g5:1 | r:4 | r:2 g5:.5 b5 d6:1 | r:4", 0, level=0.2)
    k.duo("cellos_pizz", "violas_pizz", 4, 12)
    k.drum(4, 12, claves="....x.x.")
    k.level(4, 12, 1.12)
    k.duo("bassoon_short", "violas_pizz", 12, 20, 0.4)
    k.duo("basses_pizz", "", 12, 20, 0.38)
    k.pad("violins", 12, 20)
    k.p("clarinet_short", "r:3 p d5:.5. d5.", 19, level=0.26)
    k.level(12, 20, 1)
    k.duo("guitar basses_pizz", "guitar", 20, 28, 0.4)
    k.pad("violins violas cellos", 20, 28)
    k.drum(20, 28, claves="x..x..x.")
    k.level(20, 28, 0.86)
    k.tutti(28, 36)
    k.drum(28, 35, claves="x..x..x.", tambourine="..o...o.")
    k.close("guitar", 36, "C G D7 G", roll=False)
    k.p("xylophone", "r:2 p g5:.5 b5 g5:1 | r:4 | r:2 f#5:.5 a5 d6:1 | r:4", 36, level=0.18)
    k.done()
