"""The Rooster Is Dead: he will not say cock-a-doodle-doo any more. The hens have come in black, which was their colour. They cry a great deal, in order,
one row after another, and tomorrow for the first time in years they will be able to sleep until nine.

Who plays, and why. Bassoon: the one who speaks at the burial. Plucked cellos and violas: the hens, in a row. Trumpet, with a mute: what he used to
say. Oboe: the widow, one of the twelve. Violins and cellos: handkerchiefs. Piano, horn, timpani and plucked basses: a very fine funeral."""

from bt.small import Small

HALL = 1.8
LOUDNESS = -20
ROUND = (35, 4)
WHY = "It is a round for a funeral, and there is always somebody who arrives late. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("cellos_pizz", off="violas_pizz")
    k.pad("bassoon", 0, 4, level=0.26)
    k.duo("cellos_pizz", "violas_pizz", 4, 14)
    k.p("trumpet_muted", "r:2 p d5:.4 r:.1 d5:.4 r:.1 g5:.8 r:.2", 9, level=0.2)
    k.level(4, 14, 1.12)
    k.duo("bassoon_short basses_pizz", "violas_pizz", 14, 24, 0.4)
    k.pad("violins cellos", 14, 24)
    k.p("oboe", "r:4 | r:2 pp < (d5:1 > b4:.7) r:.3", 14, level=0.22)
    k.level(14, 24, 0.96)
    k.tutti(24, 35, last=2)
    k.p("timpani", "mp g2:1. r d3:1. r | d3:1. r g2:1. r | g2:1. r d3:1. r | d3:1. r g2:1. r", 28, level=0.28)
    k.close("violas_pizz", 35, "C G D7 G", 0.36, roll=False, bass=False)
    k.p("bassoon", "ppp < c3:4 | pp g3:4 | > d3:4 | g2:3.5 r:.5", 35, level=0.26)
    k.done()
