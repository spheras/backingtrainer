"""Fox, Give Back the Goose: it has been seen going through the hedge with something white under its arm. They shout at it that the hunter will come with
his gun; and then, more sensibly, that it could eat mice, which are its own size and nobody counts them.

Who plays, and why. Plucked violas and cellos: the fox, along the hedge. Short clarinet: the goose, offended. Horn: the hunter, who is still looking
for his boots. Violins: the whole yard, with brooms. Frame drum: the gate. Piano and plucked basses: the chase."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (46, 4)
WHY = "The fox has not given anything back, so one has to ask for it again. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("cellos_pizz", off="violas_pizz")
    k.duo("cellos_pizz", "violas_pizz", 4, 18)
    k.p("clarinet_short", "r:3 p f#4:.5. f#4. | r:4 | r:3 f#4:.5. f#4.", 7, level=0.26)
    k.level(4, 18, 1.15)
    k.duo("guitar basses_pizz", "guitar", 18, 32, 0.4)
    k.pad("violins", 18, 32)
    k.p("horn", "r:4 | pp < (d4:1.5 a3:.5 > d4:1.6) r:.4", 20, level=0.26)
    k.drum(18, 32, frame_drum="x...o.o.")
    k.level(18, 32, 0.94)
    k.tutti(32, 46, 0.62)
    k.drum(32, 45, frame_drum="x.o.x.oo", tambourine="..o...o.")
    k.close("guitar", 46, "G D A7 D", roll=False)
    k.p("clarinet_short", "r:4 | r:3 p f#4:.5. f#4.", 46, level=0.2)
    k.done()
