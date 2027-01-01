"""Hevenu shalom aleichem: somebody knocks at the door and brings peace. One opens; then the table is laid, and a cousin comes with a clarinet; and the third time the whole
house is on its feet, and there is a chair for everybody.

Who plays, and why. Guitar: the one who was at home. Clarinet: the cousin, who laughs at the end of every sentence. Violas and double basses, plucked: plates and glasses on
the table. Tambourine: the hands. Piano: the house. Violins, violas and cellos: the embrace, below the tune and never on top of it. Horn: the grandfather, who sings low."""

from bt.band import legato

HALL = 1.7
LOUDNESS = -20.0
ROUND = (29, 4)
WHY = "It is a greeting, and it is sung until everybody has come in. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "Cm": ("c3", "g2", "[g3 c4 eb4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = []
    for x in piece.chords.split("|"):
        x = x.split()
        song.append([x[i * len(x) // 4] for i in range(4)])

    def low(n):
        return {"d3": "d2", "e3": "e2", "eb3": "eb2"}.get(n, n)

    def second(h):
        return V[h[2]][0] if h[2] != h[0] else V[h[2]][1]

    def feet(inst, a, b, level, dyn="p"):
        f = low if "basses" in inst else str
        p(
            inst,
            f"{dyn} " + bars(f"{f(V[h[0]][0])}:1. r {f(second(h))}:1. r" for h in song[a:b]),
            a,
            level=level,
        )

    def off(inst, a, b, level, dyn="p", quick=False):
        def c(k):
            x = V[k][2]
            return "[" + " ".join(x[1:-1].split()[1:]) + "]" if "violins" in inst else x

        beat = "r:.5 {0}:.5. r {1}." if quick else "r:1 {1}:.5. r"
        p(inst, f"{dyn} " + bars(beat.format(c(h[0]), c(h[1])) + " " + beat.format(c(h[2]), c(h[3])) for h in song[a:b]), a, level=level)  # fmt: skip

    # 0-3: a knock at the door
    p("guitar", "p [g2 d3 g3 bb3]!:2 r:2 | [c3 g3 c4 eb4]!:2 r:2 | [g2 d3 g3 bb3]!:2 r:2 | > [d3 a3 c4 f#4]!:2.5 r:1.5", 0, level=0.5)  # fmt: skip
    p("cellos", legato("r:4 | ppp < g3:4 | > d3~ | d3:2.5 r:1.5"), 0)

    # 4-11: one opens
    feet("guitar", 4, 12, 0.46)
    off("guitar", 4, 12, 0.36)
    p(
        "cellos",
        legato("ppp < g3:4 | d3 | > eb3~ | eb3:3.6 r:.4 | ppp < d3:4 | g3 | > a3:4~ | a3:2 g3:1.6 r:.4"),
        4,
    )

    # 12-19: the table is laid
    feet("basses_pizz", 12, 20, 0.44)
    feet("guitar", 12, 20, 0.44)
    off("guitar", 12, 20, 0.34)
    off("violas_pizz", 12, 20, 0.36)
    s.beat("tambourine", "..o...o.", 12, 7, level=0.18)
    p("clarinet", "p < (g4:2 > d4:1.5) r:.5 | r:4 | p < (c5:2 > g4:1.5) r:.5 | r:4 | p < (f#4:2 > a4:1.5) r:.5 | r:2 p (d5:.5 c5 bb4. r) | < (a4:1 bb4 > a4 g4) | (f#4:1 > a4) (g4:1.4) r:.6", 12, level=0.4)  # fmt: skip

    # 20-28: the whole house
    feet("piano", 20, 27, 0.5, "mp")
    off("piano", 20, 27, 0.38, "mp")
    feet("basses_pizz", 20, 27, 0.46, "mp")
    off("violas_pizz", 20, 27, 0.34, "p", True)
    p(
        "violins",
        legato("p < g4:4 | bb4 | mp c5 | > g4:3.6 r:.4 | p < f#4:4 | g4 | mp a4 | > a4:2 g4~ | g4:3.5 r:.5"),
        20,
    )
    p("violas", legato("p < d4:4~ | d4 | mp eb4~ | > eb4:3.6 r:.4 | p < c4:4 | d4 | mp c4 | > c4:2 bb3~ | bb3:3.5 r:.5"), 20)  # fmt: skip
    p(
        "cellos",
        legato("p < g3:4~ | g3 | mp eb3 | > c3:3.6 r:.4 | p < d3:4 | g3 | mp f#3 | > d3:2 g2~ | g2:3.5 r:.5"),
        20,
    )
    p(
        "horn",
        legato(
            "pp < bb3:4 | d4 | p c4~ | > c4:3.6 r:.4 | pp < a3:4 | bb3 | p a3 | > a3:2 bb3~ | bb3:3.5 r:.5"
        ),
        20,
    )
    p("piano", "mp d3:1. [f#3 a3 c4]. [g2 d3 g3 bb3]!:2~ | > [g2 d3 g3 bb3]:3.5 r:.5", 27, level=0.44)
    s.beat("tambourine", "..o...oo", 20, 7, level=0.2)
    s.beat("frame_drum", "x...x...", 20, 7, level=0.18)

    # 29-32: and the door stays open
    p(
        "guitar",
        "p [c3 g3 c4 eb4]!:4 | [g2 d3 g3 bb3]!:4 | > [d3 a3 c4 f#4]!:4 | pp [g2 d3 g3 bb3 d4]!:4",
        29,
        level=0.44,
    )
    p("clarinet", "p < (eb4:1 g4 c5:2 | > bb4:1 a4 g4:2 | pp a4:2 c5:1 a4 | > g4:3.5) r:.5", 29, level=0.4)
    p("cellos", legato("ppp < c3:4 | d3 | > d3 | g2:3.5 r:.5"), 29)

    s.trim |= {"guitar": -10, "violins": -5, "violas": -1, "cellos": 0, "clarinet": -4, "horn": -3, "basses_pizz": -4}  # fmt: skip
    s.dynamics(
        [(0, 1), (4, 0.9), (11, 0.9), (12, 0.75), (19, 0.75), (20, 0.6), (28, 0.58), (29, 0.95), (32, 0.95)]
    )
