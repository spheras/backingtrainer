"""Amazing Grace: somebody hums far away, a guitar on a porch goes with the first verse, and by the second one the whole valley is singing; then the amen,
almost alone. What the band says of its own is a call of three notes that rises and stays: G A D, and at the end it comes down."""

HALL = 2.6
ROUND = (36, 3)
WHY = "The second verse ends in bar 36, on its own note; the amen after it is for the last time only."
CODA = "ours"  # the hymn ends with its verse


def write(s, _):
    p, H = s.play, s.harmony

    # 0-3: far away. A held fifth, and a horn that calls
    p("organ", "pp < [g3 d4]:3 | p [g3 d4] | [g3 d4] | > [a3 d4]:2.8 r:.2", 0, level=0.2)
    p("cellos", "pp < g2:3 | p g2 | g2 | > a2:2.8 r:.2", 0)
    p("horn", "r:1 pp < (g3:.5 a3 d4:1 | p e4:1 d4:2) | > (b3:1 a3:1.9) r:.1", 0)
    p("steel_guitar", "p [g2 d3 b3]!:1.5 d4:.5 g3 d3 | [d3 a3 d4]!:2 r:1", 2, level=0.42)

    # 4-11: the porch. A guitar alone, that picks and lets ring; a clarinet under the long notes
    p(
        "steel_guitar",
        """p g2:.5 d3 g3 b3 d3 b3 | b2:.5 g3 d4 g3 d4:1 | c3:.5 g3 e4 g3 c4 e3 | g2:.5 d3 b3 d3 g3:1
 | e2:.5 b2 g3 b3 e3 g3 | b2:.5 g3 d4 b3 g3:1 | d3:.5 a3 f#4 a3 d4 a3 | c3:.5 a3 d4 f#4 a3:1""",
        4,
        level=0.46,
    )
    p("clarinet", "pp < (g3:1 a3 d4 | p e4:2 d4:.8) r:.2", 10)
    p("cellos", "pp d3:3 | > c3:1.8 r:1.2", 10)

    # 12-19: a second line arrives under it, without anybody noticing when
    p(
        "steel_guitar",
        """p [b2 g3 d4]!:1.5 g3:.5 b3 d4 | f3:.5 g3 d4 b3 g3:1 | e3:.5 g3 c4 e4 g3:1 | d3:.5 g3 b3 d4 b3 g3
 | e2:.5 b2 g3 b3 g3:1 | d3:.5 g3 b3 g3 c4 a3 | [c3 g3 e4]!:1.5 g3:.5 c4 e4 | [g2 d3 b3]!:2 [d3 a3 c4]:1""",
        12,
        level=0.4,
    )
    p(
        "cellos",
        "pp < b2:3 | p (f3:2 d3:1) | (e3:2 g3:1) | > d3:2.9 r:.1 | pp < e3:3 | p (d3:2 f#3:1) | (e3:1 f3 g3) | > (g3:2 f#3:.9) r:.1",
        12,
    )
    p(
        "violas",
        "pp < d4:3 | p d4:3 | (c4:2 e4:1) | > d4:2.9 r:.1 | pp < b3:3 | p (b3:2 c4:1) | (c4:3 | > b3:2 c4:.9) r:.1",
        12,
    )
    p("basses", "pp e2:3 | d2 | < c2 | p g2:2 d2:.9 r:.1", 16)
    p("horn", "pp < (g3:1 a3 d4 | > d4:2 c4:.8) r:.2", 18)

    # 20-27: everybody sings: the violins above, the cellos against the flute, a harp that opens it
    p(
        "violins",
        """p < d5:3 | (g4:2 d5:1) | mp (e5:2 c5:1) | > (d5:1 b4:1.9) r:.1 | p < (b4:1 g4 b4) | mp (d5:2 c5:1) | < (a4:1 d5 e5) | mf (f#5:1 e5 d5)""",
        20,
    )
    p(
        "violas",
        "p d4:3 | (g4:2 f#4:1) | (e4:2 a4:1) | > g4:2.9 r:.1 | p (e4:3 | g4:2 f#4:1) | < (g4:1 f#4 a4) | mf (a4:2 c5:1)",
        20,
    )
    p(
        "cellos",
        "p < (g2:1 b2 d3) | mp (e3:2 d3:1) | (c3:1 e3 a2) | > b2:2.9 r:.1 | p < (e3:1 d3 e3) | mp (b2:1 d3 g3) | < (d3:1 a3 g3) | mf (f#3:1 e3 d3)",
        20,
    )
    p("basses", "p g1:3 | (e2:2 d2:1) | (c2:2 a1:1) | > b1:2.9 r:.1 | p e2:3 | b1 | < d2 | mf c2:3", 20)
    s.add(
        "harp",
        H("G | Em Em D/F# | C C Am | G/B | Em | G/B | Dsus4 | D7", 20).arpeggio(43, 79, "0 2 4 5 4 2"),
        level=0.36,
    )
    p(
        "horn",
        "r:3 | r | r | pp < (g3:1 a3 d4 | p e4:1 b3:1.9) r:.1 | r:3 | p < (g3:1 a3 d4 | mf c4:1 e4 f#4)",
        20,
    )
    p("steel_guitar", "p [g2 d3 b3]!:3 | [e2 b2 g3]!:3 | [c3 g3 e4]!:3 | [b2 g3 d4]!:3", 20, level=0.32)
    p("timpani_roll", "r:1 pp < d3:1.9 mf r:.1", 27)

    # 28-31: the highest note of all
    p("violins", "f d5:3 | (g5:1 f5 d5) | mf (e5:2 c5:1) | > (b4:2 g4:.9) p r:.1", 28)
    p("violas", "f (b4:2 g4:1) | (d5:2 b4:1) | mf (g4:2 a4:1) | > g4:2.9 p r:.1", 28)
    p("cellos", "f (g3:1 d3 b2) | (f3:2 g3:1) | mf (e3:1 g3 c4) | > d3:2.9 p r:.1", 28)
    p("basses", "f g1:3 | f2 | mf e2 | > d2:2.9 p r:.1", 28)
    p("horn", "f (d4:1 g3 a3) | (d4:2 f4:1) | mf (e4:2 c4:1) | > b3:2.9 p r:.1", 28)
    p("trombone", "mf [b2 g3]:3 | [b2 g3]:3 | mp [c3 g3]:3 | > [b2 g3]:2.8 pp r:.2", 28, level=0.45)
    s.add("harp", H("G | G7/F | C/E", 28).arpeggio(43, 84, "0 2 3 4 5 6"), level=0.44)
    p("timpani", "mf g2:3 | r:3 | mp c3:3", 28)

    # 32-35: a hush: the guitar again, and a shade of minor in the last chord
    p(
        "steel_guitar",
        "p e2:.5 b2 g3 b3 g3:1 | d3:.5 g3 b3 g3 c4 a3 | [c3 g3 e4]!:1.5 g3:.5 c4 e4 | [c3 g3 eb4]!:1.5 g3:.5 c4:1",
        32,
        level=0.42,
    )
    p("violas", "pp b3:3 | (b3:2 c4:1) | < (c4:1 d4 e4) | > (eb4:2 c4:.9) r:.1", 32)
    p("cellos", "pp e3:3 | (d3:2 f#3:1) | (e3:3 | > eb3:2.9) r:.1", 32)
    p("basses", "pp e2:3 | d2 | c2 | > c2:2.9 r:.1", 32)
    p("oboe", "r:1 pp < (d5:.5 e5 g5:1 | > f5:1 eb5:1.8) r:.2", 34)

    # 36-39: amen. The call comes down, and what was far away stays
    p("organ", "pp [g3 b3 d4]:3 | [g3 c4 e4] | [g3 d4] | > [g3 b3 d4]", 36, level=0.28)
    p("cellos", "pp g2:3 | (g2 | g2 | > g2)", 36)
    p("horn", "pp (d4:2 b3:1) | (c4:2 a3:1) | > (b3:1 a3 g3 | g3:2.8) r:.2", 36)
    p(
        "steel_guitar",
        "p [g2 d3 b3]!:3 | [c3 g3 e4]!:3 | g2:.5 d3 g3 b3 d4:1 | [g2 d3 b3 g4]!:3",
        36,
        level=0.4,
    )

    s.trim |= {
        "organ": -2,
        "horn": -4,
        "violins": -3,
        "trombone": -5,
        "timpani": -4,
        "timpani_roll": -3,
        "basses": -2,
        "oboe": -4,
        "clarinet": -3,
        "steel_guitar": -5,
    }
    s.dynamics([(0, 0.95), (20, 0.9), (28, 0.92), (32, 0.95), (39, 0.9)])


def back(s, at):
    """The minor chord goes home, and it is the hum of the beginning"""
    s.play("violas", "pp > (d4:3 | d4:2.8) r:.2", at)
    s.play("steel_guitar", "p [g2 d3 b3]!:1.5 d4:.5 g3:1 | [c3 g3 e4]!:3", at, level=0.38)
