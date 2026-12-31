"""La donna è mobile: an inn by a river, a duke who sings without a care, and an orchestra that plays the big guitar for him. What the band says of its own is a
bassoon that laughs under its breath, G B D, up and down the chord.

Who plays, and why. They are those of Verdi. Double basses and cellos, plucked, on the one, violins and violas, plucked, on the two and the three: that guitar
is his, and it does not stop in the whole song. Bassoon: whoever is listening knows how the story ends, and the bassoon says so. Clarinet and horn: they
hold the chords when the voice goes up, as his wind does. Bowed strings, timpani and trombone: only in the last refrain, for the high note."""

from bt.band import legato

HALL = 1.7
LOUDNESS = -20.5
ROUND = (52, 4)
WHY = "The duke sings two verses here, and in the opera he comes back to it as he walks away. The four bars after the last note are for the last time only."
CODA = "ours"

G, GB, GD = ("g2", "[g3 b3 d4]"), ("b2", "[g3 b3 d4]"), ("d3", "[g3 b3 d4]")
D7, DA, DF = ("d2", "[f#3 c4 d4]"), ("a2", "[f#3 c4 d4]"), ("f#2", "[a3 c4 d4]")
D, A7, AC = ("d2", "[f#3 a3 d4]"), ("a2", "[g3 c#4 e4]"), ("c#3", "[g3 a3 e4]")
C, EM = ("c3", "[g3 c4 e4]"), ("e2", "[g3 b3 e4]")
VERSE = [G, DA, D7, G, G, D, A7, D7]
REFRAIN = [D7, DF, G, EM, GB, C, D7, G]
HIGH = {
    G[1]: "[b3 d4 g4]",
    D7[1]: "[a3 c4 f#4]",
    DF[1]: "[a3 c4 f#4]",
    D[1]: "[a3 d4 f#4]",
    A7[1]: "[a3 c#4 e4]",
    C[1]: "[c4 e4 g4]",
    EM[1]: "[b3 e4 g4]",
}


def write(s, _):
    p = s.play
    bars = " | ".join

    def guitar(line, at, level=0.5, high=False):
        p("cellos_pizz", "p " + bars(f"{x[0]}:.5 r:1" for x in line), at, level=level)
        p("basses_pizz", "p " + bars(f"{x[0]}:.5 r:1" for x in line), at, level=level * 0.7)
        p("violas_pizz", "p " + bars(f"r:.5 {x[1]} {x[1]}" for x in line), at, level=level * 0.72)
        if high:
            p(
                "violins_pizz",
                "p " + bars(f"r:.5 {HIGH[x[1]]} {HIGH[x[1]]}" for x in line),
                at,
                level=level * 0.7,
            )

    # 0-3: the big guitar, and it stops: Verdi makes everybody wait before the voice
    guitar([G, C, GD], 0, 0.54, True)
    p("cellos_pizz", "mp d2:.5 r:1", 3, level=0.5)
    p("violas_pizz", "mp [f#3 c4 d4]:.5 r:1", 3, level=0.42)

    # 4-19: the duke. The second time the bassoon laughs
    guitar(VERSE + VERSE, 4)
    p(
        "bassoon",
        """p g2:.5. b2. d3. | c3:.5. a2. f#2. | d3:.5. c3. a2. | b2:.5. d3. r | g2:.5. b2. d3. | (f#3:.5 d3. a2.) | c#3:.5. e3. a2. | d3:.5. r:1""",
        12,
    )

    # 20-27: it goes up, and somebody holds the chords
    guitar(REFRAIN, 20, 0.52, True)
    p("clarinet", "pp < (f#4:3 | p > g4:2.8) r:.2 | pp < (g4:1.5 | mp g4 | > f#4:1 e4:.5 | d4:1.3) r:.2", 20)
    p("horn", "ppp < (c4:3 | pp > b3:2.8) r:.2 | ppp < (d4:1.5 | p c4 | > c4 | b3:1.3) r:.2", 20)

    # 28-43: the second verse. A cello that believes him, and a bassoon that does not
    guitar(VERSE + VERSE, 28)
    p("cellos", legato("pp < d3:1.5 | f#3 | a3 | > g3:1.3 r:.2 | < b3:1.5 | p a3 | > g3 | f#3:1.3 r:.2"), 28)
    p(
        "bassoon",
        """p g2:.5. b2. d3. | c3:.5. a2. f#2. | d3:.5. c3. a2. | b2:.5. d3. r | g3:.5. d3. b2. | (f#3:.5 d3. a2.) | c#3:.5. e3. a2. | d3:.5. c3. a2.""",
        36,
    )
    p(
        "violins",
        legato("ppp < b4:1.5 | c5 | c5 | > b4:1.3 r:.2 | ppp < d5:1.5 | pp a4 | > a4 | f#4:1.3 r:.2"),
        36,
    )

    # 44-51: everybody, up to the high note
    guitar(REFRAIN[:7], 44, 0.6, True)
    p("violins", legato("p < f#4:1.5 | a4 | mp g4 | b4 | < b4 | mf g4 | > f#4"), 44)
    p("violas", legato("p < c4:1.5 | c4 | mp d4 | e4 | < d4 | mf e4 | > c4"), 44)
    p("cellos", legato("p < d3:1.5 | f#3 | mp g3 | e3 | < b3 | mf c4 | > a3"), 44)
    p("clarinet", "pp < (f#4:3 | mp > g4:2.8) r:.2 | p < (g4:1.5 | mf g4 | > f#4:1.3) r:.2", 44)
    p("horn", "pp < (c4:3 | p > b3:2.8) r:.2 | p < (d4:1.5 | mp c4 | > c4:1.3) r:.2", 44)
    p("trombone", "ppp < (d3:3 | p > e3:2.8) r:.2 | pp < (b2:1.5 | mp c3 | > d3:1.3) r:.2", 44)
    p("timpani_roll", "ppp < d3:1.4 r:.1 | r:1.5", 50)
    s.beat("triangle", "x.....", 44, 7, level=0.24)

    # 51-55: and he goes off along the river
    guitar([G], 51, 0.6, True)
    p("timpani", "mp g2:.5 r:1", 51, level=0.44)
    guitar([D7, G, D7], 52, 0.46, True)
    p("bassoon", "p d3:.5. f#3. a3. | g3:.5. d3. b2. | a2:.5. d3. f#2. | g2:.5. r:1", 52)
    p("cellos_pizz", "mp g2:.5 r:1", 55, level=0.56)
    p("basses_pizz", "mp g1:.5 r:1", 55, level=0.5)
    p("violas_pizz", "mp [g3 b3 d4]:.5 r:1", 55, level=0.5)
    p("violins_pizz", "mp [b3 d4 g4]:.5 r:1", 55, level=0.5)

    s.trim |= {
        "violins": -6,
        "violas": -4,
        "clarinet": -5,
        "horn": -5,
        "trombone": -6,
        "cellos": -3,
        "bassoon": -2,
        "bassoon_short": -6,
        "basses_pizz": -2,
    }
    s.dynamics([(0, 0.95), (20, 0.9), (28, 0.94), (43, 0.88), (44, 0.76), (51, 0.8), (52, 0.95)])
