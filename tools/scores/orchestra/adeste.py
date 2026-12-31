"""O Come, All Ye Faithful: a chapel with an organ, and a procession that comes in. What the band says of its own is a change of three bells, D B A B,
and everybody ends up ringing it.

Who plays, and why. Organ: the hymn was born in the chapels of the Catholics of England, about 1743, and was sung there with nothing else. Strings: the
choir of the verse and of the first “venite”. Trombones: they are what went with the voices in the churches. Trumpet and timpani: only for the last
line, as on a feast day. Bells: they call people in, and see them home."""

from bt.band import legato

HALL = 3.0
ROUND = (42, 2)
WHY = "It is a hymn of several verses, and each one ends with its refrain; the four bars after the second one are for the last time only."
CODA = "ours"  # the hymn ends with its refrain


def write(s, _):
    p = s.play

    # 0-1: the bells call
    p("bells", "p d5:1 b4 a4 b4 | g4:2 r", 0, level=0.4)
    p("organ", "pp [g2 d3 g3 b3]:4 | [g2 d3 g3 b3]:2 [d2 d3 a3 c4]", 0, level=0.3)

    # 2-9: the flute is low: an organ under it, and nobody else until the line has gone down
    p(
        "organ",
        """p [g2 d3 b3]:4 | [f#2 d3 a3]:4 | [g2 d3 b3]:1 [f#2 d3 a3] [g2 d3 b3] [c3 e3 g3] | [d3 g3 b3]:2 [d3 f#3 a3]:1 [d3 g3 b3]
 | [e3 g3 b3]:2 [c#3 e3 a3] | [d3 a3 d4]:4 | [a2 d3 f#3]:2 [a2 c#3 g3] | [d3 f#3 a3]:4""",
        2,
        level=0.36,
    )
    p("cellos", legato("pp < e3:2 c#3 | p d3:4 | a2:2 a3 | > d3:3.8 r:.2"), 6)

    # 10-15: it opens on the high D, and the strings come in under it
    p(
        "violins",
        legato("r:1 pp < f#4:1 g4 a4 | p b4:2 a4:1 g4 | e4:2 d4 | f#4:1 g4 b3 c4 | > d4:2.8 r:1.2"),
        9,
    )
    p("violas", legato("pp < d4:2 e4:1 d4 | p c4:2 b3 | c4:1 b3 g3 e3 | > f#3:2.8 r:1.2"), 10)
    p("cellos", legato("pp < g2:2 a2:1 b2 | p e3:2 b2 | d3:1 b2 e3 a2 | > d3:2.8 r:1.2"), 10)
    p("basses", legato("pp < g2:2 a2:1 b2 | p e3:2 b2 | d3:1 b2 e3 a2 | > d3:2.8 r:1.2"), 10, shift=-12)
    p("organ", "pp [g3 b3 d4]:1 [f#3 a3 d4] [g3 b3 d4] [f#3 c4 d4] | [g3 b3 d4]:3.9 r:.1", 14, level=0.3)

    # 16-21: the second “venite”, in thirds, and the third
    p(
        "violins",
        legato(
            "r:3 ppp < g4:1 | p g4:1 f#4 g4 a4 | g4:2 f#4:1 g4 | mp a4:1 g4 f#4 e4 | > d4:2 b3:1 e4 | p d4:2 c4 | b3:2.8 r:1.2"
        ),
        15,
    )
    p(
        "violas",
        legato("p < d4:3 e4:1 | mp b3:2 a3:1 b3 | c4:1 d4 a3 b3 | > a3:2 g3:1 c4 | p b3:2 a3 | g3:2.8 r:1.2"),
        16,
    )
    p(
        "cellos",
        legato("p < g3:1 f#3 g3 e3 | mp d3:3 b2:1 | a2:1 b2 d3 e3 | > d3:2 b2:1 c3 | p d3:4 | g2:2.8 r:1.2"),
        16,
    )
    p(
        "basses",
        legato("p < g3:1 f#3 g3 e3 | mp d3:3 b2:1 | a2:1 b2 d3 e3 | > d3:2 b2:1 c3 | p d3:4 | g2:2.8 r:1.2"),
        16,
        shift=-12,
    )
    p("bells", "p d5:1 b4 a4 b4", 21, level=0.34)

    # 22-29: the procession: trombones and drums at the pace of who walks, and the violins above all of them
    p(
        "trombone",
        """p < [g2 d3]:4 | [f#2 d3]:3.9 r:.1 | [g2 d3]:3 [c3 g3]:1 | mp [d3 g3]:2 [d3 f#3]:1 [d3 g3]
 | [e3 g3]:2 [c#3 a3] | [d3 a3]:3.9 r:.1 | [a2 f#3]:2 [a2 g3] | > [d3 f#3]:3.8 r:.2""",
        22,
        level=0.4,
    )
    p(
        "violins",
        legato(
            "p < d5:2 b4 | a4:2 d5 | g5:1 f#5 g5 e5 | mp d5:4 | b4:2 c#5 | d5:4 | > a4:2 c#5 | d5:1 c5 b4 a4"
        ),
        22,
    )
    p(
        "violas",
        legato("p < b3:4 | a3:4 | d4:3 e4:1 | mp d4:2 a3:1 b3 | g3:2 e4 | a4:2 d4 | > a3:4 | f#3:2 c4"),
        22,
    )
    p("cellos", legato("p < g2:4 | f#2:4 | g2:3 c3:1 | mp d3:4 | e3:2 c#3 | d3:4 | > a2:4 | d3:3.8 r:.2"), 22)
    p(
        "basses",
        legato("p < g2:4 | f#2:4 | g2:3 c3:1 | mp d3:4 | e3:2 c#3 | d3:4 | > a2:4 | d3:3.8 r:.2"),
        22,
        shift=-12,
    )
    p("timpani", "p g2:4 | r | g2:4 | d3:2 d3 | r:4 | d3:4 | a2:4 | d3:2 d3:1 d3", 22, level=0.34)

    # 30-33: the line that opens, in thirds with the violins
    p("violins", legato("mp < g5:2 e5:1 d5 | e5:2 d5 | > c5:1 d5 b4 c5 | p a4:2.8 r:1.2"), 30)
    p("violas", legato("p < b3:2 c4:1 d4 | c4:2 g4 | > f#4:1 g4 e4 c4 | p d4:2.8 r:1.2"), 30)
    p("cellos", legato("mp < g2:2 c3:1 b2 | e3:2 b2 | > d3:1 b2 e3 a2 | p d3:2.8 r:1.2"), 30)
    p("basses", legato("mp < g2:2 c3:1 b2 | e3:2 b2 | > d3:1 b2 e3 a2 | p d3:2.8 r:1.2"), 30, shift=-12)
    p("timpani", "p g2:4 | r | r | d3:2 r", 30, level=0.34)

    # 34-35: “venite”, in a whisper; and each time there are more of them
    p("violins", legato("r:3 pp d5:1 | b4:1 a4 b4 c5 | b4:2.8 r:1.2"), 33)
    p("violas", legato("pp g4:1 f#4 g4 d4 | d4:2.8 r:1.2"), 34)
    p("cellos", legato("pp g2:1 d3 g3 f#3 | g3:2.8 r:1.2"), 34)

    # 36-41: all of them
    p(
        "violins",
        legato(
            "p < g5:1 f#5 g5 e5 | mp d5:2 f#5:1 g5 | mf a5:1 g5 f#5 e5 | d5:2 g5:1 e5 | d5:2 f#5 | > g5:3.8 r:.2"
        ),
        36,
    )
    p(
        "violas",
        legato("p < d4:3 c4:1 | mp b3:2 a3:1 b3 | mf c4:1 d4 a3 b3 | a3:2 d4:1 e4 | d4:2 c4 | > b3:3.8 r:.2"),
        36,
    )
    p(
        "cellos",
        legato("p < g3:1 f#3 g3 e3 | mp d3:3 b2:1 | mf a2:1 b2 d3 e3 | d3:2 b2:1 c3 | d3:4 | > g2:3.8 r:.2"),
        36,
    )
    p(
        "basses",
        legato("p < g3:1 f#3 g3 e3 | mp d3:3 b2:1 | mf a2:1 b2 d3 e3 | d3:2 b2:1 c3 | d3:4 | > g2:3.8 r:.2"),
        36,
        shift=-12,
    )
    p(
        "trombone",
        "p < [b2 d3]:3 [c3 g3]:1 | mp [d3 g3]:2 [d3 f#3]:1 [b2 g3] | [a2 e3] [b2 g3] [d3 f#3] [e3 g3] | [d3 a3]:2 [b2 g3]:1 [c3 g3] | [d3 g3]:2 [d3 f#3] | > [b2 d3]:3.8 r:.2",
        36,
        level=0.42,
    )
    p(
        "organ",
        "p [a3 c4 e4]:1 [b3 d4] [a3 d4] [g3 b3] | [a3 d4]:2 [g3 d4]:1 [g3 c4 e4] | [g3 b3 d4]:2 [f#3 a3 c4] | [g3 b3 d4]:4",
        38,
        level=0.36,
    )
    p("timpani", "p g2:1 r:3 | r:4 | r | r | mp d3:4 | g2:4", 36, level=0.4)
    p("timpani_roll", "p < d3:3.9 mf r:.1", 40)
    p("trumpet", "r:4 | pp < (d5:1 b4 a4 b4 | > g4:2.8) r:1.2", 40)
    p("bells", "mp d5:1 b4 a4 b4", 41, level=0.42)

    # 42-45: the amen, and the bells that see them home
    p(
        "organ",
        "p [c3 g3 c4 e4]:2 [g2 g3 b3 d4]:2 | [g2 g3 b3 d4]:4 | pp [c3 g3 c4 e4]:4 | [g2 d3 g3 b3]:4",
        42,
        level=0.32,
    )
    p("violins", legato("p > c5:2 b4 | pp g4:3.8 r:.2 | r:4 | r"), 42)
    p("cellos", legato("p > c3:2 g2 | pp d3:3.8 r:.2 | c3:4 | > g2:3.8 r:.2"), 42)
    p("bells", "p g4:2 r | d5:1 b4 a4 b4 | g4:4 | r", 42, level=0.3)

    s.trim |= {
        "organ": -3,
        "violas": -3,
        "violins": -5,
        "trombone": -8,
        "trumpet": -9,
        "timpani": -7,
        "timpani_roll": -7,
        "basses": -4,
        "bells": -4,
    }
    s.dynamics(
        [
            (0, 0.95),
            (10, 0.95),
            (22, 0.85),
            (33, 0.85),
            (36, 0.76),
            (39, 0.7),
            (41, 0.7),
            (42, 0.95),
            (45, 0.85),
        ]
    )


def back(s, at):
    """The strings let go under the bells"""
    s.play("organ", "pp [g3 b3 d4]:3 r:1", at, level=0.2)
