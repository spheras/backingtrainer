"""Scarborough Fair: a harp by the sea, and an oboe that answers for the one who is not there. What the band says of its own is D C# A, that falls to B:
the note that gives this song its light (C sharp, in a key that would have it natural).

Who plays, and why. Harp: an old ballad that was sung alone, or over something plucked. Oboe: the song is a talk between two who ask each other for
impossible things, and the flute can only be one of them. Cellos, violas and basses: the sea, that swells and goes back; violins, only when the song is told
again. Frame drum, very soft: the fair, in the second verse, and it leaves with it. Horn: a ship, once."""

from bt.band import legato

HALL = 2.6
ROUND = (40, 4)
WHY = "The song has many verses, and each one ends on its own note; the four bars after the second one are for the last time only."
CODA = "ours"  # the song ends with its verse


def write(s, _):
    p, H = s.play, s.harmony

    # 0-3: the sea, and somebody who calls
    p(
        "folk_harp",
        "p e3:.5 b3 e4 g4 e4 b3 | a2:.5 e3 a3 c#4 a3 e3 | e3:.5 b3 e4 g4 b4 g4 | d3:.5 a3 d4 f#4 d4 a3",
        0,
        level=0.46,
    )
    p("cellos", legato("pp < e2:3 | p a2:3 | > e3:3 | pp d3:2.8 r:.2"), 0)
    p("oboe", "r:3 | pp < (d5:1 c#5 a4 | > b4:2.7) r:.3", 0)

    # 4-11: the harp alone, that never does the same twice; the sea comes back under the second line
    p(
        "folk_harp",
        """p e3:.5 b3 e4 g4 b3:1 | g3:.5 b3 d4 g4 d4:1 | d3:.5 a3 d4 f#4 d4:1 | e3:.5 b3 e4 g4 e4 b3
 | [e3 b3 g4]!:3 | c3:.5 g3 e4 g4 e4 g3 | a2:.5 e3 a3 c#4 e4:1 | e3:.5 b3 e4 g4 b4 g4""",
        4,
        level=0.48,
    )
    p("cellos", legato("pp < e3:3 | p c3:3 | a2:3 | > e3:2.8 r:.2"), 8)
    p("oboe", "r:1 pp < (g4:1 a4 | > b4:1.7) r:1.3", 11)

    # 12-21: violas and cellos
    p(
        "folk_harp",
        """p [g3 d4 g4]!:3 | c3:.5 g3 c4 e4 g4 e4 | g3:.5 b3 d4 g4 b4 g4 | [e3 b3 d4]!:3 | d3:.5 a3 d4 f#4 a4 f#4
 | [b2 f#3 d4]!:3 | e3:.5 b3 e4 g4 e4 b3 | d3:.5 a3 d4 f#4 d4 a3 | [b2 f#3 d4]!:3 | e3:.5 b3 e4 g4 b4:1""",
        12,
        level=0.42,
    )
    p(
        "violas",
        legato(
            "pp < d4:3 | p e4:2 c4:1 | b3:2 d4:1 | g3:3 | a3:3 | > b3:2.8 r:.2 | pp < g3:3 | p a3:2 d4:1 | b3:2 f#3:1 | > g3:2.8 r:.2"
        ),
        12,
    )
    p(
        "cellos",
        legato(
            "pp < b2:3 | p c3:3 | g2:2 b2:1 | e3:3 | d3:3 | > b2:2.8 r:.2 | pp < e3:3 | p f#3:2 d3:1 | b2:3 | > e2:2.8 r:.2"
        ),
        12,
    )
    p("oboe", "r:1 pp < (a4:1 b4 | > d5:1 b4:.8) r:1.2", 16)
    p("oboe", "r:1 pp < (d5:.5 c#5 a4:1 | > b4:1.7) r:1.3", 21)

    # 22-29: the fair: plucked, and a drum far away
    s.add("folk_harp", H("Em G Bm C Em Am A/C# Em", 22).arpeggio(43, 76, "0 2 4 3 2 1"), level=0.36)
    p(
        "cellos_pizz",
        "p e3:2 b2:1 | d3:2 b2:1 | b2:2 f#2:1 | c3:2 g2:1 | b2:2 e3:1 | a2:2 e3:1 | c#3:2 a2:1 | e3:3",
        22,
    )
    s.beat("frame_drum", "x.....", 22, 16, level=0.2)
    s.beat("frame_drum_small", "..o.o. | ..o.oo", 22, 16, level=0.16)
    p("violas", legato("pp < g3:3 | p b3:3 | d4:3 | c4:2 g3:1 | b3:3 | e4:2 c4:1 | a3:3 | > b3:2.8 r:.2"), 22)
    p("violins", legato("pp < d5:2 b4:1 | p c5:2 g4:1 | b4:2 g4:1 | a4:2 c5:1 | e5:3 | > g5:2.8 r:.2"), 24)

    # 30-37: the tide is high
    p(
        "violins",
        legato(
            "p < d5:2 b4:1 | mp g5:2 e5:1 | g5:2 d5:1 | e5:2 b4:1 | mf a4:1 d5 f#5 | a5:2 f#5:1 | > mp g5:2 e5:1 | c5:2 e5:1 | p d5:2 b4:1 | > g4:2.8 r:.2"
        ),
        30,
    )
    p(
        "violas",
        legato(
            "p < g4:2 d4:1 | mp e4:2 g4:1 | d4:3 | g4:2 e4:1 | mf f#4:2 d4:1 | a4:2 d4:1 | > mp b4:2 g4:1 | e4:2 c4:1 | p b3:2 d4:1 | > b3:2.8 r:.2"
        ),
        30,
    )
    p(
        "cellos",
        legato(
            "p < b2:1 d3 g3 | mp c3:1 e3 g3 | b2:2 d3:1 | e3:2 g3:1 | mf d3:2 a3:1 | f#3:2 d3:1 | > mp g3:2 b3:1 | a3:2 g3:1 | p f#3:2 b2:1 | > e3:2.8 r:.2"
        ),
        30,
    )
    p(
        "basses",
        legato(
            "p < b1:3 | mp c2:3 | b1:3 | e2:3 | mf d2:3 | f#2:3 | > mp g2:3 | a1:3 | p b1:3 | > e2:2.8 r:.2"
        ),
        30,
    )
    s.add("folk_harp", H("G/B C G/B Em D D/F# Em/G Am7", 30).arpeggio(43, 81, "0 2 3 4 5 4"), level=0.4)
    p("folk_harp", "p [b2 f#3 d4]!:3 | [e3 b3 g4]!:3", 38, level=0.4)
    p("horn", "r:1 p < (f#3:1 a3 | > d4:1.8) r:1.2", 34)

    # 40-43: the call once more, and the sea takes it
    p(
        "folk_harp",
        "p a2:.5 e3 a3 c#4 a3 e3 | e3:.5 b3 e4 g4 b4 g4 | d3:.5 a3 d4 f#4 d4 a3 | [e3 b3 e4 g4]!:3",
        40,
        level=0.42,
    )
    p("cellos", legato("pp < a2:3 | > e3:3 | d3:3 | e2:2.8 r:.2"), 40)
    p("oboe", "pp < (d5:1 c#5 a4 | > b4:2.7) r:.3", 40)

    s.trim |= {"folk_harp": -2, "oboe": -4, "violins": -4, "horn": -4, "basses": -3, "cellos_pizz": -2}
    s.dynamics([(0, 0.95), (12, 0.92), (22, 0.92), (30, 0.82), (34, 0.8), (38, 0.92), (43, 0.85)])
