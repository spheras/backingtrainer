"""One, Two, Three, Four, Paper Hat: a sheet of newspaper, two folds, and there is a general. There are eleven generals in this army and no soldiers, and
they all want to go in front. It rains, and the army becomes very soft.

Who plays, and why. Snare drum, with its edge: the army. Plucked cellos and violas: short legs. Short trumpet, with a mute: a general. Short tuba: the
biggest one. Xylophone: the scissors. Violins, piano, horn and plucked basses: the whole street, which has to let them pass."""

from bt.small import Small

HALL = 1.5
LOUDNESS = -20
ROUND = (29, 4)
WHY = "Paper hats do not last, so one folds another. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("cellos_pizz", off="violas_pizz")
    k.drum(0, 3, snare_tap="x.xxx.x.")
    k.duo("cellos_pizz", "violas_pizz", 4, 12)
    k.drum(4, 12, snare_tap="x...x...")
    k.p("trumpet_muted", "r:2 p d5:.3 r:.2 d5:.3 r:.2 g4:.5 r:.5", 7, level=0.24)
    k.level(4, 12, 1.1)
    k.duo("tuba_short", "violas_pizz", 12, 20, 0.42)
    k.pad("violins", 12, 20)
    k.p("xylophone", "r:2 p d6:.5 b5 g5 r", 15, level=0.18)
    k.drum(12, 20, snare_tap="x.xxx.x.")
    k.level(12, 20, 0.98)
    k.tutti(20, 29, 0.63, last=2)
    k.drum(20, 27, snare_tap="x.xxx.xx", tambourine="..o...o.")
    k.close("violas_pizz", 29, "C G D7 G", 0.36, roll=False, bass=False)
    k.p(
        "tuba_short", "p c3:1. r g2:1. r | g2:1. r d2:1. r | > d3:1. r a2:1. r | pp g2:1. r:3", 29, level=0.32
    )
    k.drum(29, 32, snare_tap="x...x...")
    k.done()
