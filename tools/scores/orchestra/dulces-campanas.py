"""Sweeter the bells never sound: the words say that it is as if angels were singing, and that on that night even the fields hear them. So nothing here strikes: everything is rocked, like a big bell just before it speaks.

Who plays, and why. Vibraphone: the small bells of a chapel. Bells: the big ones, far away. Harp: the rope, up and down. Cellos and violas: the tower. Violins: the air that carries the sound. Horn: the fields that hear it.
Clarinet: somebody who hums on the way home. Double basses, plucked: the steps in the snow."""

from bt.patterns import patterns

HALL = 2.5
LOUDNESS = -21
ROUND = (36, 4)
WHY = "It is a carol of several verses, and bells do not stop at the first. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "Bb": ("bb2", "f3", "[f3 bb3 d4]"),
    "C7": ("c3", "g2", "[e3 g3 bb3]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": ("f2 | a2 c3 | c3 | f2", "a3 | c4 bb3 | bb3 | c4", "c4 | f4 e4 | e4 | f4"),
        "b": ("a2 | bb2 | c3 | f2", "c4 | d4 | c4 bb3 | a3", "f4 | f4 | f4 e4 | c4"),
        "c": (
            "c3 f2 | c3 f2 | c3 f2 | c3 f2",
            "bb3 c4 | bb3 c4 | bb3 c4 | bb3 c4",
            "e4 f4 | e4 f4 | e4 f4 | e4 f4",
        ),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: a big bell, far away
    p("bells", "p f4:3 | r:3 | c4:3 | r:3", 0, level=0.14)
    p("vibraphone", "p f5:1.5 c5 | d5 bb4 | c5 a4 | > [e4 bb4]:2.5 r:.5", 0, level=0.32)
    p("harp", "r:3 | r:3 | p f2:.5 c3 f3 a3 f3 c3 | > [c3 g3 bb3 e4]!:2.5 r:.5", 0, level=0.42)

    # 4-11: the rope
    wave("harp", 4, 12, 0.44)
    hold("cellos", 8, "a2 | bb2 | c3 | f2")

    # 12-19: the chapel
    wave("harp", 12, 20, 0.4)
    strings(12, "cb", ("violas", "cellos"))
    p("vibraphone", "r:1.5 p f5:1.5 | r:1.5 c5 | r f5 | r c5", 12, level=0.24)
    feet("basses_pizz", 12, 20, 0.34)

    # 20-27: on the way home
    wave("harp", 20, 28, 0.4)
    strings(20, "ab", ("violins", "violas", "cellos"))
    feet("basses_pizz", 20, 28, 0.36)
    p("clarinet", "r:3 | r:3 | r:3 | r:2 p (f4:.5 > a4:.4) r:.1", 20, level=0.22)

    # 28-35: the fields hear it
    feet("piano", 28, 35, 0.44)
    off("piano", 28, 35, 0.32)
    wave("harp", 28, 35, 0.38)
    strings(28, "cb", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 28, "g3 a3 | g3 a3 | g3 a3 | g3 a3 | a3 | bb3 | a3 g3 | a3", "ppp", "p")
    feet("basses_pizz", 28, 35, 0.4)
    p("bells", "p c4:3 | r:3 | c4:3 | r:3 | f4:3 | r:3 | r:3 | f4:3", 28, level=0.12)
    p("vibraphone", "r:1.5 p f5:1.5 | r:1.5 c5 | r f5 | r c5", 28, level=0.22)
    p("harp", "p [f2 c3 f3 a3]!:2.6 r:.4", 35, level=0.42)

    # 36-39: it is rocked still
    p("vibraphone", "p d5:1.5 bb4 | c5 a4 | > [e4 bb4]:2.5 r:.5 | pp [f4 a4 c5]:3", 36, level=0.3)
    p(
        "harp",
        "p bb2:.5 f3 bb3 d4 bb3 f3 | f2 c3 f3 a3 f3 c3 | > [c3 g3 bb3 e4]!:2.5 r:.5 | pp [f2 c3 f3 a3]!:3",
        36,
        level=0.4,
    )
    p("bells", "r:3 | r:3 | r:3 | pp f4:3", 36, level=0.12)

    s.trim |= {"vibraphone": -5, "harp": -4, "bells": -8, "clarinet": -5, "violins": -3, "violas": 0, "cellos": 2, "horn": -4, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.1), (11, 1.05), (12, 0.92), (19, 0.9), (20, 0.84), (27, 0.8), (28, 0.68), (35, 0.68), (36, 1.05), (39, 1.05)])  # fmt: skip
