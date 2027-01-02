"""Little Hans: he has a stick, a hat and the whole world. In the second verse he looks back and sees somebody at the door who is not waving. The third
verse is the way home, and it is much shorter than the way out.

Who plays, and why. Plucked cellos and violas: the stick and the shoes. Kalimba: what he has in his pocket. Clarinet: a bird that goes along for a
while. Violins and cellos: mother, at the door. Oboe: he remembers. Piano, horn and plucked basses: soup."""

from bt.small import Small

HALL = 1.7
LOUDNESS = -20
ROUND = (52, 4)
WHY = "He comes home, eats something, and sets off again. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("cellos_pizz", off="kalimba")
    k.duo("cellos_pizz", "kalimba", 4, 20, 0.4)
    k.p("clarinet", "r:1 p (a4:.5 > f4:.4) r:.1", 11, level=0.24)
    k.level(4, 20, 1.12)
    k.duo("cellos_pizz", "violas_pizz", 20, 36)
    k.pad("violins", 20, 28)
    k.pad("violins cellos", 28, 36)
    k.p("oboe", "pp < (e4:1 > g4:.6) r:.4 | r:2 | pp < (c5:1 > f4:.6) r:.4", 28, level=0.22)
    k.level(20, 36, 1)
    k.tutti(36, 52, 0.66)
    k.close("kalimba", 52, "Bb F C7 F", 0.34)
    k.done()
