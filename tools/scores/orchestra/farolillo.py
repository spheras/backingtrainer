"""I Walk with My Lantern: it is November, and it is dark at five. There is a whole street of small lights at the height of a knee. Each one is looking
after a candle inside a paper moon, and they walk as if carrying soup.

Who plays, and why. Glockenspiel: the candles. Harp: the lanterns, that swing. Plucked cellos: boots, with care. Clarinet: whoever goes in front.
Cellos and violas: the night. Violins: the stars, that are up there and answer. Piano, horn and plucked basses: the whole street, and the way home."""

from bt.small import Small

HALL = 1.9
LOUDNESS = -20
ROUND = (52, 4)
WHY = "There is another street, and the candle is still alight. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", wave=True)
    k.p("glockenspiel", "r:1.5 p (d6:.5 b5) r | r:3 | r:1.5 (b5:.5 d6) r", 0, level=0.13)
    k.duo("cellos_pizz", "harp", 4, 20, 0.42)
    k.p("clarinet", "r:3 | r:3 | r:3 | r:1.5 pp < (d4:.5 > g4:.6) r:.4", 8, level=0.22)
    k.level(4, 20, 1.12)
    k.duo("cellos_pizz basses_pizz", "harp", 20, 36, 0.4)
    k.pad("violas", 20, 36)
    k.pad("violins", 28, 36)
    k.level(20, 36, 0.95)
    k.tutti(36, 52, 0.66, off="harp")
    k.p("glockenspiel", "r:1.5 p (d6:.5 b5) r | r:3 | r:1.5 (b5:.5 d6) r", 44, level=0.13)
    k.close("harp", 52, "C G D7 G")
    k.p("glockenspiel", "r:3 | r:1.5 p (b5:.5 d6) r", 52, level=0.1)
    k.done()
