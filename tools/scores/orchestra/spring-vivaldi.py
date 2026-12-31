"""Spring: a small orchestra in a room of Venice says everything twice, once with everybody and once from the next room, and there are birds in the window.
What the band says of its own is the birds: a D that bounces, and a B.

Who plays, and why. They are those of Vivaldi, and nobody else. Violins: they go a third below the tune, as his second violins do. Violas: they have that same
line when it is the echo. Cellos, double basses and a bassoon: the bass, that hardly leaves its note, as the pipes of the shepherds of the sonnet that he printed
with it. Harpsichord: the one that holds a baroque orchestra together. One violin alone: the birds, that in the concerto arrive just after this tune."""

HALL = 1.8
ROUND = (28, 2)
WHY = "In the concerto this tune is what always comes back between one scene and the next. The last echo is for the last time only."
CODA = "ours"

A = "g2 g2 g2 g2 | g2 g2 g2 g2 | g2 g2 g2 g2 | g2 g2 g2 g2 | g2 b2 a2 g2 | d3 a2 d2"
B = "g2 g2 a2 b2 | c3 b2 g2 g2 | g2 g2 a2 b2 | c3 b2 g2 g2 | c3 b2 g2 a2 | b2 g2 d3 d2"
BELOW_A = "g4:1 g4 g4 f#4:.5 g4 | b4:3 b4:.5 a4 | g4:1 g4 g4 f#4:.5 g4 | b4:3 b4:.5 a4 | g4:1 a4:.5 b4 a4:1 g4 | f#4:1.8 r:2.2"
BELOW_B = "b4:1 a4:.5 g4 a4:1 b4 | c5:1 b4:2 d4:1 | b4:1 a4:.5 g4 a4:1 b4 | c5:1 b4:2 d4:1 | c5:1 b4:2 a4:1 | g4:1 f#4:.5 e4 f#4:1.9 r:.1"
KEYS_A = "[g3 b3 d4]!:2 [g3 b3 d4] | [g3 b3 d4]!:2 [g3 b3 d4] | [g3 b3 d4]!:2 [g3 b3 d4] | [g3 b3 d4]!:2 [g3 b3 d4] | [g3 b3 d4]!:1 [g3 d4] [f#3 c4 d4] [g3 b3 d4] | [f#3 a3 d4]!:2.8 r:1.2"
KEYS_B = "[g3 b3 d4]!:2 [f#3 c4 d4]:1 [g3 b3 d4] | [g3 c4 e4]!:1 [g3 b3 d4]:3 | [g3 b3 d4]!:2 [f#3 c4 d4]:1 [g3 b3 d4] | [g3 c4 e4]!:1 [g3 b3 d4]:3 | [g3 c4 e4]!:1 [g3 b3 d4]:2 [f#3 c4 d4]:1 | [g3 b3 d4]!:2 [f#3 a3 d4]"


def write(s, _):
    p = s.play

    def bass(line, at, dyn, who, level):
        for inst in who:
            p(
                inst,
                f"{dyn} "
                + " | ".join(" ".join(f"{n}:.9 r:.1" for n in bar.split()) for bar in line.split(" | ")),
                at,
                level=level,
            )

    def birds(text, at, level=0.4):
        p("violin_short", text, at, level=level)

    # 0-1: the window
    p("harpsichord", "mp [g2 d3 g3 b3 d4]!:4 | [d2 a2 d3 f#3 c4]!:3 r:1", 0, level=0.42)
    birds("r:1 p d6:.25 d6 d6 d6 b5:.5 r r:1 | d6:.25 d6 b5:.5 r:.5 a5:.25 a5 f#5:.5 r:1.5", 0)

    # 2-7: everybody
    p("violins", "mp " + BELOW_A, 2)
    p("violas", "p d4:4 | d4:3.8 r:.2 | d4:4 | d4:3.8 r:.2 | (d4:2 f#4:1 d4) | d4:1.8 r:2.2", 2)
    bass(A, 2, "mp", ("cellos_short", "bassoon_short", "basses_short"), 0.52)
    p("harpsichord", "mp " + KEYS_A, 2, level=0.44)
    birds("r:2 p d6:.25 d6 b5:.5 r:1", 7)

    # 8-13: the same, from the next room
    p("violas", "pp " + BELOW_A, 8)
    bass(A, 8, "p", ("cellos_pizz",), 0.42)
    p("harpsichord", "p " + KEYS_A, 8, level=0.3)
    birds("r:2 pp b5:.25 b5 d6:.5 r:1", 13, 0.32)

    # 14-20: everybody, and the tune goes up
    p("violins", "mp " + BELOW_B + " | d4:1.8 r:2.2", 14)
    p(
        "violas",
        "p < d4:4 | (e4:1 d4:2.8) r:.2 | d4:4 | (e4:1 d4:2.8) r:.2 | mp (e4:1 d4:2 f#4:1) | (d4:2 a3:1.9) r:.1 | b3:1.8 r:2.2",
        14,
    )
    bass(B + " | g2 d2 g2", 14, "mp", ("cellos_short", "bassoon_short", "basses_short"), 0.55)
    p("harpsichord", "mp " + KEYS_B + " | [g2 d3 g3 b3]!:4", 14, level=0.44)
    birds("r:2 p d6:.25 d6 b5:.5 r:1", 20)

    # 21-24: the next room
    p("violas", "pp " + " | ".join(BELOW_B.split(" | ")[:4]), 21)
    bass(" | ".join(B.split(" | ")[:4]), 21, "p", ("cellos_pizz",), 0.42)
    p("harpsichord", "p " + " | ".join(KEYS_B.split(" | ")[:4]), 21, level=0.3)

    # 25-27: and everybody to close it
    p("violins", "mf " + " | ".join(BELOW_B.split(" | ")[4:]) + " | [d4 b4]:3.8 r:.2", 25)
    p("violas", "mp (e4:1 d4:2 f#4:1) | (d4:2 a3:1.9) r:.1 | b3:3.8 r:.2", 25)
    bass(
        "c3 b2 g2 a2 | b2 g2 d3 d2 | g2 g2 d2 g2",
        25,
        "mf",
        ("cellos_short", "bassoon_short", "basses_short"),
        0.58,
    )
    p("harpsichord", "mf " + " | ".join(KEYS_B.split(" | ")[4:]) + " | [g2 d3 g3 b3 d4]!:4", 25, level=0.46)

    # 28-29: the last echo
    p("violas", "pp (b3:1 a3:.5 b3 a3:1.9) r:.1 | b3:3.6 r:.4", 28)
    p("cellos", "pp (g3:2 f#3:1.9) r:.1 | g3:3.6 r:.4", 28)
    p("cellos_pizz", "p b2:1 g2 d2 r | g2:1 r:3", 28, level=0.42)
    p("harpsichord", "p [g3 b3 d4]!:2 [f#3 a3 d4]:2 | [g2 d3 g3 b3 d4]!:4", 28, level=0.32)
    birds("r:2 pp d6:.25 d6 b5:.5 r:1", 29, 0.3)

    s.trim |= {"violins": -3, "violas": -3, "harpsichord": -5, "bassoon_short": -4, "violin_short": -10}
    s.dynamics(
        [(0, 0.95), (2, 0.86), (8, 1), (14, 0.84), (20, 0.84), (21, 1), (25, 0.8), (27, 0.8), (28, 0.95)]
    )
