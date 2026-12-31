"""The waltz of Sleeping Beauty: a village dances with garlands for a girl who is sixteen today, and nobody looks at the door. What the band says of its own
is a garland: four notes that climb, Bb C D E, that the oboe hangs where the flute holds its note.

Who plays, and why. They are those of the ballet. Horn and bassoon, short: in this waltz it is the wind that says the two and the three, and not only the strings.
Cellos: Tchaikovsky never leaves them without something to sing. Clarinet, low: the shadow under the tune the second time it is said. Harp: it is the instrument
of his ballets, and of whatever has a fairy in it. Violins: they wait for the last round of the dance. Triangle, timpani and a drum: it is danced in a square."""

from bt.band import legato

HALL = 2.3
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a dance, and whoever dances asks for it again. The tune ends in bar 68, on its own note; the four bars after it are for the last time only."
CODA = "ours"

F, FA, FC = ("f2", "c4", "a3"), ("a2", "c4", "a3"), ("c2", "c4", "a3")
CE, DM, C7, CG = ("e2", "c4", "g3"), ("d2", "d4", "a3"), ("c2", "bb3", "g3"), ("g2", "bb3", "e3")
D7, DF, GM, G7 = ("d2", "c4", "f#3"), ("f#2", "c4", "a3"), ("g2", "bb3", "g3"), ("g2", "b3", "f3")
BB, BG = ("bb1", "d4", "bb3"), ("bb1", "d4", "g3")
ONE = [F, CE, DM, C7, CG, DF, GM, C7, FA, G7, C7, CG, BB, GM, D7, C7]
TWO = [F, CE, DM, C7, GM, D7, GM, BB, FC, BG, FC, F, GM, C7, F, FC]


