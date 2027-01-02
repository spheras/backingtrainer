"""The Cat on the Roof: it goes along the tiles one at a time, and it has never been in a hurry. Below there is a window with a light, a smell of fish
and somebody who calls it by a name that is not its own.

Who plays, and why. Plucked violas and cellos: the paws. Clarinet: the cat, when it gives an opinion. Vibraphone: the moon on the tiles. Violins and
cellos: the chimneys, warm. Guitar: the window with a light. Piano, horn and plucked basses: the whole city, from above."""

from bt.small import Small

HALL = 1.8
LOUDNESS = -21
ROUND = (37, 4)
WHY = "A cat that has walked round a roof walks round it again, because something may have changed. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("cellos_pizz", off="violas_pizz")
    k.duo("cellos_pizz", "violas_pizz", 4, 12)
    k.level(4, 12, 1.15)
    k.duo("cellos_pizz", "vibraphone", 12, 20, 0.4)
    k.pad("violas", 12, 20)
    k.p("clarinet", "r:3 | r:3 | r:3 | pp < (b4:1 d5 > g4:.6) r:.4", 12, level=0.24)
    k.level(12, 20, 1.02)
    k.duo("guitar basses_pizz", "guitar", 20, 28, 0.4)
    k.pad("violins cellos", 20, 28)
    k.level(20, 28, 0.9)
    k.tutti(28, 36, 0.66)
    k.p("piano", "mp [a2 e3 a3 c4]!:1. r:2", 36, level=0.46)
    k.level(36, 37, 0.66)
    k.close("vibraphone", 37, "Dm Am E7 Am", 0.32)
    k.done()
