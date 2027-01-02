"""The Saints, to Begin With: a parade goes down a street in New Orleans, and behind it a second one, of those who were only going to buy bread. This is
where one joins: at the back, with few notes and a good pair of shoes.

Who plays, and why. Piano: the bar on the corner. Short tuba and snare drum: whoever walks in front. Plucked violas: those who clap with two fingers.
Clarinet: one who cannot keep quiet between two phrases. Trombone: one who slides. Violins and horn: the balconies. Tambourine: everybody."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (52, 4)
WHY = "When the saints come round the corner again, whoever missed them the first time can join. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("piano", level=0.44)
    k.duo("tuba_short", "violas_pizz", 4, 20, 0.42)
    k.drum(4, 20, snare_tap="..x...x.")
    k.level(4, 20, 1.08)
    k.duo("piano basses_pizz", "piano", 20, 36, 0.42)
    k.p(
        "clarinet",
        "r:4 | r:1 p (g4:.5 b4 > d5:1.4) r:.6 | r:4 | r:1 p (d5:.5 b4 > g4:1.4) r:.6",
        20,
        level=0.26,
    )
    k.pad("trombone", 28, 36, level=0.28)
    k.drum(20, 36, snare_tap="..x...x.", hihat="x.x.x.x.")
    k.level(20, 36, 0.86)
    k.tutti(36, 52, 0.62, last=2)
    k.pad("trombone", 44, 51, "pp", "p", 0.28)
    k.drum(36, 50, snare_tap="..x...xx", tambourine="..o...o.")
    k.close("piano", 52, "C G D7 G", 0.42, roll=False)
    k.p("tuba_short", "p c3:1. r g2:1. r | g2:1. r d2:1. r | d3:1. r a2:1. r | pp g2:1. r:3", 52, level=0.36)
    k.done()