def write(s, _):
    p = s.play
    bars = " | ".join

    def dance(line, at, who, bass=0.5, after=0.36):
        p("basses_pizz", "p " + bars(f"{x[0]}:1 r:2" for x in line), at, level=bass)
        for k, inst in enumerate(who, 1):
            p(inst, "p " + bars(f"r:1 {x[k]}:.5 r {x[k]}:.5 r" for x in line), at, level=after)

    # 0-3: the garlands
    p(
        "harp",
        "p f2:.5 c3 f3 a3 c4 f4 | bb2 f3 bb3 d4 f4 bb4 | c3 f3 a3 c4 f4 a4 | c3 g3 bb3 c4 e4 g4",
        0,
        level=0.44,
    )
    p("violas", "ppp < (a3:3 | bb3 | pp c4 | > bb3:2.8) r:.2", 0)
    p("oboe", "r:3 | r | pp r:1 (a4:1 bb4 | > c5:1.8) r:1.2", 0)

    # 4-19: it begins with the wind
    dance(ONE, 4, ("horn_short", "bassoon_short"))
    p(
        "cellos",
        legato("""pp < a3:3 | g3 | a3 | > g3:2.8 r:.2 | < bb3:3 | c4 | d4 | > bb3:2.8 r:.2
     | < a3:3 | p b3 | > bb3 | g3:2.8 r:.2 | pp < f3:3 | g3 | > d3 | e3:2.8 r:.2"""),
        4,
    )
    p("oboe", "r:1 pp < (bb4:1 c5 | d5 > e5:.8) r:1.2", 10)

    # 20-35: the strings pluck, and a clarinet goes below
    dance(TWO, 20, ("violins_pizz", "violas_pizz"))
    p(
        "clarinet",
        """pp < (a3:3 | g3 | a3 | > bb3:2.8) r:.2 | pp < (bb3:3 | c4 | d4 | > f4:2.8) r:.2
     | p (f4:3 | > d4 | f4 | f4:2.8) r:.2 | pp < (d4:3 | > c4 | a3:2.8) r:3.2""",
        20,
    )
    p("harp", "p r:.5 f3 a3 c4 f4 a4 | c5:1 r:2", 34, level=0.4)

    # 36-51: again, under the harp; two winds talk
    s.add(
        "harp",
        s.harmony(
            "F | C/E | Dm | C7 | C7/G | D7/F# | Gm | C7 | F/A | G7 | C7 | C7/G | Bb | Gm | D7 | C7", 36
        ).arpeggio(41, 74, "0 2 3 5 4 3"),
        level=0.36,
    )
    p("basses_pizz", "p " + bars(f"{x[0]}:1 r:2" for x in ONE), 36, level=0.5)
    p("oboe", "r:1 pp < (bb4:1 c5 | d5 > e5:.8) r:1.2", 42)
    p(
        "bassoon",
        """pp < (a2:2 c3:1 | e3:2 c3:1 | d3:2 f3:1 | > e3:2 c3:.8) r:.2 | pp < (c3:2 e3:1 | f#3:2 d3:1 | > g3:2.8) r:.2 | r:3
     | pp < (f3:2 a3:1 | p b3:2 g3:1 | > e3:2 c3:1 | c3:1 d3 e3:.8) r:.2 | pp < (d3:2 f3:1 | p g3:3 | > c4:1 bb3 a3 | g3:2.8) r:.2""",
        36,
    )
    s.beat("triangle", "x.....", 44, 8, level=0.24)
    p("timpani_roll", "ppp < c3:2.9 r:.1", 51)

    # 52-67: the whole square
    dance(TWO, 52, ("horn_short", "bassoon_short"), 0.58, 0.42)
    dance(TWO, 52, ("violins_pizz", "violas_pizz"), 0.3, 0.42)
    p(
        "violins",
        legato(
            """p < c5:3 | g4 | a4 | bb4 | mp < d5 | c5 | d5 | mf f5 | > c5 | d5 | mf f5 | > a5 | mp d5 | > c5 | p a4:4 r:2"""
        ),
        52,
    )
    p(
        "cellos",
        legato(
            """p < a3:3 | g3 | f3 | g3 | mp < bb3 | c4 | bb3 | mf d4 | > c4 | d4 | mf c4 | > a3 | mp bb3 | > g3 | p a3:4 r:2"""
        ),
        52,
    )
    s.beat("triangle", "..x.x.", 52, 15, level=0.3)
    s.beat("bass_drum", "x.....", 52, 15, level=0.18)
    s.beat("snare_tap", "..o.o. | ..o.oo", 52, 15, level=0.24)
    p("timpani", "mp c3:1 r:2 | f2:1 r:2", 65, level=0.46)
    p("harp", "r:3 | mp r:.5 f3 a3 c4 f4 a4", 66, level=0.42)

    # 68-71: the last garland
    p(
        "harp",
        "p f2:.5 c3 f3 a3 c4 f4 | c3 g3 bb3 c4 e4 g4 | f2 c3 f3 a3 c4 f4 | [f2 c3 a3 c4 f4]!:3",
        68,
        level=0.42,
    )
    p("oboe", "p (a4:1 bb4 c5 | d5 e5:1.6) r:.4 | r:3", 68)
    p("basses_pizz", "p f2:1 r:2 | c2:1 r:2 | f2:1 r:2 | mp f1:1 r:2", 68, level=0.52)
    p("violins_pizz", "r:3 | r | r | mp [a4 c5 f5]:1 r:2", 68, level=0.5)
    p("violas_pizz", "r:3 | r | r | mp [a3 c4 f4]:1 r:2", 68, level=0.44)

    s.trim |= {
        "violins": -8,
        "bassoon_short": -7,
        "basses_pizz": -4,
        "timpani": -4,
        "oboe": -5,
        "clarinet": -2,
        "bassoon": -3,
        "cellos": -2,
        "harp": -4,
        "horn_short": -1,
    }
    s.dynamics([(0, 0.95), (20, 0.95), (36, 0.92), (51, 0.86), (52, 0.72), (66, 0.78), (68, 0.95)])
