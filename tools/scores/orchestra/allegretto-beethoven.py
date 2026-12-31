"""The Allegretto of the Seventh: one rhythm that walks from the first bar to the last, and the second time somebody sings over it. What the band says of its own
is three notes that come down, E D C, in the only silences of the tune.

Who plays, and why. They are those of the symphony. Clarinet, horn and bassoon: a single chord of theirs opens the movement and closes it. Violas, cellos and
double basses: the march, that there begins with them alone, in the dark. Cellos: when the tune comes back they leave the march and sing against it, that is
the idea of Beethoven that everybody remembers (the line is ours). Violins: he keeps them quiet until the end, and so do we. Timpani: in A and E, as his."""

from bt.band import legato

HALL = 2.6
ROUND = (52, 4)
WHY = "It is a march that comes nearer and goes away, always over the same steps. The chord that closes it is for the last time only."
CODA = "ours"

# bar by bar: the double basses, the cellos and the violas; two chords in a bar where the harmony moves
AM, E, C, G, B = (
    ("a1", "a2", "[e3 c4]"),
    ("e2", "e2", "[g#3 b3]"),
    ("c2", "c3", "[g3 c4]"),
    ("g1", "g2", "[g3 b3]"),
    ("b1", "b2", "[f#3 d#4]"),
)
EG, GB, BD = ("g#1", "g#2", "[e3 b3]"), ("b1", "b2", "[g3 d4]"), ("d2", "d3", "[f#3 b3]")
ONE = [AM, EG, E, AM, AM, C, GB, C]
TWO = [C, B, (BD, E), AM, AM, (EG, AM), E, AM]


def write(s, _):
    p = s.play

    def march(line, at, who, level):
        """Long, short, short; long, long: nobody ever plays anything else"""
        for k, inst in enumerate(("basses", "cellos", "violas")):
            if inst not in who:
                continue
            out = []
            for i, x in enumerate(line):
                a, b = (x[0][k], x[1][k]) if isinstance(x[0], tuple) else (x[k], x[k])
                out.append(
                    f"{a}:.9 r:.1 {b}:.3 r:.2 {b}:.3 r:.2" if i % 2 == 0 else f"{a}:.8 r:.2 {b}:.8 r:.2"
                )
            p(inst + who[inst], "pp < " + out[0] + " | p " + " | ".join(out[1:]), at, level=level)

    # 0-3: one chord of the wind, and the steps far away
    p("clarinet", "pp < e4:1~ mp > e4:2~ pp e4:.8 r:.2", 0)
    p("horn", "pp < a3:1~ mp > a3:2~ pp a3:.8 r:.2", 0)
    p("bassoon", "pp < c3:1~ mp > c3:2~ pp c3:.8 r:.2", 0)
    march([AM, E], 2, {"basses": "_pizz", "cellos": "_pizz"}, 0.5)

    # 4-19: the march, from below
    low = {"basses": "", "cellos": "", "violas": ""}
    march(ONE + TWO, 4, low, 0.62)
    p("clarinet", "r:1 pp (e4:.5 d4 | > c4:.8) r:1.2", 11)
    p("clarinet", "r:1 pp (e4:.5 d4 | > e4:.8) r:1.2", 19)

    # 20-27: once more, and a bassoon that does not walk
    march(TWO, 20, low, 0.62)
    p(
        "bassoon",
        "pp < (e3:2 | p d#3 | d3:1 e3 | > c3:1.8) r:.2 | pp < (c3:1 d3 | p b2 c3 | > b2:2 | a2:.9) r:1.1",
        20,
    )
    p("clarinet", "r:1 pp (e4:.5 d4 | > c4:.8) r:1.2", 27)

    # 28-43: the cellos sing. The steps are only touched
    far = {"basses": "_pizz", "violas": "_pizz"}
    march(ONE + TWO, 28, far, 0.42)
    p(
        "cellos",
        legato("""pp < c4:1 b3:.5 a3 | p g#3:1 b3 | d4 c4:.5 b3 | > c4:1 a3 | < a3:.5 b3 c4 d4 | mp e4:1 g3 | b3 d4:.5 b3 | > c4:1 d4:.5 e4
     | p < e4:1 c4 | mp d#4 b3 | > d4 b3:.5 d4 | c4:1 e4 | e4:.5 d4 c4 b3 | > b3:1 c4 | d4 b3 | p a3 b3:.5 c4"""),
        28,
    )
    p("horn", "ppp < (e3:2 | pp e3 | e3 | > e3:1.8) r:.2 | ppp < (e3:2 | pp g3 | g3 | > g3:1.8) r:.2", 28)
    p("violas", legato("ppp < g3:2 | pp f#3 | f#3:1 g#3 | a3:2 | < a3 | b3:1 a3 | g#3:2 | > a3:1.8 r:.2"), 36)

    # 44-51: now the violins as well
    march(TWO, 44, {"basses": ""}, 0.6)
    march(TWO, 44, {"violas": ""}, 0.56)
    p(
        "violins",
        legato("pp < e5:2 | p f#5:1 d#5 | d5:2 | c5:1 e5 | mp e5:2 | > d5:1 c5 | d5 b4 | p a4:1.8 r:.2"),
        44,
    )
    p(
        "cellos",
        legato(
            "p < c4:1 e4 | mp d#4:.5 c#4 b3:1 | d4 b3 | c4 a3 | mf < e4:.5 d4 c4 b3 | > b3:1 a3 | g#3 b3 | p a3:1.8 r:.2"
        ),
        44,
    )
    p(
        "bassoon",
        "pp < (c3:2 | p b2 | d3:1 e3 | a2:1.8) r:.2 | p < (a2:2 | mp g#2:1 a2 | > e3:2 | p a2:1.8) r:.2",
        44,
    )
    p("horn", "pp < (g3:2 | p f#3 | f#3:1 g#3 | e3:1.8) r:.2 | p < (e3:2 | mp e3 | > e3 | p e3:1.8) r:.2", 44)
    p(
        "timpani",
        "pp a2:1 a2:.5 a2 | r:2 | e2:1 e2:.5 e2 | a2:1 a2 | p a2:1 a2:.5 a2 | e2:1 a2 | e2:1 e2:.5 e2 | a2:1 r",
        44,
        level=0.36,
    )

    # 52-55: the steps go away, and that chord again
    march([AM, E], 52, {"basses": "_pizz", "cellos": "_pizz"}, 0.5)
    p("clarinet", "pp < e4:1~ mp > e4:2.6 r:.4", 54)
    p("horn", "pp < a3:1~ mp > a3:2.6 r:.4", 54)
    p("bassoon", "pp < c3:1~ mp > c3:2.6 r:.4", 54)
    p("basses_pizz", "p a1:2", 54, level=0.4)

    s.trim |= {
        "basses_pizz": -6,
        "cellos_pizz": -4,
        "violas_pizz": -2,
        "violins": -7,
        "clarinet": -5,
        "horn": -5,
        "bassoon": -4,
        "violas": -1,
    }
    s.dynamics([(0, 0.8), (4, 0.72), (8, 0.92), (28, 0.95), (43, 0.92), (44, 0.8), (51, 0.85), (52, 0.95)])
