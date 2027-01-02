"""Bim, Bam, Bells: in a tower in Holland the bell-ringer does not like eggs. He says so with all the bells he has, every hour, and the whole village
knows by now what to cook for him.

Who plays, and why. Vibraphone: the bells, from far away. Plucked violas and cellos: the stairs of the tower. Short bassoon: the bell-ringer. Violins
and cellos: the sky, flat and enormous. Cowbell: the pan. Piano, horn and plucked basses: bacon."""

from bt.small import Small

HALL = 1.9
LOUDNESS = -20
ROUND = (29, 4)
WHY = "The bell-ringer is still waiting for his bacon, and until it comes he rings. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("vibraphone", level=0.34)
    k.duo("cellos_pizz", "vibraphone", 4, 12, 0.4)
    k.level(4, 12, 1.12)
    k.duo("bassoon_short", "violas_pizz", 12, 20, 0.4)
    k.duo("basses_pizz", "", 12, 20, 0.36)
    k.pad("violins", 12, 20)
    k.drum(12, 20, cowbell="...o..")
    k.level(12, 20, 0.98)
    k.tutti(20, 29, last=2)
    k.drum(20, 27, tambourine="..o..o")
    k.close("vibraphone", 29, "C G D7 G", 0.32)
    k.done()
