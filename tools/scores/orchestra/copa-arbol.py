"""Rock-a-bye Baby: somebody has put the cradle on the top of a tree, and it is better not to ask who. When the wind blows it rocks, and that is the good
part. The other part, about the branch, is sung very softly so that nobody listens to it.

Who plays, and why. Harp: the branch. Cellos and violas: the wind, when it is kind. Vibraphone: leaves. Oboe: whoever is below with their arms open,
just in case. Violins: the moon. Plucked basses, horn and piano: the trunk, that is four hundred years old and holds."""

from bt.small import Small

HALL = 2.2
LOUDNESS = -20
ROUND = (29, 4)
WHY = "The wind has not stopped, and neither has the cradle. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", wave=True)
    k.wave("harp", 4, 12, 0.4)
    k.p("vibraphone", "r:3 | r:1.5 p (c5:.5 a4) r | r:3 | r:3", 4, level=0.14)
    k.level(4, 12, 1.12)
    k.duo("cellos_pizz", "harp", 12, 20, 0.4)
    k.pad("cellos violas", 12, 20)
    k.p("oboe", "r:3 | r:3 | r:3 | r:1.5 pp < (a4:.5 > f4:.6) r:.4", 12, level=0.22)
    k.level(12, 20, 0.98)
    k.duo("basses_pizz", "harp", 20, 28, 0.4)
    k.pad("violins violas cellos", 20, 28, "pp", "p")
    k.pad("horn", 24, 28)
    k.p("harp", "r:1.5 p [bb2 f3 bb3 d4]!:1.5 | r:3", 27, level=0.34)
    k.level(20, 29, 0.78)
    k.close("harp", 29, "Eb Bb F7 Bb")
    k.done()
