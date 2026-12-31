"""Greensleeves: remembered by a cello, sung over a lute, danced, and at the end answered by a horn"""

HALL = 2.3
ROUND = (36, 4)
WHY = "The tune ends in bar 36, on its own note; the four bars after it are a coda, for the last time only."
CODA = "ours"  # the traditional tune does not have it


def write(s, _):
    p, H = s.play, s.harmony
    # A tune of its own for the band: E F# G | B A | G F# E | F#
    # ── 0-3: somebody remembers. A cello alone over a harp
    p("cellos", "pp < (e3:1 f#3:.5 g3:1.5 | p b3:2 a3:1) | > (g3:1 f#3:.5 e3:1.5 | pp f#3:2.5)' r:.5", 0)
    p(
        "folk_harp",
        "mp [b2 e3 b3]!:2.5 b4:.5 | p [d3 g3]!:2 d5:1 | mp [c3 g3]!:2.5 b4:.5 | p [b2 f#3]!:1.5 [a3 d#4]!:1.5",
        0,
    )
    p("basses", "pp e2:3 | d2 | c2 | b1:2.8 r:.2", 0)

    # ── 4-11: the verse. A lute, and little by little a cello that sings under it
    p(
        "guitar",
        """mp e2:.5 b2 e3 g3 b3 e3 | d3 a3 d4 f#4 a3 r | c3 g3 c4 e4 g3 e3 | b2 f#3 b3 d#4:1.5
 | e2:.5 g3 b3 g2 b3 e4 | d3 f#3 a3 f#2 a3 d4 | c3 e3 g3 b2 f#3 a3 | e2 b2 e3 g3:1.5""",
        4,
        level=0.5,
    )
    p("folk_harp", "p [e3 b3]!:3 | r | r | r | [e3 b3 g4]!:3 | r | r | r", 4)
    p("clarinet", "r:1.5 pp < (d#4:.5 e4 f#4) | > g4:2' r:1", 7)
    p(
        "cellos",
        "p < e3:1.5 (b3:1 a3:.5) | mp (a3:1 f#3:.5) (a3:1 b3:.5) | > (g3:1 e3:.5) (f#3:1 a3:.5) | p (g3:1 f#3:.5 e3:1.5)'",
        8,
    )
    p("basses", "pp e2:1.5 g2 | f#2:3 | c2:1.5 b1 | e2:2.8 r:.2", 8)

    # ── 12-19: the chorus. The strings open; the bass goes down by step, and somebody answers when the flute holds
    p("cellos", "mp g3:3 | f#3 | e3 | d#3:2.8' r:.2 | mf d3:3 | c3 | > b2:1.5 b2 | p e3:3", 12)
    p("basses", "p g2:3 | f#2 | e2 | d#2:2.8' r:.2 | mp d2:3 | c2 | > b1:1.5 b1 | p e2:3", 12)
    p("violas", "p d4:3 | d4 | (b3:1.5 e4) | (d#4 b3)' | mp d4:3 | (d4:1.5 f#4) | > (e4 d#4) | p b3:3", 12)
    p(
        "violins",
        "p < b4:3 | a4 | > (g4:1.5 b4) | (a4 f#4)' | mp < (g4 b4) | mf a4:3 | > (g4:1.5 f#4) | p g4:3",
        12,
    )
    s.add(
        "harp",
        H("G | D/F# | Em | B7/D# | G/D | D7/C | Em/B B7 | Em", 12).arpeggio(43, 76, "0 2 4 5 4 2"),
        level=0.4,
    )
    p("oboe", "r:1.5 p < (d#5:.5 e5 f#5) | mp > g5:1.5' r", 15)
    p("horn", "p < g3:3 | mp a3:3 | > (g3:1.5 f#3) | p e3:2.8 r:.2", 16)
    p("oboe", "r:1 pp (b4:.5 c#5 d5 b4)", 19)

    # ── 20-27: the variation is a dance: plucked, light, with a bassoon that walks
    d = H("Em Em/G | D D/F# | C Am | B | Em G/D | D D/A | C B7 | Em", 20)
    s.add("basses_pizz", d.bass(28, "x..x.."), level=0.45)
    s.add("violas_pizz", d.strum(55, 72, 2, "..x..x"), level=0.36)
    s.add("guitar", d.arpeggio(43, 74, "2 1 3 2 4 3"), level=0.38)
    s.beat("frame_drum", "x..x..", 20, 7, level=0.3)
    s.beat("frame_drum_small", "..o..o | ..o.oo", 20, 7, level=0.3)
    p(
        "bassoon",
        """mp e3:1 b2:.5. (e3 f#3 g3) | (a3:1 f#3:.5) (d3 e3 f#3) | (g3:1 e3:.5) c3:1 e3:.5. | b2:1.5' (b3:.5 a3 f#3)
 | mf (g3:1 f#3:.5) (e3:1 d3:.5) | (f#3:1 e3:.5) (d3:1 a2:.5) | c3:1 (c3:.5) (d#3:1 b2:.5) | e3:1.5' r""",
        20,
    )
    p("clarinet", "p < (g4:1.5 b4) | mp (a4 f#4) | > (g4 f#4)' | p e4:3", 24)
    # the way up to the last chorus: E, F#, G
    p("cellos_tremolo", "pp < e3:1.5 f#3:1.4 mf r:.1", 27)
    p("violas_tremolo", "pp < (b3:1.5 c4:1.4) mf r:.1", 27)
    p("basses", "pp < e2:1.5 f#2 mf", 27)
    p("harp", "r:1.5 p < d3:.25 f#3 a3 c4 d4 f#4 mf", 27)
    s.beat("cymbal_swell", "...x..", 27, 1, level=0.3)

    # ── 28-35: everybody. The tune of the introduction comes back in the horn, against the flute
    p(
        "horn",
        "mf < (g3:1 a3:.5 b3:1.5) | f d4:2 (c4:1) | > (b3:1 a3:.5 g3:1.5) | mf f#3:2.8' r:.2 | f e4:1.5 d4 | d4 a3 | > (g3 f#3) | mp < (e3:1 f#3:.5 g3:1.5)",
        28,
        level=0.7,
    )
    p(
        "violas",
        "mf < (g3:1 a3:.5 b3:1.5) | f d4:2 (c4:1) | > (b3:1 a3:.5 g3:1.5) | mf f#3:2.8' r:.2 | f (g3:.5 c4 e4) (d4 b3 g3) | (a3 d4 f#4) (a4 f#4 d4) | > (b3 e4 g4) (f#4 d#4 b3) | mp b3:3",
        28,
    )
    p(
        "violins",
        "mf b4:3 | a4 | < (g4:1.5 b4) | (f#4:1 b4:.5) (d#5 e5 f#5) | f g5:3 | f#5:1.5 (a5:1 f#5:.5) | ff b5:1.5 > a5 | mf (g5:1 f#5:.5) > e5:1.5",
        28,
    )
    p(
        "cellos",
        "f g3:3 | d3:1.5 a2 | e3 g3 | b2 (b2:1 d#3:.5) | c3:1.5 b2 | d3 f#3 | g3 > b2 | mf e3:2.8' p r:.2",
        28,
    )
    p("basses", "f g2:3 | d2:1.5 a1 | e2 g2 | b1:3 | c2:1.5 b1 | d2 f#2 | g2 > b1 | mf e2:2.8' p r:.2", 28)
    p(
        "trombone",
        "r:3 | r | r | r | mf [g3 c3]:1.5 [d3 g3] | [d3 a3]:3 | > [e3 b3]:1.5 [d#3 b3] | mp [e3 b3]:2.8 r:.2",
        28,
        level=0.5,
    )
    s.add(
        "harp",
        H("G | D | Em | B | C G/B | D | Em/G B7 | Em", 28).arpeggio(38, 86, "0 2 3 4 5 6 7 6 5 4 3 2", 0.25),
        level=0.42,
    )
    p("timpani", "mf g2:3 | d3 | e3:1.5 g2 | b2:3 | mf c3:1.5 r | d3:3 | r:3 | p e3:3", 28)
    p("timpani_roll", "pp < b2:2.9 mf r:.1", 31)
    p("timpani_roll", "r:1.5 mf > b2:1.4 p r:.1", 34)

    # ── 36-39: what is left. The bass goes down once more, and the tune ends in major
    p("horn", "p > b3:2.5' pp r:.5", 36)
    p(
        "guitar",
        "mp e3:.5 b3 g4 d3 b3 g4 | p c#3 a3 e4 a4 e4 a3 | b2 f#3 a3 b2 f#3 a3 | [e2 b2 e3 g#3 b3]!:3",
        36,
        level=0.45,
    )
    p("cellos", "p e3:1.5 d3 | c#3:3 | b2 | pp e3:3", 36)
    p("basses", "pp e2:1.5 d2 | c#2:3 | b1 | e2", 36)
    p("clarinet", "p b4:1.5 g4 | (e4:1.5 a4)' | > a4:3 | pp g#4:3", 36)
    p("violas", "pp g3:3 | a3 | f#3 | e4", 36)
    p("folk_harp", "p [e3 b3]!:3 | r | r | r:1 p (e5:.5 f#5 g#5 b5)", 36)

    s.trim |= {
        "violins": -5,
        "guitar": -4,
        "trombone": -4,
        "horn": -1.5,
        "violas": -1,
        "harp": 2.5,
        "folk_harp": 1,
        "oboe": 1,
        "clarinet": 2,
        "cellos_tremolo": 5,
        "violas_tremolo": 5,
        "timpani": 1,
        "timpani_roll": 3,
        "basses": -1,
        "basses_pizz": 1,
        "violas_pizz": 4.5,
        "frame_drum": 6,
        "frame_drum_small": 8,
        "cymbal_swell": 9,
        "bassoon": -1,
        "bassoon_short": -5,
    }

    s.dynamics(
        [
            (0, 0.9),
            (4, 0.9),
            (12, 1),
            (19, 0.95),
            (20, 0.74),
            (26, 0.76),
            (28, 0.88),
            (32, 0.93),
            (35, 0.82),
            (36, 0.85),
            (40, 0.85),
        ]
    )
