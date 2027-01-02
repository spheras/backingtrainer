"""By the Clear Fountain: walking past, I found the water so clear that I went in. On the highest branch a nightingale was singing, and one of us two had
reasons for it. It is three hundred years old, and it was for a bunch of roses that somebody did not want to give.

Who plays, and why. Harp: the fountain. Cellos: the oak. Clarinet: the nightingale, that is happy. Violas and violins: wet clothes in the sun. Oboe:
whoever did not give the roses. Plucked basses, horn and piano: I have loved you for so long."""

from bt.small import Small

HALL = 2
LOUDNESS = -20
ROUND = (41, 4)
WHY = "The water of a fountain is the same one, and the song says that it will never forget. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", wave=True)
    k.wave("harp", 4, 16, 0.42)
    k.p(
        "clarinet",
        "r:1 pp < (c5:.5 > a4:.4) r:.1 | r:2 | r:2 | r:2 | r:1 pp < (a4:.5 > c5:.4) r:.1",
        7,
        level=0.22,
    )
    k.level(4, 16, 1.12)
    k.duo("cellos_pizz", "harp", 16, 28, 0.4)
    k.pad("cellos violas", 16, 28)
    k.p("oboe", "r:2 | pp < (c5:1 > e4:.6) r:.4 | r:2 | pp < (f4:1 > a4:.6) r:.4", 24, level=0.24)
    k.level(16, 28, 0.98)
    k.tutti(28, 41, 0.68, off="harp", last=2)
    k.close("harp", 41, "Bb F C7 F")
    k.done()
