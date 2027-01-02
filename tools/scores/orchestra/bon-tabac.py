"""In My Box There Is Something Good: he takes the box out, opens it, lets everybody see that it is full, and closes it. You will have none of it. He
does that every evening after supper, and his cousins have begun to come only for the soup.

Who plays, and why. Short bassoon: him. Harpsichord: the box, with its lid. Plucked violas and cellos: cousins who come nearer. Oboe: an aunt who has
an opinion. Violins: the whole table, leaning forward. Tambourine, piano, horn and plucked basses: he sneezes, and everybody is glad."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (40, 4)
WHY = "He still has not given any to anybody, and he enjoys saying it. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harpsichord", level=0.4)
    k.duo("bassoon_short", "violas_pizz", 4, 16, 0.42)
    k.p("oboe", "r:4 | r:2 pp < (d4:1 > f#4:.7) r:.3", 8, level=0.22)
    k.level(4, 16, 1.12)
    k.duo("harpsichord basses_pizz", "harpsichord", 16, 28, 0.4)
    k.pad("violins cellos", 16, 28)
    k.level(16, 28, 0.92)
    k.tutti(28, 40)
    k.drum(28, 39, tambourine="..o...o.")
    k.close("harpsichord", 40, "C G D7 G", 0.38, roll=False)
    k.p(
        "bassoon_short",
        "p c3:1. r g2:1. r | g2:1. r d3:1. r | > d3:1. r a2:1. r | pp g2:1. r:3",
        40,
        level=0.32,
    )
    k.done()
