"""Glory, Glory, Hallelujah: it began around a camp fire, with one verse, and when they reached the next town it had twelve. Soldiers have sung it, and
hikers, and those who wash the dishes. It always sounds as if there were more people than there are.

Who plays, and why. Guitar: the camp fire. Snare drum, with its edge: boots. Plucked cellos and basses: the road. Harmonica: one who walks behind,
thinking. Trombone and horn: the hill, and those who sing on the other side. Violins and piano: the whole column, in the sun."""

from bt.small import Small

HALL = 1.9
LOUDNESS = -20
ROUND = (52, 4)
WHY = "It is a song for walking, and nobody stops in the middle of the road. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar")
    k.duo("guitar", "guitar", 4, 20)
    k.duo("cellos_pizz", "", 12, 20, 0.38)
    k.p("harmonica", "r:3 | pp < (e5:1.5 > g5:1) r:.5 | r:3 | pp < (e5:1.5 > c5:1) r:.5", 8, level=0.15)
    k.level(4, 20, 1.08)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 20, 36, 0.42)
    k.pad("trombone", 20, 28, level=0.28)
    k.pad("violins violas", 28, 36)
    k.drum(20, 36, snare_tap="x..x.x")
    k.level(20, 36, 0.92)
    k.tutti(36, 52, 0.62)
    k.pad("trombone", 44, 51, "pp", "p", 0.28)
    k.drum(36, 51, snare_tap="x.xx.x", tambourine="..o..o")
    k.close("guitar", 52, "F C G7 C")
    k.done()
