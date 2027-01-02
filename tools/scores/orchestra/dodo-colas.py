"""Go to Sleep, Colas: mother is upstairs making a cake, and father is downstairs making chocolate. The sister has been left in charge of rocking, and
she describes the smell of both things to a child who is supposed to be asleep.

Who plays, and why. Harp: the cradle. Cellos: the stairs, up and down. Vibraphone: spoons. Violas and violins: the warm air that comes from the
kitchen. Clarinet: the sister, when she yawns. Plucked basses, horn and piano: the cake, at last."""

from bt.small import Small

HALL = 2
LOUDNESS = -20
ROUND = (28, 4)
WHY = "He has said that he is asleep, and he has one eye open. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", wave=True)
    k.wave("harp", 4, 16, 0.4)
    k.pad("cellos", 8, 16)
    k.p("vibraphone", "r:3 | r:1.5 p (d5:.5 b4 g4) | r:3 | r:1.5 (d5:.5 b4 g4)", 4, level=0.16)
    k.level(4, 8, 1.15)
    k.level(8, 16, 1.02)
    k.duo("basses_pizz", "harp", 16, 24, 0.4)
    k.pad("violas violins cellos", 16, 24)
    k.p("clarinet", "r:3 | r:3 | r:3 | pp < (d4:1.5 > g4:1) r:.5", 16, level=0.22)
    k.level(16, 24, 0.84)
    k.tutti(24, 28, 0.66, off="harp")
    k.close("harp", 28, "C G D7 G")
    k.done()
