"""Early in the Morning at Six: a small witch gets up, peels carrots, makes coffee, splits wood and cooks frogs' legs for noon. By eleven she has done
more than the rest of the village. Nobody runs as they do when she says that it is on the table.

Who plays, and why. Plucked cellos and violas: her slippers. Vibraphone: the clock, that strikes. Short bassoon: the cat, who supervises. Xylophone:
the knife and the carrots. Violins and cellos: steam. Frame drum: somebody chopping wood. Piano, horn and plucked basses: lunch!"""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (64, 4)
WHY = "Tomorrow at six she gets up again, and the carrots do not peel themselves. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("violas_pizz")
    k.p("vibraphone", "p g4:1 d5 | r:2 | g4:1 d5 | r:2", 0, level=0.18)
    k.duo("cellos_pizz", "violas_pizz", 4, 20)
    k.level(4, 20, 1.04)
    k.duo("cellos_pizz basses_pizz", "guitar", 20, 24, 0.44)
    k.pad("violins", 20, 24)
    k.level(20, 24, 0.95)
    k.duo("bassoon_short", "violas_pizz", 24, 40, 0.42)
    k.pad("cellos", 32, 40)
    k.drum(24, 40, frame_drum="x...")
    k.level(24, 40, 1.08)
    k.duo("guitar basses_pizz", "guitar", 40, 44, 0.44)
    k.pad("violins violas cellos", 40, 44, "pp", "p")
    k.level(40, 44, 0.78)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 44, 52, 0.42)
    k.p("xylophone", "r:1 p g5:.5 g5 | r:2 | r:1 f#5:.5 f#5 | r:2", 44, level=0.18)
    k.pad("violins", 52, 60)
    k.duo("cellos_pizz basses_pizz", "guitar", 52, 60, 0.42)
    k.drum(44, 60, frame_drum="x.o.")
    k.level(44, 60, 0.95)
    k.tutti(60, 64, 0.6)
    k.pad("horn", 60, 64, "pp", "p")
    k.drum(60, 63, frame_drum="x.oo", tambourine="..o.")
    k.close("violas_pizz", 64, "C G D7 G", 0.38, roll=False)
    k.p("vibraphone", "r:2 | p g4:1 d5 | r:2 | r:2", 64, level=0.14)
    k.done()
