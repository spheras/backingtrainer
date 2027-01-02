"""Bobby Shafto: he has gone to sea with silver buckles at his knee, which is not practical on a boat. She has told the whole quay that he will come back
and marry her. The quay knows him and says nothing.

Who plays, and why. Guitar: the quay. Harmonica: the boat, far out. Plucked cellos and violas: silver buckles. Frame drum: the deck. Violins and
cellos: the tide. Piano, horn and plucked basses: he does come back, and everybody has to say sorry."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (29, 4)
WHY = "She looks at the sea every evening, and the tide goes round as well. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar")
    k.duo("guitar", "guitar", 4, 12)
    k.p("harmonica", "r:4 | pp < (c5:1 a4 > f4:1.4) r:.6", 6, level=0.18)
    k.level(4, 12, 1.15)
    k.duo("cellos_pizz", "violas_pizz", 12, 20)
    k.duo("basses_pizz", "", 12, 20, 0.38)
    k.pad("violins", 12, 20)
    k.drum(12, 20, frame_drum="x.o.x.o.")
    k.level(12, 20, 0.95)
    k.tutti(20, 29, last=2)
    k.drum(20, 27, frame_drum="x.o.x.oo", tambourine="..o...o.")
    k.close("guitar", 29, "Bb F C7 F")
    k.p("harmonica", "r:4 | pp < (c5:1 a4 > f4:1.4) r:.6", 29, level=0.16)
    k.done()
