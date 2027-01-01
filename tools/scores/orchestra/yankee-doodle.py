"""Yankee Doodle: the British sang it to laugh at soldiers without a uniform. First there is a drum and a bassoon that laughs; the laughed-at learn the tune, bring their
own fiddles, and by the last verse it is theirs, with trumpets. Nobody can be angry: it ends with the oldest joke of the music halls.

Who plays, and why. Side drum and bass drum: the camp, where it was sung with fifes and drums; the fife is whoever plays the tune. Bassoon with short notes: the
laugh. Plucked cellos and double basses: feet that do not march quite together. Piano: the tavern. Violins and violas, plucked and then with a short bow: the country
fiddles. Clarinet: one who whistles along. Trumpet and trombones: the last verse, when nobody laughs at them any longer."""

from bt.band import legato
from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -20.5
ROUND = (36, 4)
WHY = "It has as many verses as people wanted to make up. The two bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[a3 c4 f4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    def after(inst, a, b, level, dyn="p"):
        cut = (lambda c: "[" + c.split(" ", 1)[1]) if "violins" in inst else str
        p(inst, f"{dyn} " + bars(f"r:1 {cut(V[w[1]][2])}:.5. r r:1 {cut(V[w[3]][2])}:.5. r" for w in song[a:b]), a, level=level)  # fmt: skip

    # 0-3: the camp
    s.beat("snare_tap", "o.oo o.o. | o.oo oooo | o.oo o.o. | o.oo o...", 0, 4, level=0.24)
    p("bassoon", "r:4 | r:2 p f2:.5. a2. c3. a2. | c3:1. g2. c3. r | g2:.5. a2. b2. d3. g2:1. r", 0, level=0.42)  # fmt: skip

    # 4-11: and they laugh
    feet("cellos_pizz", 4, 12, 0.46)
    p(
        "bassoon",
        "r:4 | r:2 p g2:.5. b2. d3. b2. | r:4 | r:2 p g2:.5. a2. b2. g2. | r:4 | r | r:2 p g2:.5. a2. b2. d3. | c3:1. g2. c3. r",
        4,
        level=0.38,
    )
    s.beat("snare_tap", "o.oo o.o.", 4, 8, level=0.16)

    # 12-19: the tavern learns it
    feet("piano", 12, 20, 0.46)
    after("piano", 12, 20, 0.42)
    feet("basses_pizz", 12, 20, 0.42)
    p("clarinet", legato("pp < a4:4 | > f4:2 e4:1.6 r:.4 | pp < g4:4 | > e4:3.4 r:.6 | pp < a4:4 | > f4:3.6 r:.4 | pp < e4:2 f4 | > e4:3.4 r:.6"), 12)  # fmt: skip
    s.beat("tambourine", ".o.o", 12, 8, level=0.16)

    # 20-27: and brings its fiddles
    feet("cellos_pizz", 20, 28, 0.44)
    feet("basses_pizz", 20, 28, 0.42)
    after("violas_pizz", 20, 28, 0.42)
    after("violins_pizz", 20, 28, 0.38)
    after("piano", 20, 28, 0.36)
    p("bassoon", "r:4 | r:2 p g2:.5. b2. d3. b2. | r:4 | r:2 p g2:.5. a2. b2. g2. | r:4 | r | r:2 p g2:.5. a2. b2. d3. | c3:1. g2. c3. r", 20, level=0.38)  # fmt: skip
    s.beat("snare_tap", "o.oo o.oo", 20, 8, level=0.18)
    s.beat("bass_drum", "x...", 20, 8, level=0.24)

    # 28-35: nobody laughs any longer
    feet("piano", 28, 36, 0.5, "mp")
    after("piano", 28, 36, 0.44, "mp")
    feet("basses_short", 28, 36, 0.48, "mp")
    feet("cellos_short", 28, 36, 0.46, "mp")
    after("violas_short", 28, 36, 0.44, "mp")
    after("violins_short", 28, 36, 0.4, "mp")
    p("violins", legato("p < f4:4 | mp a4:2 > g4:1.6 r:.4 | p < e4:4~ | mp > e4:3.6 r:.4 | p < f4:4 | mp a4:3.6 r:.4 | p < e4:2 f4 | mp > e4:3.6 r:.4"), 28)  # fmt: skip
    p("trombone", legato("pp < f3:4 | p a3:2 > g3:1.6 r:.4 | pp < e3:4 | p > g3:3.6 r:.4 | pp < f3:4 | p a3:3.6 r:.4 | pp < g3:2 f3 | p > e3:3.6 r:.4"), 28)  # fmt: skip
    p(
        "trumpet",
        "r:4 | r:2 p g4:.5. g4. e4. g4. | r:4 | r:2 p c4:.5. e4. g4:1. | r:4 | r | r | r",
        28,
        level=0.38,
    )
    s.beat("snare", "x.oo x.oo", 28, 8, level=0.36)
    s.beat("bass_drum", "x.x.", 28, 8, level=0.28)
    s.beat("crash", "x...", 28, 1, level=0.14)

    # 36-37: the oldest joke there is
    for inst, n in (("piano", ("[c2 c3 c4 e4]", "[g1 g2 g3]", "[a1 a2 a3]", "[g2 b2 f3 b3]")), ("cellos_short", ("c3", "g2", "a2", "b2")), ("basses_short", ("c3", "g2", "a2", "g2")), ("bassoon", ("c3", "g2", "a2", "b2")), ("violas_short", ("[e3 c4]", "g3", "a3", "[f3 b3]")), ("violins_short", ("c5", "g4", "a4", "b4"))):  # fmt: skip
        a, g, up, lead = n
        p(
            inst,
            f"mf {a}:1. {g}:.5. {g}. {up}:1. {g}:1. | r:1 {lead}:1. {a}:1. r",
            36,
            level=0.5,
        )
    p("trumpet", "r:4 | r:1 mp b4:1. c5:1. r", 36, level=0.4)
    s.beat("snare", "x.xx x.x. | ..x. x...", 36, 2, level=0.36)
    s.beat("bass_drum", "x.x. | .xx.", 36, 2, level=0.28)

    s.trim |= {"bassoon_short": -11, "clarinet": -6, "violins": -5, "violins_short": -7, "violas_short": -2, "basses_pizz": -4, "trumpet": -12, "trumpet_short": -13, "trombone": 0, "snare": 4, "cellos_pizz": -2}  # fmt: skip
    s.dynamics([(0, 1.1), (3, 1.1), (4, 1), (11, 1), (12, 0.8), (19, 0.8), (20, 0.78), (27, 0.78), (28, 0.56), (35, 0.54), (36, 0.34), (37, 0.34)])  # fmt: skip
