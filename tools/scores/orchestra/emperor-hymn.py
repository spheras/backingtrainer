"""The hymn that Haydn put in a quartet: somebody plays it at the piano, the quartet comes in one by one, and at the end the room is a hall. What the band says of
its own is a scale that goes up, D E F# A, where the tune holds its longest note.

Who plays, and why. Piano: Haydn wrote it first as a song with a keyboard, and that is how the first verse is. Violins, violas and cellos: the quartet that has
it since then, and where each one has something of its own to say. Bassoon: it walks under the end, for in the orchestra of Haydn it goes with the
cellos. Double basses, horns and timpani: they are kept for the last line, that is the one that is sung twice."""

from bt.band import legato

HALL = 2.2
ROUND = (22, 2)
WHY = "It is a hymn of several verses, and in the quartet it comes five times in a row. The two bars after the last note are for the last time only."
CODA = "ours"


def write(s, _):
    p = s.play

    # 0-1: a hand finds the key
    p("piano", "p < [g2 d3]!:1 b3 d4 g4 | > [d3 a3]:1 c4 f#4:2", 0, level=0.5)
    p("violins", legato("ppp < b4:2 d5 | > c5:2 a4:1.8 r:.2"), 0)

    # 2-5: at the piano, as the first day
    p("piano", "p g2:1 e2 g2 d2 | f#2 g2 d2 g2 | c3 b2 a2 g2 | f#2 g2 d2:2", 2, level=0.5)
    p(
        "piano",
        "p [b3 d4]:1 [b3 d4] [b3 d4] [a3 d4] | [a3 c4] [b3 d4] [a3 c4] [b3 d4] | [g3 c4] [g3 d4] [a3 f#4] [g3 d4] | [a3 c4] [b3 d4] [a3 d4 f#4]:2",
        2,
        level=0.44,
    )
    p("cellos", "r:2 pp < (d3:.5 e3 f#3 a3)", 5)

    # 6-9: the same, and the quartet listens and joins
    p("cellos", legato("p g3:1 e3 g3 d3 | f#3 g3 d3 g2 | < c3 b2 a2 g2 | > f#2 g2 d3:1.8 r:.2"), 6)
    p("violas", legato("pp < b3:2 d4:1 d4 | p c4 d4 c4 b3 | < c4 d4 f#4 d4 | > c4 d4 a3:1.8 r:.2"), 6)
    p(
        "piano",
        "p g3:.5 b3 d4 b3 g3 b3 f#3 a3 | a3 c4 b3 d4 a3 c4 g3 b3 | g3 c4 g3 d4 a3 d4 g3 b3 | a3 c4 b3 d4 a3 d4 f#4:1",
        6,
        level=0.4,
    )
    p("bassoon", "r:2 pp < (d3:.5 e3 f#3 a3)", 9)

    # 10-13: in the middle, a pedal, and the violins above
    p("violins", legato("pp < d5:4 | p d5:3 c5:1 | > b4:1 a4 g4:2 | < g4:2 f#4:1.8 r:.2"), 10)
    p("violas", legato("pp < c4:4 | p a3 | > b3:1 d4 d4:2 | < e4:2 d4:1.8 r:.2"), 10)
    p("cellos", legato("pp < d3:4 | p d3 | > b2:1 f#2 g2:2 | < a2:2 d3:1.8 r:.2"), 10)
    p("bassoon", "p > a3:.8 r:3.2", 10)
    p(
        "piano",
        "p d2:.5 a2 d3 f#3 a3 f#3 d3 a2 | d2 a2 c3 f#3 a3 f#3 c3 a2 | g2:1 [d3 a3 c4] [g3 b3]:2 | [a2 e3 g3]:2 [d3 f#3 a3]",
        10,
        level=0.4,
    )

    # 14-17: the line that goes up. A quartet, and nobody else
    p("violins", legato("p < d5:2 a4 | mp c5 b4 | > e4 f#4 | p d4:3.8 r:.2"), 14)
    p("violas", legato("p < b3:2 d4 | mp e4 d4 | > c4 a3 | p b3:3.8 r:.2"), 14)
    p("cellos", legato("p < g3:2 f#3 | mp e3 d3 | > c3 d3 | p g2:1 b2 g2:1.8 r:.2"), 14)
    p(
        "piano",
        "mp [g2 g3]:2 [f#2 f#3] | [e2 e3] [d2 d3] | p r:2 d4:.5 f#4 a4 c5 | [g2 d3 b3]:2 g2:.5 b2 d3 g3",
        14,
        level=0.42,
    )
    p("timpani_roll", "r:2 ppp < d3:1.9 r:.1", 17)

    # 18-21: the same line, and now it is everybody
    p("violins", legato("mp < b4:2 a4 | mf g4:1 c5 b4 g4 | > g4:2 f#4 | mp d4:1 f#4 g4:1.8 r:.2"), 18)
    p("violas", legato("mp < d4:2 d4 | mf e4 d4 | > c4 c4 | mp b3:1 c4 b3:1.8 r:.2"), 18)
    p("cellos", legato("mp < g3:2 f#3 | mf e3 d3 | > c3 d3 | mp g2:3.8 r:.2"), 18)
    p("basses", legato("p < g2:2 f#2 | mp e2 d2 | > c2 d2 | p g1:3.8 r:.2"), 18)
    p("bassoon", "p < (g2:1 b2 d3 f#3 | mp e3 c3 b2 d3 | > c3 e3 d3 c3 | p b2 a2 g2:1.8) r:.2", 18)
    p("horn", "pp < (g3:2 a3 | p g3:3.8) r:.2 | pp (a3:2 c4 | > b3:3.4) r:.6", 18)
    p(
        "piano",
        """mp [g2 g3]:1 [d4 g4] [f#2 f#3] [d4 a4] | [e2 e3] [c4 g4] [d2 d3] [b3 g4] | [c2 c3] [a3 e4] [d2 d3] [a3 c4] | [g2 d3] [c4 d4] [g2 g3 b3]:2""",
        18,
        level=0.46,
    )
    p("timpani", "mp g2:1 r d3 r | r:4 | r:2 p d3:1 d3:.5 d3 | mp g2:1 r:3", 18, level=0.4)

    # 22-23: Amen
    p("violins", legato("p g4:2 e4 | > d4:3.6 r:.4"), 22)
    p("violas", legato("p d4:2 c4 | > b3:3.6 r:.4"), 22)
    p("cellos", legato("p g2:2 c3 | > g2:3.6 r:.4"), 22)
    p("piano", "p [g2 g3 b3]:2 [c3 g3 c4] | [g1 g2 d3 b3]!:4", 22, level=0.46)

    s.trim |= {
        "piano": -2,
        "violins": -6,
        "violas": -3,
        "cellos": -2,
        "horn": -5,
        "bassoon": -3,
        "basses": -3,
    }
    s.dynamics([(0, 0.95), (6, 0.92), (10, 0.9), (14, 0.86), (17, 0.86), (18, 0.76), (21, 0.8), (22, 0.92)])
