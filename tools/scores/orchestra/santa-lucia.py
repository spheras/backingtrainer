"""Santa Lucia: a boat, the bay, the moon, and a boatman who has said the same words all the summer and still believes them. The water is in the piano, up and down, and
what the band says of its own is the other boat: a cello that answers from far away.

Who plays, and why. Guitar: a boatman has one. Piano: the waves, a barcarolle as those of the salons where the song was sold. Cellos, bowed: the other voice, that
of a man. Horn: only in the last refrain, the far shore. Violins and violas: the moon on the water, in the refrain, and never with attacks. Plucked double basses: the boat against the quay. No drums: nobody dances here."""

from bt.band import legato

HALL = 2.1
LOUDNESS = -21
ROUND = (36, 4)
WHY = "It is a song with a refrain, and the boat goes out again. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "[g3 c4 e4]", "c3:.5 g3 c4 e4 c4 g3"),
    "F": ("f2", "[a3 c4 f4]", "f2:.5 c3 f3 a3 f3 c3"),
    "G7": ("g2", "[f3 g3 b3]", "g2:.5 d3 g3 b3 f4 b3"),
    "A7": ("a2", "[g3 c#4 e4]", "a2:.5 e3 g3 c#4 g3 e3"),
    "Dm": ("d3", "[a3 d4 f4]", "d3:.5 a3 d4 f4 d4 a3"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = [x.strip() for x in piece.chords.split("|")]

    def strum(a, b, level):
        p("guitar", "p " + bars(f"{V[x][0]}:1 {V[x][1]} {V[x][1]}" for x in song[a:b]), a, level=level)

    def waves(a, b, level, dyn="p"):
        p("piano", f"{dyn} " + bars(V[x][2] for x in song[a:b]), a, level=level)

    def quay(a, b, level):
        p("basses_pizz", "p " + bars(f"{V[x][0]}:1 r:2" for x in song[a:b]), a, level=level)

    # 0-3: the water
    waves(0, 4, 0.46)
    p("cellos", legato("ppp < g3:2 a3:1 | > c4:3 | pp < g3:2 e3:1 | > d3:2.6 r:.4"), 0)

    # 4-11: a boatman and his guitar
    strum(4, 12, 0.5)
    quay(4, 12, 0.34)

    # 12-19: the other boat
    strum(12, 20, 0.44)
    waves(12, 20, 0.4)
    quay(12, 20, 0.36)
    p(
        "cellos",
        legato("ppp < e3:3 | pp f3 | > g3 | e3:2.7 r:.3 | ppp < g3:3 | pp f3 | > d3 | e3:2.6 r:.4"),
        12,
    )

    # 20-27: the moon comes out
    waves(20, 28, 0.46)
    quay(20, 28, 0.38)
    strum(20, 28, 0.42)
    p(
        "violins",
        legato("ppp < g4:3 | pp g4 | > f4 | e4:2.7 r:.3 | ppp < g4:3 | pp a4 | > f4 | e4:2.5 r:.5"),
        20,
    )
    p(
        "violas",
        legato("ppp < e4:3 | pp d4 | > d4 | c4:2.7 r:.3 | ppp < e4:3 | pp d4 | > b3 | c4:2.5 r:.5"),
        20,
    )
    p(
        "cellos",
        legato("ppp < c3:3 | pp b2 | > a2 | c3:2.7 r:.3 | ppp < c3:3 | pp d3 | > g2 | c3:2.5 r:.5"),
        20,
    )

    # 28-35: the whole bay
    waves(28, 36, 0.5, "mp")
    quay(28, 36, 0.42)
    strum(28, 36, 0.42)
    p("violins", legato("pp < c5:3 | mp b4 | > a4 | g4:2.7 r:.3 | p < g4:3 | mp a4 | > b4 | g4:2.8 r:.2"), 28)
    p("violas", legato("pp < e4:3 | mp f4 | > d4 | e4:2.7 r:.3 | p < e4:3 | mp f4 | > d4 | e4:2.8 r:.2"), 28)
    p("cellos", legato("pp < g3:3 | mp g3 | > f3 | g3:2.7 r:.3 | p < c4:3 | mp a3 | > f3 | e3:2.8 r:.2"), 28)
    p("horn", legato("ppp < c4:3 | pp b3 | > a3 | g3:2.7 r:.3 | ppp < c4:3 | pp d4 | > g3 | g3:2.8 r:.2"), 28)

    # 36-39: the boat comes in, and the other one is still out there
    p(
        "piano",
        "p > c3:.5 g3 c4 e4 c4 g3 | f2 c3 f3 a3 f3 c3 | pp c3 g3 c4 e4 g4 c5 | [c3 g3 c4 e4]!:3",
        36,
        level=0.46,
    )
    p("cellos", legato("pp < g3:2 a3:1 | > c4:3 | pp g3:3 | > e3:2.8 r:.2"), 36)
    p("violas", legato("ppp < e4:3 | > f4 | e4 | c4:2.8 r:.2"), 36)
    p("violins", legato("r:3 | ppp < a4:3 | > g4 | g4:2.8 r:.2"), 36)
    p("guitar", "r:3 | r | r | pp r:1 [g3 c4 e4]!:2", 36, level=0.4)
    p("basses_pizz", "p c3:1 r:2 | f2:1 r:2 | c3:1 r:2 | pp c2:1 r:2", 36, level=0.36)

    s.trim |= {"guitar": -8, "violins": -5, "violas": -3, "cellos": -3, "horn": -6, "basses_pizz": -2}
    s.dynamics([(0, 1), (11, 1), (12, 0.85), (19, 0.85), (20, 0.78), (27, 0.78), (28, 0.68), (35, 0.68), (36, 0.8), (39, 0.8)])  # fmt: skip
