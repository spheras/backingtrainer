"""It's Raining, Shepherdess: he lends her his cottage, his mother, his sister and his supper, all in one verse. The sheep, who nobody has asked, are
already inside. He was a poet and wrote it for the theatre; the rain stayed on for its own account.

Who plays, and why. Plucked violins and violas: drops. Harp: the eaves. Timpani, very softly: the thunder, still on the other side of the river.
Cowbell: the one in front. Oboe: the shepherd. Cellos and violins: wet wool. Piano, horn and plucked basses: the fire, lit."""

from bt.small import Small

HALL = 1.9
LOUDNESS = -20
ROUND = (52, 4)
WHY = "It is still raining, and the sheep have not finished coming in. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", wave=True)
    k.duo("cellos_pizz", "violins_pizz", 4, 20, 0.42)
    k.drum(4, 12, cowbell="o.....|......")
    k.p("timpani_roll", "ppp < d3:1.5 > d3:1 r:.5", 11, level=0.16)
    k.level(4, 20, 1.12)
    k.duo("cellos_pizz basses_pizz", "harp", 20, 36, 0.4)
    k.pad("violas", 20, 36)
    k.pad("violins", 28, 36)
    k.p("oboe", "r:3 | r:3 | r:3 | pp < (d5:1.5 > g4:1) r:.5", 20, level=0.22)
    k.level(20, 36, 0.92)
    k.tutti(36, 52, 0.6)
    k.close("harp", 52, "C G D7 G")
    k.p("violins_pizz", "r:3 | r:1.5 p d5:.5. b4. g4.", 52, level=0.24)
    k.done()
