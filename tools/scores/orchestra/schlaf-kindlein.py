"""Sleep, Little Child: father minds the sheep, and mother shakes a little tree until a dream falls from it. It falls straight into the cradle. Dreams in
those days were about the size of a cherry.

Who plays, and why. Folk harp: the little tree. Cowbell, very softly: the sheep. Cellos and violas: father's cloak. Vibraphone: the dream that falls.
Oboe: mother. Violins, plucked basses and horn: the valley, with all its windows dark."""

from bt.small import Small

HALL = 2
LOUDNESS = -20
ROUND = (24, 4)
WHY = "Another sheep goes by, and one has to begin to count again. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("folk_harp", wave=True)
    k.wave("folk_harp", 4, 14, 0.42)
    k.p("vibraphone", "r:1 p (d5:.5 b4) | r:2 | r:2 | r:2 | r:2 | r:1 (d5:.5 b4)", 8, level=0.16)
    k.drum(4, 14, cowbell="o...|....")
    k.pad("cellos", 8, 14)
    k.level(4, 14, 1.1)
    k.duo("basses_pizz", "folk_harp", 14, 23, 0.4)
    k.pad("violins violas cellos", 14, 24, "pp", "p")
    k.pad("horn", 18, 24)
    k.p("folk_harp", "p [g2 d3 g3 b3]!:1.6 r:.4", 23, level=0.4)
    k.p("oboe", "r:2 | r:2 | r:2 | pp < (d4:1 > g4:.6) r:.4", 14, level=0.24)
    k.level(14, 24, 0.8)
    k.close("folk_harp", 24, "C G D7 G")
    k.done()
