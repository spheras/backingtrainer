"""Au clair de la lune: Pierrot is in bed and will not open. The neighbour has no pen, no candle and no fire, and is standing in the moonlight in a
nightshirt asking politely for all of them.

Who plays, and why. Harp: the moon, that is the only one who lends anything. Plucked cellos: bare feet on the stone. Oboe: the neighbour at the door.
Bassoon: Pierrot, from under the blankets. Violins and violas: the light on the roofs. Piano, horn and plucked basses: a door that opens at last."""

from bt.small import Small

HALL = 2
LOUDNESS = -20
ROUND = (29, 2)
WHY = "His candle went out, and he still has not written the letter. He will knock at another door. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", 2, wave=True)
    k.duo("cellos_pizz", "harp", 2, 6)
    k.level(2, 6, 1.15)
    k.duo("cellos_pizz", "harp", 6, 10)
    k.pad("violas", 6, 10)
    k.level(6, 10, 1.02)
    k.wave("harp", 10, 14, 0.38)
    k.pad("violins cellos", 10, 14)
    k.p("bassoon", "r:4 | r:2 p < (a3:1 > c4:.6) r:.4 | r:4 | p < (d3:1 f#3 > a3:1.4) r:.6", 10, level=0.3)
    k.level(10, 14, 0.95)
    k.duo("cellos_pizz basses_pizz", "harp", 14, 18, 0.4)
    k.pad("violins violas", 14, 18)
    k.level(14, 18, 0.9)
    k.wave("harp", 18, 20, 0.42)
    k.p("oboe", "pp < (b4:1 a4 > g4:1.6) r:.4 | pp < (f#4:1 g4 > a4:1.6) r:.4", 18, level=0.3)
    k.level(18, 20, 1.05)
    k.duo("basses_pizz", "harp", 20, 24, 0.42)
    k.pad("violins violas cellos", 20, 24, "pp", "p")
    k.level(20, 24, 0.78)
    k.tutti(24, 29, 0.6)
    k.close("harp", 29, "C G D7 G")
    k.done()
