"""Old MacDonald: he had a farm, and on that farm he had everything, and all of it awake. He has given up sleeping. He sits on the fence with a guitar,
and for each animal that speaks he adds a verse.

Who plays, and why. Guitar: him, on the fence. Plucked basses: the barn. Short bassoon: the pig. Clarinet, with short notes: the ducks. Cowbell: the
cow, of course. Hi-hat and snare drum: hens. Violins: the dog, running round all the others. Piano, horn and short trumpet: everybody at once."""

from bt.small import Small

HALL = 1.5
LOUDNESS = -20
ROUND = (35, 2)
WHY = "There is always one more animal, and nobody has said the hen yet. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar", 2)
    k.duo("guitar", "guitar", 2, 10)
    k.duo("basses_pizz", "", 2, 10, 0.38)
    k.level(2, 10, 1.05)
    k.duo("bassoon_short", "violas_pizz", 10, 14, 0.42)
    k.p("clarinet_short", "r:3 p d5:.5. d5. | r:4 | r:4 | r:4", 11, level=0.26)
    k.drum(10, 14, cowbell="x...x...")
    k.level(10, 14, 1.1)
    k.duo("guitar basses_pizz", "guitar", 14, 26, 0.42)
    k.pad("violins", 18, 26)
    k.drum(14, 26, hihat="x.x.x.x.", snare_tap="..x...x.")
    k.level(14, 26, 0.9)
    k.duo("bassoon_short basses_pizz", "violas_pizz", 26, 30, 0.42)
    k.p("clarinet_short", "r:3 p d5:.5. d5. | r:4 | r:4 | r:4", 27, level=0.26)
    k.p("trumpet_short", "r:4 | r:4 | r:3 mp g4:.5. g4. | r:4", 26, level=0.16)
    k.drum(26, 30, cowbell="x...x...", hihat="x.x.x.x.")
    k.level(26, 30, 0.95)
    k.tutti(30, 35, 0.62)
    k.drum(30, 34, hihat="x.x.x.x.", snare_tap="..x...xx", tambourine="..o...o.")
    k.close("guitar", 35, "C G D7 G", roll=False)
    k.p(
        "basses_pizz",
        "p c3:1. r g2:1. r | g2:1. r d2:1. r | > d2:1. r a2:1. r | pp g2:1. r:3",
        35,
        level=0.36,
    )
    k.done()
