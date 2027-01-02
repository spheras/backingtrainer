"""A Mother's Song, from Puerto Rico: outside there is a frog the size of a coin that sings all night as if it were enormous. Inside, somebody rocks a
hammock with one foot and has been about to finish the song for an hour.

Who plays, and why. Guitar: the hammock. Vibraphone: the frog, that says two notes. Cellos and violas: the arms. Clarinet: a second voice, half
asleep. Violins: the mosquito net, with the moon on it. Plucked basses and horn: the breathing."""

from bt.small import Small

HALL = 2
LOUDNESS = -20
ROUND = (18, 2)
WHY = "A lullaby is over when somebody sleeps, and not before. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar", 2, wave=True)
    k.wave("guitar", 2, 6, 0.42)
    k.p("vibraphone", "r:2 p (g4:.5 g5) r:1 | r:4 | r:2 (g4:.5 g5) r:1", 2, level=0.2)
    k.level(2, 6, 1.15)
    k.wave("guitar", 6, 10, 0.4)
    k.pad("cellos violas", 6, 10)
    k.level(6, 10, 1)
    k.wave("guitar", 10, 14, 0.38)
    k.duo("basses_pizz", "", 10, 14, 0.38)
    k.pad("cellos violas", 10, 14)
    k.p("clarinet", "r:4 | pp < (d4:2 > b4:1.6) r:.4 | r:4 | pp < (d4:2 > g4:1.6) r:.4", 10, level=0.24)
    k.level(10, 14, 0.9)
    k.wave("guitar", 14, 17, 0.38)
    k.duo("basses_pizz", "", 14, 18, 0.42)
    k.pad("violins violas cellos", 14, 18, "pp", "p")
    k.pad("horn", 14, 18)
    k.p("guitar", "p [g2 d3 g3 b3]!:1 [d3 a3 c4 f#4]!:1 [g2 d3 g3 b3]!:1.5 r:.5", 17, level=0.4)
    k.level(14, 18, 0.78)
    k.close("guitar", 18, "C G D7 G", 0.36)
    k.p("vibraphone", "r:2 p (g4:.5 g5) r:1 | r:4 | r:2 (g4:.5 g5) r:1", 18, level=0.16)
    k.done()
