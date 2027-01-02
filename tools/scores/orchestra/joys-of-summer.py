"""The Joys of Summer: no school. There is a river, half a watermelon and a dog that has just been in the river and wants everybody to know. The quavers
go two by two because nobody is in a hurry.

Who plays, and why. Guitar: the grass. Vibraphone: the sun on the water. Plucked cellos: bare feet. Clarinet: the dog. Violins and cellos: the heat.
Glockenspiel: the seeds of the watermelon. Piano, horn and plucked basses: everybody into the water."""

from bt.small import Small

HALL = 1.8
LOUDNESS = -20
ROUND = (29, 4)
WHY = "Summer is long, and there is still one afternoon left. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar", wave=True)
    k.duo("guitar", "guitar", 4, 12)
    k.p("vibraphone", "r:1 p (d5:.5 b4) | r:2 | r:2 | r:2 | r:1 (b4:.5 d5)", 7, level=0.14)
    k.level(4, 12, 1.12)
    k.duo("cellos_pizz", "guitar", 12, 20, 0.4)
    k.pad("violins cellos", 12, 20)
    k.p("clarinet", "r:1 pp < (d5:.5 > f#4:.4) r:.1", 15, level=0.22)
    k.level(12, 20, 0.98)
    k.tutti(20, 29, 0.68, last=2)
    k.p("glockenspiel", "r:1 p (d6:.25 b5) r:.5", 23, level=0.12)
    k.close("guitar", 29, "C G D7 G")
    k.done()
