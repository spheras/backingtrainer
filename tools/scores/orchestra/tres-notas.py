"""Three Notes and a Train: it is made of three chairs, and the engine driver has already been told that dinner is ready. It stops at every station. At
each one somebody gets on who has to be told not to put their shoes on the seat.

Who plays, and why. Snare drum, very softly, and shaker: the wheels. Plucked cellos and violas: the sleepers, one after another. Harmonica: the
whistle. Marimba: the barriers that come down. Violins and cellos: fields that go by. Piano, horn and plucked basses: full steam."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (23, 2)
WHY = "The train goes round the table, because there is no more track. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("violas_pizz", 2)
    k.p("harmonica", "r:2 pp < [g4 b4 d5]:1.6 r:.4", 0, level=0.18)
    k.duo("cellos_pizz", "violas_pizz", 2, 10)
    k.drum(2, 10, shaker="x.xxx.xx")
    k.level(2, 10, 1.1)
    k.duo("cellos_pizz basses_pizz", "marimba", 10, 14, 0.4)
    k.pad("violins cellos", 10, 14)
    k.drum(10, 14, shaker="x.xxx.xx", snare_tap="o.ooo.oo")
    k.level(10, 14, 0.94)
    k.tutti(14, 23, 0.66)
    k.drum(14, 22, shaker="x.xxx.xx", snare_tap="o.ooo.oo")
    k.p("harmonica", "r:2 pp < [g4 b4 d5]:1.6 r:.4", 17, level=0.2)
    k.close("violas_pizz", 23, "C G D7 G", 0.36, roll=False, bass=False)
    k.p(
        "cellos_pizz", "p c3:1. r g2:1. r | g2:1. r d3:1. r | > d3:1. r a2:1. r | pp g2:1. r:3", 23, level=0.4
    )
    k.p("harmonica", "r:4 | r:4 | r:4 | r:2 pp > [g4 b4 d5]:1.6 r:.4", 23, level=0.07)
    k.done()
