"""She'll Be Coming 'Round the Mountain: the whole village has been on the road since dawn. She is bringing six white horses, nobody knows who she is,
and they have already killed the old red rooster for her. The mountain has a great many bends.

Who plays, and why. Strumstick and guitar: those who wait, sitting on a fence. Plucked basses: the cart. Claves: twelve pairs of hooves. Harmonica:
dust on the horizon. Violins: the village fiddler, and two cousins. Snare drum, piano and horn: here she comes."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (52, 4)
WHY = "She has not arrived yet, and there are still chickens and dumplings. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("strumstick", level=0.36)
    k.duo("basses_pizz", "strumstick", 4, 20, 0.42)
    k.p("harmonica", "r:4 | pp < (e5:2 > c5:1.6) r:.4", 6, level=0.15)
    k.level(4, 20, 1.1)
    k.duo("guitar basses_pizz", "guitar", 20, 36, 0.42)
    k.pad("violins", 20, 36)
    k.pad("cellos", 28, 36)
    k.drum(20, 36, claves="x.x.x.x.", snare_tap="..x...x.")
    k.level(20, 36, 0.9)
    k.tutti(36, 52, 0.62, last=2)
    k.drum(36, 50, claves="x.x.x.x.", snare_tap="..x...xx", tambourine="..o...o.")
    k.close("guitar", 52, "F C G7 C", roll=False)
    k.p("harmonica", "r:4 | pp < (e5:2 > c5:1.6) r:.4", 52, level=0.13)
    k.done()
