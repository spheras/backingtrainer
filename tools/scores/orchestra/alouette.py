"""Alouette: a skylark, very gentle, and a song that promises to pluck it from head to tail. Those who sang it were paddling a canoe across half of
Canada, and needed something long with everybody answering. The skylark is high up, and it is not afraid at all.

Who plays, and why. Guitar: the camp, the night before. Plucked cellos and violas: the paddles. Clarinet: the skylark. Log drum: the side of the
canoe. Violins and cellos: the lake. Trombone: whoever answers from the back. Piano, horn and plucked basses: everybody paddling."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (44, 4)
WHY = "The skylark still has its wings, and the song has not got to them. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar")
    k.duo("guitar", "guitar", 4, 17)
    k.p("clarinet", "r:3 pp < (d5:.5 > b4:.4) r:.1", 7, level=0.22)
    k.level(4, 17, 1.02)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 17, 30, 0.42)
    k.pad("violins", 17, 30)
    k.pad("trombone", 23, 26, level=0.28)
    k.drum(17, 30, log_low="x...x...", log_high="..x...x.")
    k.level(17, 30, 0.95)
    k.tutti(30, 44, 0.64, last=2)
    k.pad("trombone", 36, 39, "pp", "p", 0.28)
    k.drum(30, 42, log_low="x...x...", tambourine="..o...o.")
    k.close("guitar", 44, "C G D7 G", roll=False)
    k.p("clarinet", "r:4 | r:3 pp < (d5:.5 > g4:.4) r:.1", 44, level=0.12)
    k.done()
