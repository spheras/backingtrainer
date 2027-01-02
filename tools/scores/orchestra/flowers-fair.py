"""Flowers Fair, Fountains Flow: a garden for somebody who knows three notes. There is a flower for each one and a fountain in the middle that says all
of them at once.

Who plays, and why. Harp: the fountain. Plucked cellos: the path. Violas and violins: the flowers, that open without noise. Vibraphone: drops. Oboe: a
lady with a parasol. Plucked basses, horn and piano: the whole garden, seen from the terrace."""

from bt.small import Small

HALL = 2
LOUDNESS = -20
ROUND = (36, 4)
WHY = "Water that falls comes back, and that is what a fountain is for. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", wave=True)
    k.wave("harp", 4, 12, 0.4)
    k.level(4, 12, 1.12)
    k.duo("cellos_pizz", "harp", 12, 20, 0.4)
    k.pad("violas", 12, 20)
    k.p("vibraphone", "r:1 p d5:1 | r:2 | r:2 | r:1 g5:1", 16, level=0.16)
    k.level(12, 20, 1.02)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 20, 28, 0.4)
    k.pad("violins", 20, 28)
    k.p("oboe", "r:2 | pp < (d5:1 > b4:.6) r:.4 | r:2 | pp < (b4:1 > d4:.6) r:.4", 24, level=0.24)
    k.level(20, 28, 0.95)
    k.tutti(28, 36, 0.68, off="harp")
    k.close("harp", 36, "C G D7 G")
    k.done()
