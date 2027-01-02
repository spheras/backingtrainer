"""A Bug on the Wall: it lies in wait. Everybody looks at it, and it looks at everybody. Each time the song goes round the bug loses a letter, and at the
end there is only a hole in the music, and it is the most dangerous part.

Who plays, and why. Marimba: the legs, six of them. Plucked cellos and violas: those who come nearer with a slipper. Short bassoon: the slipper.
Violins that tremble: nerves. Clarinet, with short notes: the bug, not worried. Violins, piano, horn and plucked basses: everybody on top of a chair."""

from bt.small import Small

HALL = 1.5
LOUDNESS = -20
ROUND = (52, 4)
WHY = "Each time one letter fewer is sung, and the bug still has several. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("cellos_pizz", off="marimba")
    k.duo("cellos_pizz", "marimba", 4, 20, 0.4)
    k.p("clarinet_short", "r:1 p c5:.25 c5 a4:.5", 7, level=0.24)
    k.p("clarinet_short", "r:1 p f4:.25 f4 a4:.5", 11, level=0.24)
    k.level(4, 20, 1.12)
    k.duo("bassoon_short basses_pizz", "violas_pizz", 20, 36, 0.42)
    k.p("violins_tremolo", "ppp < c4:2 | pp c4:2 | bb3:2 | > a3:1.5 r:.5", 20, level=0.16)
    k.pad("violins cellos", 28, 36)
    k.level(20, 36, 1)
    k.tutti(36, 52, 0.64)
    k.drum(36, 51, tambourine="..o.", claves="x..x")
    k.close("marimba", 52, "Bb F C7 F", 0.34, roll=False, bass=False)
    k.p(
        "cellos_pizz",
        "p bb2:.5. r f2:.5. r | f2:.5. r c3:.5. r | > c3:.5. r g2:.5. r | pp f2:.5. r:1.5",
        52,
        level=0.38,
    )
    k.done()
