"""Silent Night: a guitar in a cold church, two voices, and the village that joins in. What the band says of its own is a call of the horn over the
valley, D G B D, the notes that a horn without valves has, and it comes down through the dominant.

Who plays, and why. Guitar: it was sung for the first time with one, on Christmas Eve of 1818, and it opens and closes. Strings, horn and organ: they
are what its composer gave it later, in a manuscript of about 1845, for two voices, choir, strings, two horns and organ. Clarinet: the second of
those two voices, that goes below the tune; there are no singers among these sounds, and it is the wind nearest to one. A bell, twice, at the end: that
of the church, when they go home."""

HALL = 2.9
ROUND = (52, 4)
WHY = "It is a hymn of six verses, and each one ends on its own note; the four bars after the second one are for the last time only."
CODA = "ours"  # the hymn ends with its verse


def write(s, _):
    p = s.play

    # 0-3: a guitar alone, and a horn far away
    p(
        "guitar",
        "mp g2:.5 d3 g3 b3 g3 d3 | g2:.5 d3 b3 d4 b3 g3 | d3:.5 a3 c4 f#4 c4 a3 | g2:.5 d3 g3 b3 g3:1",
        0,
        level=0.5,
    )
    p("horn", "pp < (d3:1.5 g3:.5 b3:1 | > d4:2.8) r:.2 | pp < (c4:1.5 a3:.5 f#3:1 | > g3:2.7) r:.3", 0)

    # 4-11: the first Christmas Eve: one voice and the guitar. A cello comes in under the second line
    p(
        "guitar",
        """p g2:.5 d3 g3 b3 g3 d3 | g2:.5 d3 g3 b3 d4 b3 | b2:.5 d3 g3 b3 g3 d3 | g2:.5 d3 b3 g3 d3:1
 | d3:.5 a3 d4 f#4 d4 a3 | a2:.5 f#3 c4 d4 c4 f#3 | b2:.5 g3 b3 d4 b3 g3 | g2:.5 d3 g3 b3:1.5""",
        4,
        level=0.5,
    )
    p("cellos", "pp < (d3:3 | p a2:2 c3:1 | b2:2 a2:1 | > g2:2.8) r:.2", 8)
    p("clarinet", "r:1 pp < (d4:.5 g4 b4:1 | p c5:2 > g4:.8) r:.2", 11)

    # 12-19: the violas under the child who sleeps
    p(
        "guitar",
        """p [c3 g3 e4]!:1.5 g3:.5 c4 e4 | e3:.5 g3 c4 e4 c4:1 | [d3 g3 d4]!:1.5 b3:.5 d4 b3 | g2:.5 d3 g3 b3 g3:1
 | [c3 g3 e4]!:1.5 g3:.5 c4 e4 | a2:.5 e3 a3 c4 a3:1 | [d3 b3 d4]!:1.5 g3:.5 b3 g3 | g2:.5 d3 b3 d4:1.5""",
        12,
        level=0.42,
    )
    p(
        "violas",
        "pp < (g3:2 e3:1 | p g3:2 a3:1 | b3:2 c4:1 | > b3:2 g3:1 | < e3:2 g3:1 | mp a3:2 c4:1 | > b3:2 a3:1 | p g3:2.8) r:.2",
        12,
    )
    p(
        "cellos",
        "pp < (c3:3 | p e3:2 c3:1 | d3:3 | > g2:2 b2:1 | < c3:2 b2:1 | mp a2:2 c3:1 | > d3:2 b2:1 | p g2:2.8) r:.2",
        12,
    )
    p(
        "basses",
        "pp < (c2:3 | p e2:3 | d2:3 | > g1:2.8) r:.2 | pp < (c2:3 | p a1:3 | > d2:3 | g1:2.8) r:.2",
        12,
    )

    # 20-27: it climbs, and the horn answers from the other side of the valley while the flute holds
    p(
        "violins",
        "r:1 pp < (d4:1 g4 | p f#4:3 | mp a4:1.5 c5:.5 d5:1 | b4:2 a4:1 | g4:3 | > d4:2 g4:1 | p f#4:3 | pp d4:2.8) r:.2",
        19,
    )
    p(
        "violas",
        "p < (a3:2 c4:1 | mp d4:2 c4:1 | b3:2 d4:1 | e4:3 | > d4:2 b3:1 | p a3:2 c4:1 | pp b3:2.8) r:.2",
        20,
    )
    p(
        "cellos",
        "p < (f#3:2 d3:1 | mp a2:2 d3:1 | g3:3 | e3:3 | > d3:2 b2:1 | p d3:2 c3:1 | pp b2:2 g2:.8) r:.2",
        20,
    )
    p("basses", "p < (f#2:3 | mp d2:3 | g2:3 | e2:3 | > d2:2.9) r:.1 | p d2:3 | pp g1:2.8 r:.2", 20)
    p("horn", "pp < (g3:1.5 b3:.5 d4:1 | p > e4:2 b3:.8) r:.2", 22)
    p(
        "guitar",
        """p [d3 a3 f#4]!:3 | [d3 a3 c4]!:3 | g2:.5 d3 g3 b3 d4:1 | e3:.5 b3 e4 g4 e4 b3 | d3:.5 g3 b3 d4 b3 g3
 | d3:.5 a3 c4 f#4 c4 a3 | g2:.5 d3 g3 b3 g3 d3 | g2:.5 d3 g3 b3:1.5""",
        20,
        level=0.4,
    )

    # 28-35: the second verse in a whisper, as its composer wrote it: two voices together, and somebody at the organ
    p("clarinet", "pp < (d4:1.5 g4:.5 a4:1 | p b4:1.5 c5:.5 b4:1 | > g4:2.8) r:.2", 27)
    p(
        "clarinet",
        "p (b4:1.5 c5:.5 b4:1 | > g4:2.8) r:.2 | p < c5:2 (c5:1 | > a4:2.8) r:.2 | p b4:2 (b4:1 | g4:2.9) r:.1",
        30,
    )
    p(
        "organ",
        "pp [g2 g3 b3 d4]:3 | [e2 g3 b3 e4] | [b2 g3 b3 d4] | [g2 g3 b3 d4] | [f#2 a3 c4 d4] | [d2 f#3 a3 c4] | [g2 g3 b3 d4] | [f2 g3 b3 d4] | > [e2 g3 c4 e4] | pp [a2 e3 g3 c4]:2.8 r:.2",
        28,
        level=0.24,
    )

    # 36-43: the village, one after another, until all of them sing
    p(
        "violins",
        "r:3 | r | r | r:1 pp < (d4:1 g4 | p c5:2 b4:1 | mp a4:1 c5:2 | b4:2 g4:1 | e4:1 g4 b4:.9) r:.1",
        36,
    )
    p(
        "violas",
        "r:3 | r:2 pp < (e4:1 | p g4:2 d4:1 | > b3:2 d4:1 | p < e4:2 g4:1 | mp a4:2 e4:1 | g4:2 d4:1 | e4:2.9) r:.1",
        36,
    )
    p(
        "cellos",
        "pp < (e3:1 g3 c4 | a3:2 g3:1 | mp b3:2 a3:1 | > g3:2 d3:1 | p < e3:1 g3 c4 | mp e4:2 c4:1 | d4:2 b3:1 | g3:2.9) r:.1",
        36,
    )
    p(
        "basses",
        "pp < (e2:3 | p a1:3 | mp d2:3 | > b1:2.9) r:.1 | p < (c2:3 | mp a1:3 | d2:3 | e2:2.9) r:.1",
        36,
    )
    p(
        "horn",
        "pp < (e3:1 g3 b3 | mp c4:2 a3:1 | mf c4:2 d4:1 | g3:1.5 b3:.5 d4:1 | g4:2 e4:1 | > mp d4:2 b3:1 | c4:3 | pp b3:2.8) r:.2",
        43,
    )

    # 44-51: the highest place, warm and not loud, and down again
    p(
        "violins",
        "mp < (c5:1 e5:2 | mf d5:2 c5:1 | b4:1 d5:2 | e5:2 g5:1 | > mp b4:2 g4:1 | f#4:3 | pp d4:3 | e4:1 d4:1.8) r:.2",
        44,
    )
    p(
        "violas",
        "mp < (a4:2 e4:1 | mf f#4:2 a4:1 | g4:2 d4:1 | b4:3 | > mp g4:2 d4:1 | c4:3 | pp b3:3 | c4:1 b3:1.8) r:.2",
        44,
    )
    p(
        "cellos",
        "mp < (c3:1 e3 a3 | mf d4:1 c4 a3 | g3:1 b3 d4 | e4:2 b3:1 | > mp d3:2 g3:1 | a3:2 f#3:1 | pp g3:1 d3 b2 | e3:1 d3:1.8) r:.2",
        44,
    )
    p(
        "basses",
        "mp < (c2:3 | mf d2:3 | g2:3 | e2:3 | > mp d2:2.9) r:.1 | p d2:3 | pp (g1:3 | c2:1 g1:1.8) r:.2",
        44,
    )
    p("guitar", "p g2:.5 d3 g3 b3 g3 d3 | [c3 g3 e4]!:1 [g2 d3 b3]!:2", 50, level=0.42)

    # 52-55: they go home. The guitar, the call once more, and the bell of the tower
    p(
        "guitar",
        "p g2:.5 d3 g3 b3 d4 b3 | d3:.5 a3 c4 f#4 c4 a3 | g2:.5 d3 g3 b3 g3 d3 | [g2 d3 b3 g4]!:3",
        52,
        level=0.46,
    )
    p("horn", "pp < (d3:1.5 g3:.5 b3:1 | > c4:1.5 a3:.5 f#3:1 | g3:2.8) r:.2 | r:3", 52)
    p("organ", "pp [g3 b3 d4]:3 | [f#3 c4 d4] | [g3 b3 d4] | > [g3 b3 d4]", 52, level=0.2)
    p("cellos", "pp (g2:3 | d3:3 | > b2:3 | g2:2.8) r:.2", 52)
    p("bells", "pp d5:3 | r:3 | d5:3 | r:3", 52, level=0.3)

    s.trim |= {
        "horn": -2,
        "clarinet": 0,
        "organ": 1,
        "violins": -3,
        "guitar": -7,
        "basses": -2,
        "bells": 1,
    }
    s.dynamics([(0, 0.92), (12, 0.9), (20, 0.95), (28, 0.98), (36, 0.92), (44, 0.88), (50, 0.9), (55, 0.85)])
