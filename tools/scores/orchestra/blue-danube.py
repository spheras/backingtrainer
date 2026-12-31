"""The Blue Danube: a river before the sun comes up, a room where somebody begins to dance, and at the end everybody. What the band says of its own is three
notes that come down by step, that the oboe has when the flute rests on a long one.

Who plays, and why. They are those of the orchestra of Strauss. Violins that tremble and a horn: it begins like that, with the river still dark. Plucked double
basses on the one, and plucked violas on the two and the three: that is how he makes people dance. Cellos: they sing under the tune, as they do in all
his waltzes. Harp: he wrote one here, for the water. Bassoon: it takes the song from the cellos the second time. Triangle, drum and timpani: the ball."""

from bt.band import legato

HALL = 2.2
ROUND = (68, 4)
WHY = "A waltz is danced until one is tired. The tune ends in bar 68, on its own note; the four bars after it are for the last time only."
CODA = "ours"

F, C7, BB, GM = ("f2", "[a3 c4 f4]"), ("c2", "[g3 bb3 e4]"), ("bb1", "[bb3 d4 f4]"), ("g2", "[g3 bb3 d4]")
FA, FC, CG, CE, F7 = ("a2", F[1]), ("c2", F[1]), ("g2", C7[1]), ("e2", C7[1]), ("a2", "[a3 c4 eb4]")
BD, GB = ("d2", BB[1]), ("bb1", GM[1])
# the same chords for the violins, that have nothing below A
HIGH = {C7[1]: "[bb3 e4 g4]", GM[1]: "[bb3 d4 g4]", "[g3 d4 g4]": "[d4 g4]"}
FIRST = [F, FA, F, FC, F, FA, C7, CG, C7, CE, C7, CG, C7, CE, C7, F]
GN = ("g2", "[g3 d4 g4]")  # the tune passes over a B natural
SECOND = [F, FA, F, FC, F7, BB, BD, BB, GM, GB, GN, FC, FC, FC, C7, F]


