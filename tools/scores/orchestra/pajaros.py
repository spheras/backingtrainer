"""All the Birds Are Here Again: blackbirds, thrushes, finches and starlings. They have crossed a sea and two deserts, and they are all speaking at the
same time about a branch that somebody else has taken.

Who plays, and why. Harp: the branch. Clarinet and oboe: two who argue about it. Plucked strings: those who look for worms. Glockenspiel: dew. Violins
and cellos: the warm air that brought them. Piano, horn and plucked basses: April."""

from bt.small import Small

HALL = 1.8
LOUDNESS = -20
ROUND = (41, 4)
WHY = "They come back every year, and nobody has ever had to send for them. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", wave=True)
    k.duo("cellos_pizz", "harp", 4, 16, 0.42)
    k.p("clarinet", "r:2 p (a4:1 > d5:.6) r:.4 | r:4 | r:4 | r:4 | r:2 (a4:1 > e5:.6) r:.4", 7, level=0.24)
    k.level(4, 16, 1.12)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 16, 28, 0.4)
    k.pad("violins", 16, 28)
    k.p("oboe", "r:2 p (f#5:1 > d5:.6) r:.4", 19, level=0.22)
    k.p("clarinet", "r:2 p (a4:1 > e5:.6) r:.4", 23, level=0.22)
    k.level(16, 28, 0.96)
    k.tutti(28, 41, last=2)
    k.p("glockenspiel", "r:3 p a5:.5 d6", 31, level=0.13)
    k.close("harp", 41, "G D A7 D")
    k.p("clarinet", "r:4 | r:2 pp (a4:1 > d5:.6) r:.4", 41, level=0.18)
    k.done()
