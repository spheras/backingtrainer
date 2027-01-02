"""Pop Goes the Weasel: it is a box with a handle. One turns it, one knows perfectly well what is going to happen, and it happens. Around the bench go
the monkey and the weasel, and the monkey thinks that it is all a joke.

Who plays, and why. Plucked violas and cellos: the handle. Xylophone: the spring. Short bassoon: the monkey. Claps, only twice: pop! Violins that
hold: nobody breathes. Clarinet, with short notes: the weasel. Piano, horn and plucked basses: everybody wants to turn the handle."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (36, 4)
WHY = "One closes the lid, turns the handle, and the weasel is inside again. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("cellos_pizz", off="violas_pizz")
    k.duo("cellos_pizz", "violas_pizz", 4, 12)
    k.p("clarinet_short", "r:2 p g4:.5. b4.", 9, level=0.24)
    k.level(4, 12, 1.15)
    k.duo("bassoon_short", "violas_pizz", 12, 20, 0.42)
    k.pad("violins", 12, 20)
    k.p("xylophone", "mp g5:.5 r:2.5", 18, level=0.2)
    k.drum(18, 19, clap="x.....")
    k.level(12, 20, 1)
    k.duo("guitar basses_pizz", "guitar", 20, 28, 0.42)
    k.pad("violins cellos", 20, 28)
    k.drum(20, 28, tambourine="..o..o")
    k.level(20, 28, 0.9)
    k.tutti(28, 36)
    k.p("xylophone", "mp g5:.5 r:2.5", 34, level=0.22)
    k.drum(28, 34, tambourine="..o..o")
    k.drum(34, 35, clap="x.....")
    k.p(
        "cellos_pizz",
        "p c3:1. r:.5 g2:1. r:.5 | g2:1. r:.5 d3:1. r:.5 | > d3:1. r:.5 a2:1. r:.5 | pp g2:1. r:2",
        36,
        level=0.4,
    )
    k.level(36, 40, 1.1)
    k.p(
        "violas_pizz",
        "p [g3 c4 e4]:.5. r:1 [g3 c4 e4]:.5. r:1 | [g3 b3 d4]:.5. r:1 [g3 b3 d4]:.5. r:1 | > [f#3 a3 c4]:.5. r:1 [f#3 a3 c4]:.5. r:1 | r:1 pp [g3 b3 d4]:.5. r:1.5",
        36,
        level=0.34,
    )
    k.done()
