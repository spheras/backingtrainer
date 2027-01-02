"""The Minstrel Boy: a boy of nineteen puts on his father's sword, which is too long for him, and hangs his harp on his back, which is not regulation. He goes to a war that he is going to lose. Before they take the harp from him he breaks its strings, so that it never plays for those who won.

Who plays, and why. Harp: the harp, and it is the one that begins and the one that ends. Cellos: the father's sword. Violas and violins: those who watch him go. Horns: the war, far away. Snare drum: the road.
Timpani: the war, near. Trumpet: what they will say of him. Piano and plucked basses: the whole village, singing it years later."""

from bt.patterns import patterns

HALL = 2.1
LOUDNESS = -20.5
ROUND = (36, 4)
WHY = "It is a song of two verses, and the second one is the one of the broken strings. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D/F#": ("f#2", "d3", "[f#3 a3 d4]"),
    "G/B": ("b2", "g2", "[g3 b3 d4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "B7": ("b2", "f#3", "[f#3 a3 b3]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "Bm": ("b2", "f#3", "[f#3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    a = {
        "cellos": "g2:3 d3:1 | g2 | g2 f#2 | e2 d3 | c3 b2 | g2 | d3 | g2",
        "violas": "b3:3 a3:1 | b3 | b3 a3 | b3 a3 | g3 b3 | b3 | a3 | b3",
        "violins": "d4:3 c4:1 | d4 | d4 f#4 | g4 f#4 | e4 d4 | d4 | f#4 | d4",
    }
    b = {
        "cellos": "e3 b2 | e3 a2 | d3 a2 | d3 | e3 | b2 | e3 d3 | g2",
        "violas": "b3 a3 | b3 g3 | a3 g3 | a3 | g3 | f#3 | g3 a3 | b3",
        "violins": "e4 d#4 | e4 c#4 | d4 c#4 | f#4 | g4 | f#4 | e4 f#4 | g4",
    }

    def strings(at, x, who, soft="ppp", loud="pp"):
        for inst in who:
            hold(inst, at, x[inst], soft, loud)

    # 0-3: he hangs it on his back
    p("harp", "p g2:.5 d3 g3 b3 d4:2 | c3:.5 g3 c4 e4 g4:2 | g2:.5 d3 g3 b3 d4:2 | > [d3 a3 c4 f#4]!:2.5 r:1.5", 0, level=0.42)  # fmt: skip

    # 4-11: alone with it
    feet("harp", 4, 12, 0.42)
    off("harp", 4, 12, 0.34)

    # 12-19: those who watch him go
    feet("harp", 12, 20, 0.4)
    off("harp", 12, 20, 0.32)
    strings(12, a, ("cellos", "violas"))
    s.beat("snare_tap", "x..xx.x.", 16, 4, level=0.1)

    # 20-27: the war
    strings(20, b, ("violins", "violas", "cellos"), "pp", "p")
    hold("horn", 20, "b3 | b3 g3 | a3 g3 | a3 | b3 | b3 | b3 a3 | b3", "pp", "p")
    feet("basses_pizz", 20, 28, 0.44)
    s.beat("snare_tap", "x..xx.x.", 20, 8, level=0.16)
    p("timpani_roll", "ppp < d3:3.6 r:.4", 27, level=0.22)

    # 28-35: the whole village
    feet("piano", 28, 35, 0.5, "mp")
    off("piano", 28, 35, 0.4, "mp")
    feet("basses_pizz", 28, 35, 0.48, "mp")
    strings(28, a, ("violins", "violas", "cellos"), "p", "mf")
    hold("horn", 28, a["violas"], "pp", "mp")
    p("trumpet", "r:4 | r:4 | r:2 pp < (d4:1 f#4 | p g4:2 > f#4:1.5) r:.5", 28, level=0.24)
    p("timpani", "mp g2:1. r:3 | r:4 | r:4 | r:4 | r:4 | r:4 | d3:1. r d3. d3. | g2:1. r:3", 28, level=0.34)
    p("piano", "mf [g2 d3 g3 b3]!:3 r:1", 35, level=0.5)

    # 36-39: the strings, one by one
    p(
        "harp",
        "p g2:.5 d3 g3 b3 d4:2 | c3:.5 g3 c4 e4:2.5 | > d3:.5 a3 f#4:3 | pp g3!:3.5 r:.5",
        36,
        level=0.4,
    )
    p("cellos", "ppp < g2:4 | pp c3 | > d3 | g2:3.4 r:.6", 36)

    s.trim |= {"harp": -4, "trumpet": -7, "timpani": -5, "timpani_roll": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.15), (4, 1.2), (11, 1.15), (12, 1), (19, 0.95), (20, 0.72), (27, 0.72), (28, 0.58), (35, 0.58), (36, 1.1), (39, 1.1)])  # fmt: skip
