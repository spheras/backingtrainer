"""Londonderry Air: a piano alone, strings that arrive without being noticed, and a hush after the highest note. One gesture goes through it, four notes
that fall (mi re do si): the piano opens with it, the horn and the oboe answer with it while the flute holds, and it closes."""

from bt.band import legato

HALL = 2.4
ROUND = (26, 2)
WHY = "It is a song of several verses. The tune comes home in bar 26 over a chord that wants to go on, and the two bars of the piano lead into it again."
CODA = "ours"  # the last bar is only the note of before, held


def write(s, _):
    p, H = s.play, s.harmony

    # 0-1: the gesture, alone
    p("piano", "r:.5 p (e5:.5 d5 c5) > b4:2 | r:.5 pp (c5:.5 b4 a4) d4:2", 0, level=0.4)
    p("piano", "p [g2 e3 g3]!:2 [g2 d3 g3]:2 | pp [a2 e3 g3]!:2 [d2 a2 g3]:1 f#3:1", 0, level=0.3)

    # 2-9: the verse is low, and there is only a piano under it, that never does the same twice
    p(
        "piano",
        """p g2:.5 d3 g3 b3:1 b2:.5 g3 d4 | c3 g3 e4:1 a2:.5 e3 g3 c4 | d3 g3 b3 d4 e3 b3 g3:1 | c#3:.5 g3 a3 e4 d3 a3 c4:1
 | g2:.5 d3 b3:1 f3:.5 g3 b3 d4 | e3 g3 c4 e4 a2 e3 g3:1 | d3:.5 g3 b3:1 d2:.5 a2 f#3 c4 | g2 c3 e3 g3 b2 d3 g3:1""",
        2,
        level=0.34,
    )
    p("clarinet", "r:.5 pp (e4:.5 g4 e4) > d4:1.3 r:.7", 5)
    p("violas", "pp (b3:2 d4) | c4:4 | b3:2 (c4:1 a3) | g3:3.8 r:.2", 6)
    p("cellos", "pp (g3:2 f3) | (e3 c3) | (d3 f#3) | (e3:2 d3:1.8) r:.2", 6)
    p("harp", "r:2 pp < d3:.5 g3 b3 d4 p", 9)

    # 10-17: the refrain. The cellos sing against the flute; horn and oboe answer
    p(
        "cellos",
        legato("""pp < g3:1 (a3:.5 b3 c4:2 | p b3:1.5 a3:.5 g3:2)' | (g3:1 e3 f#3 a3) | > (c4:2 a3:1 f#3)'
 | mp (g3:1 d3 e3 g3 | b3:1 a3 g3:2)' | > g3:2 (e3:1 f#3) | p (e3:2 d3:1.8) r:.2"""),
        10,
    )
    p("basses", "p g2:2 c2 | b1 e2 | c2 b1 | a1 d2 | mp b1 c2 | d2 e2 | d2 a1:1 d2 | p g1:3.8 r:.2", 10)
    p(
        "violas",
        legato(
            "p (d4:2 e4) | (d4 b3) | (e4 d4) | (e4 d4) | mp (d4 e4) | (d4 b3) | > b3:2 (c4:1 a3) | p (c4:2 b3:1.8) r:.2"
        ),
        10,
    )
    p(
        "violins",
        legato(
            "pp < (b4:2 g4) | p g4:4 | (g4:2 f#4) | (g4 f#4) | < (g4 c5) | mp b4:4 | > g4:3 f#4:1 | p g4:3.8 r:.2"
        ),
        10,
    )
    s.add(
        "harp",
        H("G C | G/B Em | C Bm7 | Am7 D | G/B C | G/D Em | G/D G/D Am7 D7 | C/G G", 10).arpeggio(
            43, 76, "0 2 4 3 0 3 5 4"
        ),
        level=0.36,
    )
    p(
        "piano",
        "p [g2 d3 b3]!:2 r | r:4 | [c3 g3 e4]!:2 r | r:4 | [b2 g3 d4]!:2 r | r:4 | [d3 g3 b3]!:2 r | r:4",
        10,
        level=0.3,
    )
    p("horn", "r:.5 p (e4:.5 d4 c4) > a3:1.9 r:.1", 13)
    p("oboe", "r:.5 pp < (e5:.5 d5 c5) > b4:1.9 r:.1", 17)
    p("timpani_roll", "r:2 pp < d3:1.9 p r:.1", 17)

    # 18-24: once more, wider: the violins above, the violas flow, the brass only holds
    p(
        "violins",
        legato(
            "mp < (b4:1 d5 e5:2) | mf (d5:2 b4:1 d5) | (e5:2 d5) | < (c5:1 e5 d5 f#5) | f g5:2 (e5:1 g5) | > (d5:2 b4)' | pp g4:3 f#4:1 | pp g4:4 | (g4:4)"
        ),
        18,
    )
    p(
        "violas",
        legato("""mp (g3:.5 b3 d4 b3) (c4 e4 g4 e4) | (d4 g4 d4 b3) (b3 e4 b3 g3) | (g3 c4 e4 c4) (f#4 d4 b3 d4) | < (e4 c4 a3 c4) (d4 f#4 a4 f#4)
 | mf (g4 e4 b3 e4) (e4 g4 c4 e4) | > (d4:2 b3)' | pp b3:2 c4:1 c4 | c4:4 | b3:4"""),
        18,
    )
    p(
        "cellos",
        legato(
            "mf g2:2 c3 | b2 e3 | c3 b2 | < a2 d3 | f e3 c3 | > d3 e3' | pp d3:2 a2:1 d3 | (e3:2 eb3) | d3:4"
        ),
        18,
    )
    p(
        "basses",
        "mf g1:2 c2 | b1 e2 | c2 b1 | < a1 d2 | f e2 c2 | > d2 e2' | pp d2:2 a1:1 d2 | g1:4 | g1:4",
        18,
    )
    p(
        "horn",
        "p < (b3:2 c4) | mp (d4 b3)' | (g3 a3) | r:.5 mf (e4:.5 d4 c4) < a3:1 (a3:.5 c4) | f (b3:2 c4) | > (b3 g3:1.8) p r:.2",
        18,
    )
    p("trombone", "p < [c3 g3]:2 [b2 f#3] | [a2 e3] [d3 a3] | mp [e3 b3] [c3 g3]:1.8 r:.2", 20)
    s.add(
        "piano", H("G C | G/B Em | C Bm7 | Am7 D | Em C", 18).arpeggio(36, 74, "0 2 3 4 5 4 3 2"), level=0.4
    )
    p("harp", "r:3 mp < d4:.25 g4 b4 d5 | mf g5:1 r:3 | r:4 | r:3 < d4:.25 f#4 a4 d5 | mf e5:1 r:3", 17)
    p("harp", "r:3 mp < d4:.25 f#4 a4 d5 | mf [e5 b5]:1 r:3", 21)
    p("timpani", "mp g2:2 c3 | r:4 | r | r | mf e3:2 c3", 18)
    p("timpani_roll", "r:2 pp < d3:1.9 mf r:.1", 21)

    # 23-26: the hush. The gesture comes back, and for a moment it is minor
    p(
        "piano",
        "pp [d3 g3 b3]!:2 [e3 b3]:2 | [d3 b3]!:2 [a2 g3 c4]:1 [d2 f#3 c4]:1 | [g2 c3 g3]!:4 | [g2 d3 g3 b3]!:4",
        23,
        level=0.3,
    )
    p("oboe", "r:.5 pp (e5:.5 d5 c5 eb5:1 c5) | pp > b4:3 r:1", 25)
    p("folk_harp", "r:1 pp (d5:.5 g5) b5:2", 26)

    for h in (
        H("C/G G | Am7 D7", 0),
        H("G G/B | C Am7 | G/D Em | A7/C# D7 | G G7/F | C/E Am7 | G/D D7 | C/G G/B", 2),
        H("G C | G/B Em | C Bm7 | Am7 D | Em C | G/D Em | G/D G/D Am7 D7 | C/G Cm/G | G", 18),
    ):
        s.pedal(h)
    for b in (10, 12, 14, 16):
        s.pedals += [(b * 4, 2), (b * 4 + 2, 2)]
    s.trim |= {
        "violins": -5.5,
        "basses": -2,
        "trombone": -5,
        "timpani": -4,
        "timpani_roll": -2,
        "horn": -4,
        "oboe": -3,
        "harp": -2,
        "cellos": -1.5,
        "piano": -4,
        "clarinet": -4,
    }
    s.dynamics([(0, 0.95), (10, 0.95), (18, 0.82), (22, 0.88), (24, 0.95), (27, 0.95)])


def back(s, at):
    """The strings let go over the piano, that begins again"""
    s.play("violins", "pp > g4:2.8 r:1.2", at)
    s.play("violas", "pp > b3:2.8 r:1.2", at)
    s.play("cellos", "pp > d3:2.8 r:1.2", at)
