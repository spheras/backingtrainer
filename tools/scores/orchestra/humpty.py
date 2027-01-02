"""Humpty Dumpty: he sat on a wall, and nobody had told him that he was an egg. They sent for the king's horses, which was kind but is not what one does
with an egg. The king's men have glue as far as the elbows.

Who plays, and why. Short bassoon: him, on the wall. Plucked cellos and violas: his legs, that do not reach the ground. Short trumpet and snare drum:
the king's men. Claves: the king's horses. Oboe: whoever said that it was a bad idea. Violins, piano, horn and plucked basses: he shines, put together
again, until somebody breathes."""

from bt.small import Small

HALL = 1.7
LOUDNESS = -21
ROUND = (29, 4)
WHY = "All the king's horses and all the king's men are going to try it once more. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("cellos_pizz", off="violas_pizz")
    k.duo("bassoon_short", "violas_pizz", 4, 12, 0.42)
    k.p("oboe", "r:3 | r:3 | r:3 | r:1.5 pp < (a4:.5 > c#5:.6) r:.4", 4, level=0.22)
    k.level(4, 12, 1.12)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 12, 20, 0.42)
    k.pad("violins", 12, 20)
    k.p("trumpet_short", "r:1.5 mp d5:.5. d5. d5.", 13, level=0.15)
    k.drum(12, 20, claves="x.xx.x")
    k.level(12, 20, 0.98)
    k.tutti(20, 29, 0.66, last=2)
    k.drum(20, 27, snare_tap="x.xx.x", claves="x.xx.x")
    k.close("violas_pizz", 29, "G D A7 D", 0.36, roll=False, bass=False)
    k.p(
        "bassoon_short",
        "p g2:1. r:.5 d3:1. r:.5 | d3:1. r:.5 a2:1. r:.5 | > a2:1. r:.5 e3:1. r:.5 | pp d3:1. r:2",
        29,
        level=0.32,
    )
    k.done()
