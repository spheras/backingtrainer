"""Little Snowflake: it has a white skirt and comes from a very long way up, alone. It has all the time in the world to choose, and it chooses a window,
because there is somebody behind it with their nose against the glass.

Who plays, and why. Harp: how it falls. Glockenspiel: the flakes that touch something. Vibraphone: the glass. Cellos and violas: the cloud. Clarinet:
the breath on the window. Violins, piano, horn and plucked basses: in the morning everything is white."""

from bt.small import Small

HALL = 2.1
LOUDNESS = -20
ROUND = (28, 4)
WHY = "It is still snowing, and no two flakes are the same one. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", wave=True)
    k.p("glockenspiel", "r:1 p (a5:.5 d6) r:1 | r:3 | r:1 (d6:.5 a5) r:1", 0, level=0.14)
    k.wave("harp", 4, 12, 0.4)
    k.level(4, 12, 1.12)
    k.duo("cellos_pizz", "vibraphone", 12, 20, 0.4)
    k.pad("cellos violas", 12, 20)
    k.p("clarinet", "r:3 | r:3 | r:3 | pp < (a4:1.5 > d5:.9) r:.6", 12, level=0.22)
    k.level(12, 20, 1)
    k.tutti(20, 28, 0.68, off="harp")
    k.p("glockenspiel", "r:1 p (a5:.5 d6) r:1 | r:3 | r:3 | r:1 (d6:.5 a5) r:1", 20, level=0.12)
    k.close("harp", 28, "G D A7 D")
    k.p("glockenspiel", "r:3 | r:1 p (a5:.5 d6) r:1", 28, level=0.1)
    k.done()