def write(s, _):
    p = s.play
    bars = " | ".join

    def dance(line, at, bass=0.5, after=0.34, who="violas_pizz"):
        p("basses_pizz", "p " + bars(f"{b}:1 r:2" for b, _ in line), at, level=bass)
        p(who, "p " + bars(f"r:1 {c}!:.6 r:.4 {c}!:.6 r:.4" for _, c in line), at, level=after)

    # 0-3: the river, before dawn
    p("violins_tremolo", "ppp < a4:3 | bb4:3 | pp a4:3 | > g4:2.8 r:.2", 0, level=0.6)
    p("violas_tremolo", "ppp < f4:3 | f4:3 | pp f4:3 | > e4:2.8 r:.2", 0, level=0.6)
    p("horn", "pp < (c3:1 f3 a3 | c4:3 | > a3:2.8) r:.2", 0)
    p("harp", "r:3 | r | r | p r:.5 c3 g3 bb3 c4 e4", 0, level=0.4)

    # 4-19: somebody begins to dance, and a cello that thinks aloud
    dance(FIRST, 4)
    p(
        "cellos",
        legato("""pp < f3:3 | a3 | c4 | > a3:2 bb3:1 | < c4:3 | p a3:2 g3:1 | > bb3:3 | g3:2.8 r:.2
     | pp < e3:3 | g3 | bb3 | > g3:2 a3:1 | < bb3:3 | p d4:2 c4:1 | > bb3:3 | a3:2.8 r:.2"""),
        4,
    )
    p("harp", "p [f3 a3 c4 f4]!:3 | r | r | r", 4, level=0.36)
    p("harp", "p [c3 g3 bb3 e4]!:3 | r | r | r", 12, level=0.36)

    # 20-35: the violins open the window
    dance(SECOND, 20)
    p(
        "violins",
        legato("""pp < c4:3 | a4 | a4:2 g4:1 | a4:3 | p < a4 | bb4 | > bb4:2 a4:1 | g4:3
     | < d4 | bb4:3 | g4:3 | mp c5 | > c5 | a4:2 g4:1 | bb4:2 g4:1 | p f4:1.8 r:1.2"""),
        20,
    )
    p(
        "cellos",
        legato("""pp < f3:3 | c3 | f3 | a3:3 | p c4 | > d4 | bb3 | d4:2 c4:1
     | bb3:3 | g3 | d3 | < c3 | mp f3 | > a3:2 bb3:1 | g3:2 e3:1 | p f3:1.8 r:1.2"""),
        20,
    )
    p("oboe", "r:1 pp < (bb4:1 a4 | > g4:.9) r:2.1 | p r:1 (d5:1 c5 | > a4:.9) r:2.1", 29)

    # 36-51: again, with the water. Now it is a bassoon that sings
    s.add(
        "harp",
        s.harmony("F F F F F F C7 C7 C7 C7 C7 C7 C7 C7 C7 F".replace(" ", " | "), 36).arpeggio(
            41, 74, "0 2 3 5 4 3"
        ),
        level=0.36,
    )
    p("basses_pizz", "p " + bars(f"{b}:1 r:2" for b, _ in FIRST), 36, level=0.5)
    p(
        "violins_pizz",
        "p " + bars(f"r:1 {c}!:.6 r:.4 {c}!:.6 r:.4" for c in (HIGH.get(x, x) for _, x in FIRST[8:])),
        44,
        level=0.34,
    )
    p(
        "bassoon",
        """pp < (c3:2 d3:1 | f3:3 | p a3:2 g3:1 | > f3:2.8) r:.2 | pp < (a3:2 g3:1 | f3:3 | p e3:2 f3:1 | > g3:2.8) r:.2
     | pp < (g3:2 a3:1 | bb3:3 | p g3:2 f3:1 | > e3:2.8) r:.2 | pp < (e3:2 f3:1 | g3:3 | p bb3:2 g3:1 | > f3:2.8) r:.2""",
        36,
    )
    p("violas", legato("ppp < g3:3 | g3 | pp e4 | > e4 | < e4 | p f4 | > e4 | c4:2.8 r:.2"), 44)
    s.beat("triangle", "x.....", 44, 8, level=0.24)

    # 52-67: the ball
    dance(SECOND, 52, 0.58, 0.44)
    p(
        "violins_pizz",
        "p " + bars(f"r:1 {c}!:.6 r:.4 {c}!:.6 r:.4" for c in (HIGH.get(x, x) for _, x in SECOND)),
        52,
        level=0.36,
    )
    s.beat("triangle", "..x.x.", 52, 15, level=0.3)
    s.beat("snare_tap", "..o.o. | ..o.oo", 52, 15, level=0.26)
    s.beat("bass_drum", "x.....", 52, 15, level=0.2)
    p("timpani_roll", "ppp < c3:2.9 r:.1", 51)
    p(
        "violins",
        legato("""p < a4:3 | c5 | a4:2 g4:1 | a4:3 | mp < c5 | mf d5 | > bb4:2 a4:1 | mp bb4:3
     | < bb4 | mf bb4:2 a4:1 | g4:3 | < c5 | mf c5 | > c5:2 bb4:1 | mp bb4:2 e4:1 | p f4:2.6 r:.4"""),
        52,
    )
    p(
        "cellos",
        legato("""p < f3:3 | a3 | c4 | a3:3 | mp < eb4 | mf d4 | > bb3 | d4:2 c4:1
     | mp < bb3:3 | d4 | mf g3 | c4 | > a3 | a3:2 bb3:1 | mp g3:2 e3:1 | p f3:2.6 r:.4"""),
        52,
    )
    p(
        "horn",
        "pp < (c3:3 | f3 | p a3 | > c4:2.8) r:.2 | p < (c4:3 | mp bb3 | > f3 | d3:2.8) r:.2 | p < (d3:3 | bb3 | g3 | mp a3 | > f3 | f3:2 e3:1 | g3:2 bb3:1 | p a3:2.6) r:.4",
        52,
    )
    p("oboe", "r:1 p < (bb4:1 a4 | > g4:.9) r:2.1 | mp r:1 (d5:1 c5 | > a4:.9) r:2.1", 61)
    p("timpani", "mp c3:1 r:2 | f2:1 r:2", 66, level=0.5)

    # 68-71: the last couple
    p("oboe", "p (c5:1 bb4 a4 | > g4 f4 e4 | f4:.8) r:2.2", 68)
    p("harp", "p f2:.5 c3 f3 a3 c4 f4 | c3 g3 bb3 e4 g4 bb4 | p [f2 c3 f3 a3 c4 f4]!:3 | r", 68, level=0.4)
    p("basses_pizz", "p f2:1 r:2 | c2:1 r:2 | f2:1 r:2 | mp f1:1 r:2", 68, level=0.55)
    p(
        "violas_pizz",
        "p r:1 [a3 c4 f4]:.6 r:.4 [a3 c4 f4]:.6 r:.4 | r:1 [g3 bb3 e4]:.6 r:.4 [g3 bb3 e4]:.6 r:.4 | r:3 | mp [a3 c4 f4]:1 r:2",
        68,
        level=0.4,
    )
    p("violins_pizz", "r:3 | r | r | mp [a4 c5 f5]:1 r:2", 68, level=0.5)

    s.trim |= {"harp": -4, "violins": -5, "horn": -4, "oboe": -5, "bassoon": -2, "cellos": -2}
    s.dynamics([(0, 0.95), (20, 0.92), (36, 0.92), (51, 0.85), (52, 0.76), (67, 0.8), (68, 0.95)])
