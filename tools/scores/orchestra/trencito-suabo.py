"""The Little Swabian Train: a farmer buys a ticket for himself and ties the goat to the last carriage, so as not to pay for two. The train goes faster
than the goat had been told. It stops at Stuttgart, Ulm and Biberach, and at all three there are people asking.

Who plays, and why. Snare drum, with its edge, and shaker: the wheels. Plucked cellos and violas: the sleepers. Short tuba: the engine, uphill.
Harmonica: the whistle. Clarinet, with short notes: the goat. Violins, piano, horn and plucked basses: downhill."""

from bt.small import Small

HALL = 1.5
LOUDNESS = -20
ROUND = (52, 4)
WHY = "It goes back to fetch the goat. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("cellos_pizz", off="violas_pizz")
    k.p("harmonica", "r:1 pp < [g4 c5 e5]:.7 r:.3", 1, level=0.16)
    k.drum(0, 4, shaker="xxxx")
    k.duo("tuba_short", "violas_pizz", 4, 20, 0.42)
    k.drum(4, 20, shaker="xxxx")
    k.p("clarinet_short", "r:1 p e5:.25 e5 r:.5", 11, level=0.24)
    k.level(4, 20, 1.08)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 20, 36, 0.42)
    k.pad("violins", 20, 36)
    k.drum(20, 36, shaker="xxxx", snare_tap="o.oo")
    k.level(20, 36, 0.95)
    k.tutti(36, 52, 0.63)
    k.p("harmonica", "r:1 pp < [g4 c5 e5]:.7 r:.3", 43, level=0.16)
    k.drum(36, 51, shaker="xxxx", snare_tap="o.oo", tambourine="..o.")
    k.close("violas_pizz", 52, "F C G7 C", 0.36, roll=False, bass=False)
    k.p(
        "cellos_pizz",
        "p f3:.5. r c3:.5. r | c3:.5. r g2:.5. r | > g2:.5. r d3:.5. r | pp c3:.5. r:1.5",
        52,
        level=0.38,
    )
    k.p("harmonica", "r:2 | r:2 | r:1 pp > [g4 b4 d5]:.7 r:.3", 52, level=0.12)
    k.done()
