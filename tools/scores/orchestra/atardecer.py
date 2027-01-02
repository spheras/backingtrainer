"""How Lovely Is the Evening: the work is done, the boots are by the door, and across the valley a bell says so. Somebody answers it humming. Nobody has
to do anything else today, and it is hard to believe.

Who plays, and why. Guitar: the bench by the door. Bells: the village across the valley. Cellos and violas: the hills, that turn blue. Clarinet: who
hums. Violins: swallows, the last ones. Horn, piano and plucked basses: everybody at table."""

from bt.small import Small

HALL = 2.1
LOUDNESS = -20
ROUND = (52, 4)
WHY = "It is a round for three, and the bells ring every evening. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar", wave=True)
    k.wave("guitar", 4, 16, 0.42)
    k.p("bells", "p f4:3 | r:3 | r:3 | r:3", 16, level=0.12)
    k.duo("guitar", "guitar", 16, 20, 0.4)
    k.pad("cellos", 12, 20)
    k.level(4, 20, 1.1)
    k.duo("cellos_pizz", "guitar", 20, 36, 0.4)
    k.pad("violas", 20, 36)
    k.pad("violins", 28, 36)
    k.p("clarinet", "pp < (a4:2 f4:1 | > c4:2.4) r:.6 | r:3 | r:3", 32, level=0.22)
    k.level(20, 28, 1)
    k.level(28, 36, 0.92)
    k.tutti(36, 52, 0.66)
    k.p("bells", "pp f4:3 | r:3 | r:3 | r:3", 48, level=0.12)
    k.close("guitar", 52, "Bb F C7 F")
    k.done()
