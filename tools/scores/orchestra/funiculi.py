"""Funiculì, funiculà: a little train that climbs a volcano with a wedding inside. It starts with one puff, then two, and up there everybody sings. What the band says of
its own is the whistle: three notes of the violins that answer whenever the flute takes breath.

Who plays, and why. Guitar and plucked strings: the guitars and mandolins of Naples, of which there is no free sound that is good enough; many violins plucked together
are what comes closest. Piano: it was a song to be sold for the piano at home, and it keeps the jumping bass. Bassoon and plucked double basses: the engine.
Clarinet: the dark verse, when one looks down. Bowed strings, horn, timpani, tambourine and cymbal: the top, and the feast of Piedigrotta, for which it was written."""

from bt.band import legato

HALL = 1.6
LOUDNESS = -20.5
ROUND = (56, 4)
WHY = "It is a song with a refrain, and each verse is another trip. The four bars after the last note are for the last time only."
CODA = "ours"

# bass, chord, and the same chord for who has nothing below A
V = {
    "F": ("f2", "[f3 a3 c4]", "[a3 c4 f4]"),
    "Bb": ("bb2", "[f3 bb3 d4]", "[bb3 d4 f4]"),
    "C7": ("c3", "[e3 g3 bb3]", "[bb3 c4 e4]"),
    "Am": ("a2", "[e3 a3 c4]", "[a3 c4 e4]"),
    "E7": ("e2", "[e3 g#3 d4]", "[b3 d4 e4]"),
    "C": ("c3", "[e3 g3 c4]", "[c4 e4 g4]"),
    "G7": ("g2", "[f3 g3 b3]", "[b3 d4 f4]"),
    "A7": ("a2", "[e3 g3 c#4]", "[a3 c#4 g4]"),
    "Dm": ("d3", "[f3 a3 d4]", "[a3 d4 f4]"),
    "Gm": ("g2", "[g3 bb3 d4]", "[bb3 d4 g4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = [(x.split() * 2)[:2] for x in piece.chords.split("|")]

    def low(inst, a, b, level, dyn="p", both=True):
        """The bass: one puff for each half of the bar, or only the first"""
        p(inst, f"{dyn} " + bars(f"{V[x][0]}:.5. r:1 {V[y][0] if both else 'r'}:.5{'.' if both else ''} r:1" for x, y in song[a:b]), a, level=level)  # fmt: skip

    def jump(inst, a, b, level, dyn="p", k=1):
        """The chords: on the last quaver of each half"""
        p(
            inst,
            f"{dyn} " + bars(f"r:1 {V[x][k]}:.5. r:1 {V[y][k]}:.5." for x, y in song[a:b]),
            a,
            level=level,
        )

    # 0-3: one puff, two, and it goes
    p(
        "basses_pizz",
        "p f2:.5 r:2.5 | bb2:.5 r:2.5 | f2:.5 r:1 c2:.5 r:1 | c2:.5 r:1 c2:.5 r:1",
        0,
        level=0.44,
    )
    p("bassoon", "p r:3 | r:1.5 bb2:.5. r:1 | f2:.5. r:1 c3:.5. r:1 | c3:.5. d3. e3. r:1.5", 0)
    p("guitar", "p r:3 | r:1 [f3 bb3 d4]:.5. r:1.5 | r:1 [f3 a3 c4]:.5. r:1 [f3 a3 c4]:.5. | r:1 [e3 g3 bb3]:.5. r:1.5", 0, level=0.44)  # fmt: skip

    # 4-20: up the hill
    low("piano", 4, 21, 0.44)
    jump("piano", 4, 21, 0.34)
    low("basses_pizz", 4, 21, 0.36, both=False)
    jump("guitar", 4, 21, 0.4)
    jump("violas_pizz", 12, 21, 0.34)
    p("violins_pizz", "p r:1.5 c5:.5 a4 c5 | r:3 | r:3 | r:3 | r:3 | r:1.5 a4:.5 bb4 c5 | r:3 | r:1.5 c5:.5 bb4 a4", 13, level=0.4)  # fmt: skip
    s.beat("tambourine", "x..x..", 12, 9, level=0.2)

    # 21-38: one looks down. And then, up
    low("piano", 21, 39, 0.42)
    jump("piano", 21, 39, 0.32)
    low("cellos_pizz", 21, 39, 0.34)
    jump("guitar", 30, 39, 0.4)
    p(
        "violas",
        legato("ppp < c4:3 | pp c4:1.5 d4 | c4 d4 | > c4:3 | < c4:1.5 d4 | c4:3 | > c4:1.5 d4 | c4:2.5 r:.5"),
        22,
    )
    p(
        "cellos",
        legato(
            "ppp < e3:3 | pp a3:1.5 g#3 | a3 g#3 | > a3:3 | < a3:1.5 g#3 | a3:3 | > a3:1.5 g#3 | a3:2.5 r:.5"
        ),
        22,
    )
    p("clarinet", "ppp < (c4:1.5 e4 | > a4:1.4) r:1.6 | r:3 | r:3 | ppp < (c4:1.5 e4 | > a4:2) r:1", 25)
    p(
        "violins",
        legato(
            "ppp < e4:3 | pp e4:1.5 f4 | e4 f4 | > e4:3 | < e4:1.5 f4 | e4:3 | p e4:1.5 f4 | e4:1.8 r:1.2"
        ),
        31,
    )
    p(
        "violas",
        legato(
            "ppp < c4:3 | pp c4:1.5 b3 | c4 b3 | > c4:3 | < c4:1.5 b3 | c4:3 | p c4:1.5 b3 | c4:1.8 r:1.2"
        ),
        31,
    )
    p(
        "bassoon",
        legato(
            "ppp < c3:3 | pp c3:1.5 g2 | c3 g2 | > c3:3 | < c3:1.5 g2 | c3:3 | p c3:1.5 g2 | c3:1.8 r:1.2"
        ),
        31,
    )
    p("timpani_roll", "r:1 pp < c3:1.9 r:.1", 39)

    # 39-55: the top
    low("piano", 39, 55, 0.5, "mp")
    jump("piano", 39, 55, 0.4, "mp")
    low("basses_short", 40, 55, 0.4, "mp")
    low("bassoon_short", 40, 55, 0.4, "mp")
    jump("guitar", 39, 55, 0.44, "mp")
    jump("violas_short", 40, 55, 0.36, "mp")
    jump("violins_pizz", 40, 55, 0.38, "mp", 2)
    whistle = "r:2 p (c5:.5 < d5"
    p("violins", f"{whistle} | > e5:1) r:2 | r:3 | {whistle} | > e5:1) r:2 | {whistle} | > f5:1) r:2", 40)
    p("horn", legato("ppp < g3:3 | pp bb3 | > a3:1.5 bb3 | g3:2.5 r:.5 | ppp < g3:3 | pp bb3 | > a3:1.5 bb3 | g3:2.5 r:.5"), 40)  # fmt: skip
    p("violas", legato("pp < c#4:3 | e4 | mp g4:2.8 r:.2"), 48)
    p("cellos", legato("pp < a2:3 | c#3 | mp e3 | < d3 | mf g3 | > c3 | c3:2.8 r:.2"), 48)
    p("violins", legato("p < a4:3 | mf bb4 | > a4 | g4:2.8 r:.2"), 51)
    s.beat("tambourine", "x.ox.o", 40, 15, level=0.24)
    s.beat("crash", "x.....", 40, 1, level=0.12)
    s.beat("crash", "x.....", 51, 1, level=0.14)
    p("timpani", "mp c3:1.5 r | c3 r | f2 bb2 | c3 r | c3 r | c3 r | f2 bb2 | a2 r | a2 r | a2 r | a2 a2 | mf d3 r | g2 r | c3 r | c3 c3", 40, level=0.36)  # fmt: skip

    # 55-59: arrived. The last turn of the wheels
    low("piano", 55, 56, 0.46)
    jump("piano", 55, 56, 0.36)
    jump("guitar", 55, 56, 0.4)
    low("basses_pizz", 55, 56, 0.4)
    p("violins", "mp (c5:.5 d5 e5 f5 g5 a5 | > c6:1) r:2", 56)
    for inst, a, b, c in (("piano", "[f2 f3]", "[c3 e3 g3 bb3]", "[f2 c3 f3 a3 c4]"), ("violas_short", "[a3 c4]", "[g3 bb3]", "[a3 c4 f4]"), ("cellos_short", "f2", "c3", "f2"), ("basses_short", "f2", "c2", "f1"), ("bassoon_short", "f3", "c3", "f2"), ("guitar", "[f3 a3 c4]", "[e3 g3 bb3]", "[f3 a3 c4]")):  # fmt: skip
        p(inst, f"mp {a}:.5. r:2.5 | {a}:.5. r:1 {a}:.5. r:1 | {b}:.5. r:1 {b}:.5. r:1 | mf {c}:1. r:2", 56, level=0.5)  # fmt: skip
    p("violins_short", "mf r:3 | [a4 f5]:.5. r:1 [a4 f5]:.5. r:1 | [bb4 e5]:.5. r:1 [bb4 e5]:.5. r:1 | [a4 c5 f5]:1. r:2", 56, level=0.44)  # fmt: skip
    p("timpani", "mp r:3 | f2:1.5 r | c3 c3 | mf f2 r", 56, level=0.4)
    s.beat("tambourine", "x.....", 59, 1, level=0.3)
    s.beat("crash", "x.....", 59, 1, level=0.14)

    s.trim |= {"guitar": -8, "violins": -6, "violins_short": -5, "violins_pizz": -2, "violas": -3, "clarinet": -6, "horn": -5, "bassoon": -4, "bassoon_short": -6, "timpani": -3, "basses_pizz": -2}  # fmt: skip
    s.dynamics([(0, 1), (39, 1), (40, 0.74), (47, 0.74), (48, 0.68), (51, 0.68), (52, 0.8), (55, 0.85), (59, 0.8)])  # fmt: skip
