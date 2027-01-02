"""The Cuckoo and the Donkey: in the month of May they argue about which of them sings better. One has two notes and the other has one, and that one is
long. They ask the whole wood to judge; the wood says that it has things to do.

Who plays, and why. Clarinet, with short notes: the cuckoo. Bassoon: the donkey, who is convinced. Plucked cellos and violas: the public, on tiptoe.
Guitar: a branch to sit on. Violins: May. Piano, horn and plucked basses: both at once, which is what nobody wanted."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (40, 4)
WHY = "Nobody has won yet, and both of them are ready to sing it again. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar")
    k.p("clarinet_short", "r:4 | r:2 p c5:.5. a4:.5. r:1", 0, level=0.26)
    k.duo("cellos_pizz", "violas_pizz", 4, 16)
    k.p("clarinet_short", "r:3 p d5:.5. bb4. | r:4 | r:4 | r:4", 9, level=0.24)
    k.p("bassoon", "r:4 | r:3 p < a3:.5 > f3:.4 r:.1", 10, level=0.3)
    k.level(4, 16, 1.12)
    k.duo("guitar basses_pizz", "guitar", 16, 28, 0.4)
    k.pad("violins", 16, 28)
    k.p("bassoon", "r:3 p < c4:.5 > f3:.4 r:.1 | r:4 | r:4 | r:4 | r:3 < c4:.5 > f3:.4 r:.1", 19, level=0.3)
    k.level(16, 28, 0.94)
    k.tutti(28, 40)
    k.drum(28, 39, tambourine="..o...o.")
    k.close("guitar", 40, "Bb F C7 F")
    k.p("clarinet_short", "r:4 | r:2 p c5:.5. a4:.5. r:1 | r:4 | r:4", 40, level=0.22)
    k.p("bassoon_short", "r:4 | r:4 | r:4 | r:3 p f2:.5. r:.5", 40, level=0.3)
    k.done()
