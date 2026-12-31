"""Habanera: a rhythm of Havana that never changes, a square that listens and pretends not to, and at the end cannot help singing. What the band says of its
own is that rhythm, four notes, G D B D, and nobody ever takes it away: it is so in the opera, from the first bar to the last. What changes is who is around.

Who plays, and why. Plucked cellos: they have the rhythm, alone, as in the opera. Plucked violins and violas: the guitars of the square. Clarinet and bassoon:
they go down by half steps with her, below. Tambourine and triangle: when the key turns to major and it is danced. Choir: in the opera the people of the square
sing the refrain with Carmen, and it is they who say the last word, “beware!”."""

from bt.band import legato

HALL = 1.9
ROUND = (36, 4)
WHY = "Carmen sings two verses with the same tune, each with its refrain. The four bars after the second one are for the last time only."
CODA = "ours"
GUESTS = {
    "choir": dict(
        at=28,
        under=2,
        swell=[(28, 0.5), (31, 0.65), (34, 0.9), (36, 0.9), (38, 0.8), (40, 1)],
        lines=[
            (
                -0.35,
                "d5:2 | d5:2 | d5:1.8 r:.2 | e5:2 | e5:2 | d5:1.9 r:.1 | c5:1.9 r:.1 | b4:.6 r:.4 b4:.8 r:.2 | r:2 | r | r | b4:.7 r:1.3",
            ),
            (
                0.35,
                "g4:2 | g4:2 | g4:1.8 r:.2 | a4:2 | a4:2 | f#4:1.9 r:.1 | f#4:1.9 r:.1 | g4:.6 r:.4 g4:.8 r:.2 | r:2 | r | r | g4:.7 r:1.3",
            ),
            (
                -0.15,
                "b3:2 | d4:2 | b3:1.8 r:.2 | c4:2 | c4:2 | c4:1.9 r:.1 | a3:1.9 r:.1 | d4:.6 r:.4 d4:.8 r:.2 | r:2 | r | r | d4:.7 r:1.3",
            ),
            (
                0.15,
                "g3:2 | g3:2 | g3:1.8 r:.2 | e3:2 | a2:2 | d3:1.9 r:.1 | d3:1.9 r:.1 | g3:.6 r:.4 g2:.8 r:.2 | r:2 | r | r | g2:.7 r:1.3",
            ),
        ],
    )
}

M, G, D, A = (
    "g2:.75 d3:.25 bb3:.5 d3",
    "g2:.75 d3:.25 b3:.5 d3",
    "d2:.75 a2:.25 c3:.5 a2",
    "a2:.75 e3:.25 c4:.5 e3",
)
CD = "c3:.75 g2:.25 d3:.5 a2"
VERSE = [M, M, M, D, D, D, D, M, M, M, M, D, D, D, D, G]
REFRAIN = [G, G, G, A, A, D, CD, G, G, G, G, A, A, D, D, G]


def write(s, _):
    p = s.play
    bars = " | ".join
    PLUCK = {M: "[g3 bb3 d4]", G: "[g3 b3 d4]", D: "[a3 c4 d4]", A: "[a3 c4 e4]", CD: "[g3 c4 d4]"}

    HIGH = {M: "[bb3 d4 g4]", G: "[b3 d4 g4]", D: "[c4 d4 f#4]", A: "[c4 e4 a4]", CD: "[c4 d4 f#4]"}
    ROOT = {G: "g1:1 r", D: "d2:1 r", A: "a1:1 r", CD: "c2:1 r"}

    def guitars(line, at, inst, level):
        """The second half of each beat, that is where the hips are"""
        of = HIGH if inst == "violins_pizz" else PLUCK
        p(inst, "p " + bars(f"r:.5 {of[x]} r {of[x]}" for x in line), at, level=level)

    # The rhythm, from the beginning to the end
    p("cellos_pizz", "p " + bars([M, M, M, D] + VERSE), 0, level=0.56)
    p("cellos_pizz", "mp " + bars(REFRAIN), 20, level=0.58)
    p("cellos_pizz", "p " + bars([G, G, G]) + " | mf g2:.5 r:1.5", 36, level=0.52)

    # 4-11: she, and the rhythm. A guitar in a corner
    guitars(VERSE[4:8], 8, "violas_pizz", 0.3)

    # 12-19: somebody goes down the stairs with her, by half steps
    guitars(VERSE[8:15], 12, "violas_pizz", 0.34)
    p(
        "clarinet",
        "pp < (d4:1 c#4 | c4 b3) | (bb3:2 | p a3:1.8) r:.2 | pp < (a3:1 bb3 | b3 c4 | p > d4:2 | b3:1.7) r:.3",
        12,
    )
    p(
        "bassoon",
        "pp < (g3:1 f#3 | f3 e3) | (eb3:2 | p d3:1.8) r:.2 | pp (f#3:2 | g3 | > a3 | g3:1.7) r:.3",
        12,
    )

    # 20-27: the sun comes out, and it is danced
    guitars(REFRAIN[:8], 20, "violins_pizz", 0.4)
    guitars(REFRAIN[:8], 20, "violas_pizz", 0.3)
    p(
        "basses_pizz",
        "p " + bars(ROOT[x] for x in REFRAIN[:8]),
        20,
        level=0.44,
    )
    s.beat("tambourine", "x..oo.o.", 20, 8, level=0.36)
    s.beat("triangle", "..o...o.", 20, 8, level=0.36)
    p(
        "clarinet",
        "pp < (d4:2 | g4 | b4 | > e4:1.8) r:.2 | pp < (e4:2 | f#4 | p g4:1 f#4 | > g4:1.7) r:.3",
        20,
    )

    # 28-35: the square sings
    guitars(REFRAIN[8:15], 28, "violins_pizz", 0.44)
    guitars(REFRAIN[8:15], 28, "violas_pizz", 0.36)
    p(
        "basses_pizz",
        "mp " + bars(ROOT[x] for x in REFRAIN[8:]),
        28,
        level=0.5,
    )
    s.beat("tambourine", "x..oo.o.", 28, 7, level=0.46)
    s.beat("triangle", "..o...o.", 28, 7, level=0.42)
    p(
        "violins",
        legato("pp < b4:2 | g5 | p b5 | > a5:2 | pp < e5:2 | mp f#5 | a5:1 > f#5 | p g5:1.7 r:.3"),
        28,
    )
    p("horn", "pp < (d4:2 | b3 | d4 | c4:1.8) r:.2 | pp < (e4:2 | d4 | mp c4 | > b3:1.7) r:.3", 28)
    p("violins_pizz", "mp [d4 g4 b4]:.5 r [d4 g4 b4] r", 35, level=0.5)

    # 36-39: she goes away, and the rhythm goes with her; and the square says the last word
    s.beat("tambourine", "x..oo.o.", 36, 3, level=0.26)
    p("clarinet", "pp (d4:1 c#4 | c4 b3 | > bb3 a3:.8) r:.2", 36)
    p("violins_pizz", "mf [d4 g4 b4]:.5 r:1.5", 39, level=0.6)
    p("basses_pizz", "mf g1:.5 r:1.5", 39, level=0.6)
    s.beat("tambourine", "x.......", 39, 1, level=0.4)

    s.trim |= {"violins": -8, "clarinet": -4, "bassoon": -4, "horn": -4}
    s.dynamics([(0, 0.95), (20, 0.9), (28, 0.68), (35, 0.68), (36, 0.9), (39, 0.9)])
