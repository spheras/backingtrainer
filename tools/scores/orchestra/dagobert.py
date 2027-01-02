"""Good King Dagobert: his breeches are on inside out. The great Saint Eligius, who is a goldsmith, a bishop and very tactful, tells him so. True, says
the king, I will put them on the right way; and the whole court looks at the ceiling.

Who plays, and why. Short trumpet and horn: a hunt, that was the plan for today. Bassoon, with short notes: the king. Oboe: Saint Eligius.
Harpsichord: the court, looking at the ceiling. Plucked strings: pages, running with a mirror. Violins, timpani, piano and plucked basses: the king
sets out."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (52, 4)
WHY = "By the time they have put his breeches right, he has put his shirt on inside out. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harpsichord", level=0.4)
    k.p("trumpet_short", "mp g4:1. g4:.5. d5:1. r:.5", 0, level=0.16)
    k.duo("bassoon_short", "violas_pizz", 4, 20, 0.42)
    k.p("oboe", "r:3 | r:3 | r:3 | r:1.5 pp < (c5:.5 > d5:.6) r:.4", 4, level=0.22)
    k.level(4, 20, 1.1)
    k.duo("harpsichord basses_pizz", "harpsichord", 20, 36, 0.4)
    k.pad("violins cellos", 20, 36)
    k.level(20, 36, 0.92)
    k.tutti(36, 52, 0.64)
    k.p("trumpet_short", "r:1.5 mp d5:1. d5:.5.", 39, level=0.16)
    k.p("timpani", "r:3 | r:1.5 mp d3:.5 d3 d3 | r:3 | r:1.5 d3:.5 d3 d3", 44, level=0.26)
    k.drum(36, 51, tambourine="..o..o")
    k.close("harpsichord", 52, "C G D7 G", 0.38, roll=False)
    k.p("trumpet_short", "r:3 | p g4:1. g4:.5. d5:1. r:.5", 52, level=0.12)
    k.done()
