"""The scene of the lake, whole: a voice over water that trembles; the horns answer with all they have; the storm; and the lake, alone.

Nothing is invented here: the harp is the one of the ballet, note by note, and the chords are those that the same reduction gives to the other instruments.

Who plays, and why: those of the scene in the ballet. Harp and bows that tremble: that is all that Tchaikovsky puts under the oboe, whose tune the flute has.
Horns: they are who takes the tune from it when it comes back, and here they stand behind it. Oboe, clarinet and bassoon: the quick repeated chords of the
storm, that are of the winds. Trombones, tuba and timpani: they come in only there, where the lake rises. Low bows: the long basses, and the way down of
everybody together after the storm."""

from bt.band import legato

HALL = 2.9
LOUDNESS = -20


def write(s, p):
    play = s.play
    # The harp, as it is in the ballet; in the storm it is covered, and it plays only where it is heard
    for a, b, level in ((0, 18, 0.42), (18, 26, 0.5), (26, 33, 0.52), (37, 44, 0.5), (51, 62, 0.4)):
        low = 34 if a == 26 else 33
        s.add("harp", [n for n in p.notes_of(a=a, b=b) if low <= n[2] <= 90], level)
    play("harp", "pp [b2 f#3 b3 f#4]!:4", 63, level=0.34)

    # 0-8: the lake
    play(
        "violins_tremolo",
        legato("ppp < b4:4 | pp b4 | b4 | b4 | > b4 | b4 | b4 | b4 | > b4:3.8 r:.2"),
        0,
        level=0.45,
    )
    play(
        "violas_tremolo",
        "ppp < d4:4 | pp d4:2 e4 | d4:4 | d4:4 | > d4:4 | d4:2 e4 | d4:4 | d4:4 | > d4:3.8 r:.2",
        0,
        level=0.45,
    )
    play(
        "cellos",
        legato("ppp < b2:4 | pp b2:2 g2 | b2:4 | b2:2 g2 | > b2:4 | b2:2 g2 | b2:4 | b2:4 | > b2:3.8 r:.2"),
        0,
    )

    # 9-17: it leaves the shore. The bass goes down by step
    play("violins_tremolo", "p < a4:4 | a4:4 | g4:4 | mp g#4:2 > a#4:1.8 r:.2", 9, level=0.5)
    play("violas_tremolo", "p < e4:4 | c#4:4 | e4:4 | mp f4:2 > c#4:1.8 r:.2", 9, level=0.5)
    play("cellos", legato("p < a2:2 g2 | f#2:4 | e2:4 | mp c#3:2 > f#2:1.8 r:.2"), 9)
    play("violins_tremolo", "p < a4:4 | a4:4 | g4:4 | mf g4:4 | g#4:2 f#4:1.8 r:.2", 13, level=0.55)
    play("violas_tremolo", "p < e4:4 | c#4:4 | e4:2 d4 | mf e4:4 | e4:2 e4:1.8 r:.2", 13, level=0.55)
    play("cellos", legato("p < a2:2 g2 | f#2:4 | e2:2 d2 | mf c3:4 | g#2:2 a#2:1.8 r:.2"), 13)
    play("basses", legato("pp < a1:2 g1 | f#1:4 | e1:2 d2 | mp c2:4 | g#1:2 a#1:1.8 r:.2"), 13)
    play("horn", "r:4 | r | r:2 pp < d4 | mp (e4:4 | e4:2 c#4:1.8) r:.2", 13)
    play("timpani_roll", "r:2 pp < f#2:1.9 mf r:.1", 17)

    # 18-25: the horns, with all they have, and everybody behind
    play(
        "horn",
        """f b3:2 (b3:.5 c#4 d4 e4) | f#4:1.5 d4:.5 f#4:1.5 d4:.5 | f#4:1.5 b3:.5 (d4 b3 g3 d4) | b3:2.5' r:.5 (a3 g3)
 | f#3:2 (b3:.5 c#4 d4 e4) | f#4:1.5 d4:.5 f#4:1.5 d4:.5 | f#4:1.5 b3:.5 (d4 b3 g3 d4) | > b3:3' r:1""",
        18,
    )
    play(
        "violins_tremolo",
        "f [d5 b4]:4 | [d5 b4]:4 | [d5 b4]:2 [d5 b4] | [d5 b4]:4 | [d5 b4]:4 | [d5 b4]:4 | [d5 b4]:4 | > [d5 b4]:3.8 r:.2",
        18,
    )
    play(
        "violas_tremolo",
        "f [f#4 b3]:4 | [f#4 b3]:4 | [f#4 b3]:2 [g4 b3] | [d4 b3]:4 | [d4 b3]:4 | [f#4 b3]:4 | [f#4 b3]:2 [g4 b3] | > [f#4 b3]:3.8 r:.2",
        18,
    )
    play("cellos", legato("f b2:4 | b2:4 | b2:2 g2 | b2:4 | b2:4 | b2:4 | b2:2 g2 | > b2:3.8 r:.2"), 18)
    play("basses", legato("mf b1:4 | b1:4 | b1:2 g1 | b1:4 | b1:4 | b1:4 | b1:2 g1 | > b1:3.8 r:.2"), 18)
    play(
        "bassoon",
        legato("mf f#3:4 | f#3:4 | f#3:2 g3 | f#3:4 | f#3:4 | f#3:4 | f#3:2 g3 | > f#3:3.8 r:.2"),
        18,
    )
    play("timpani_roll", "mf > b2:1.9 p r:2.1 | r:4 | r | r | mf > b2:1.9 p r:2.1", 18)

    # 26-32: it climbs
    play(
        "violins_tremolo",
        "mp < [e5 a4]:4 | [c#5 a4]:4 | [e5 b4]:4 | mf [f5 g#4]:2 [f#5 a#4]:1 [f#5 b4]:.8 r:.2 | mf < [e5 a4]:4 | [f#5 a4]:4 | f [e5 g4]:2 [f5 g4]:1.9 r:.1",
        26,
    )
    play(
        "violas_tremolo",
        "mp < [c#4 e4]:4 | [c#4 f#4]:4 | [b3 g4]:4 | mf [c#4 f4]:2 [c#4 f#4]:1 [d4 f#4]:.8 r:.2 | mf < [c#4 e4]:4 | [c#4 f#4]:4 | f [b3 e4]:2 [b3 d4]:1.9 r:.1",
        26,
    )
    play(
        "cellos",
        legato("mp < a2:2 g2 | f#2:4 | e2:4 | mf c#3:2 f#2:1 b2 | mf < a2:2 g2 | f#2:4 | f e2:2 d2:1.9 r:.1"),
        26,
    )
    play(
        "basses",
        legato("p < a1:2 g1 | f#1:4 | e1:4 | mp c#2:2 f#1:1 b1 | mp < a1:2 g1 | f#1:4 | mf e1:2 d2:1.9 r:.1"),
        26,
    )
    play(
        "horn",
        "p < (e4:2 c#4 | c#4:4) | (e4:2 g4 | f4:2 f#4:1.8) r:.2 | mp < (e4:2 c#4 | f#4:4 | mf e4:2 f4:1.9) r:.1",
        26,
    )
    play(
        "bassoon",
        legato("p < c#3:4 | a2:4 | b2:4 | mp g#2:2 a#2:1 b2 | mp < c#3:4 | a2:4 | mf b2:2 b2:1.9 r:.1"),
        26,
    )
    play("timpani_roll", "r:2 pp < d3:1.9 f r:.1", 32)

    # 33-46: the storm. The winds strike the chords in three, and the brass holds
    beat = lambda a, b: f"{a}:1/3. {a}. {a}. {a}. {a}. {a}. {b}. {b}. {b}. {b}. {b}. {b}."  # noqa: E731
    for k in (33, 35):
        play("oboe", "mf " + beat("e5", "e5") + " | " + beat("e5", "e5"), k, level=0.55)
        play("clarinet", "mf " + beat("c5", "b4") + " | " + beat("c5", "b4"), k, level=0.6)
        play("violins_tremolo", "f [e5 c5]:2 [e5 b4] | [e5 c5] [e5 b4]:1.9 r:.1", k)
        play("violas_tremolo", "f [g4 c4]:2 [g4 b3] | [f#4 a#3] [g4 b3]:1.9 r:.1", k)
        play("cellos", legato("f c3:2 e3 | f#2 e3:1.9 r:.1"), k)
        play("basses", legato("f c2:2 e2 | f#1 e2:1.9 r:.1"), k)
        play("horn", legato("mf g3:2 g3 | a#3 b3:1.9 r:.1"), k)
        play("trombone", legato("mf c3:2 b2 | c3 b2:1.9 r:.1"), k, level=0.5)
    play("timpani", "mf r:2 e3:1 r | r:2 e3:1 r | r:2 e3:1 r | r:2 e3:.67 e3 e3", 33)
    for k in (37, 39):
        play("violins_tremolo", "ff [e5 c5]:4 | [c#5 a#4]:2 [f#5 c#5]:1.9 r:.1", k)
        play("violas_tremolo", "ff [g4 c4]:4 | [f#4 a#3]:3.9 r:.1", k)
        play("cellos", legato("ff c3:4 | f#2:3.9 r:.1"), k)
        play("basses", legato("f c2:4 | f#1:3.9 r:.1"), k)
        play("horn", legato("f e4:4 | c#4:3.9 r:.1"), k)
        play("trombone", "f [g3 c3]:4 | [a#3 f#3]:3.9 r:.1", k, level=0.6)
        play("tuba", "f c2:4 | f#2:3.9 r:.1", k, level=0.6)
        play("oboe", "mf " + beat("c5", "c5") + " | " + beat("c#5", "c#5"), k, level=0.55)
        play("clarinet", "mf " + beat("g4", "g4") + " | " + beat("a#4", "a#4"), k, level=0.6)
        play("timpani_roll", "mf < c3:3.9 f r:.1", k)
        play("timpani", "f f#2:.67 c#3 c#3 f#2:1 r", k + 1)
    play(
        "violins_tremolo",
        "ff [e5 c5]:4 | [f5 c#5]:4 | [g5 d5]:4 | [f#5 c#5]:4 | [f#5 c#5]:4 | > [f#5 c#5]:3.9 r:.1",
        41,
    )
    play(
        "violas_tremolo",
        "ff [g4 c4]:4 | [g#4 c#4]:4 | [g4 a#3]:4 | [f#4 a#3]:4 | [f#4 a#3]:4 | > [f#4 a#3]:3.9 r:.1",
        41,
    )
    play("cellos", legato("ff c3:4 | b2:4 | a#2:4 | f#2:4 | f#2:4 | > f#2:3.9 r:.1"), 41)
    play("basses", legato("f c2:4 | b1:4 | a#1:4 | f#1:4 | f#1:4 | > f#1:3.9 r:.1"), 41)
    play("horn", legato("f e4:4 | f4:4 | g4:4 | f#4:4 | f#4:4 | > f#4:3.9 r:.1"), 41)
    play(
        "trombone",
        "f [g3 c3]:4 | [g#3 b2]:4 | [g3 d3]:4 | [a#3 c#3]:4 | [a#3 c#3]:4 | > [a#3 c#3]:3.9 r:.1",
        41,
        level=0.62,
    )
    play("tuba", "f c2:4 | b1:4 | a#1:4 | f#2:4 | f#2:4 | > f#2:3.9 r:.1", 41, level=0.62)
    play("timpani_roll", "mf < c3:3.9 r:.1 | r:4 | r | f f#2:4 | mf > f#2:3.9 pp r:.1", 41)
    s.beat("cymbal_swell", "..x.", 43, 1, level=0.35)
    s.beat("crash", "x...", 44, 1, level=0.35)

    # 47-50: all together down the stairs, each with its bow, and at the bottom nobody is left
    play("violins", legato("f f#5:1 e5 c#5 a#4 | mf f#4 e4 c#4 a#3' | r:4 | r"), 47)
    play("violas", legato("f f#4:1 e4 c#4 a#3 | mf f#3 e3:.9 r:2.1 | mf e4:1 d4 c#4 a#3' | r:4"), 47)
    play(
        "cellos", legato("f f#3:1 e3 c#3 a#2 | mf f#3 e3 c#3 a#2 | mp e3 d3 c#3 a#2 | > p f#2 e2 d2 c#2'"), 47
    )
    play(
        "bassoon", legato("mf f#3:1 e3 c#3 a#2 | f#3 e3 c#3 a#2 | mp e3 d3 c#3 a#2 | > p f#2 e2 d2 c#2'"), 47
    )

    # 51-63: the lake again. What was there has gone by
    play(
        "violins_tremolo",
        "ppp < [d5 b4]:4 | mp [e5 b4]:4 | mf [d5 b4]:4 | [d5 b4]:4 | > [d5 b4]:4 | mp b4 | > b4 | p b4 | b4 | > b4 | pp b4 | ppp b4 | b4:3 r:1",
        51,
        level=0.52,
    )
    play(
        "violas_tremolo",
        "p < [f#4 b3]:4 | mp [g4 b3]:4 | mf [f#4 b3]:4 | [f#4 b3]:4 | > [f#4 b3]:4 | mp f#4 | > f#4 | p d4 | d4 | > f#4 | pp d4 | ppp d4 | d4:3 r:1",
        51,
        level=0.52,
    )
    play(
        "cellos",
        legato(
            "p < b2:4 | mp e2:4 | mf b2:4 | b2 | > b2 | mp b2 | > b2 | p b2 | b2 | > b2 | pp b2 | ppp b2 | b2:3 r:1"
        ),
        51,
    )
    play(
        "basses",
        legato("pp < b1:4 | p e2:4 | mp b1:4 | b1 | > b1 | p b1 | > b1 | pp b1 | b1 | > b1:3.8 r:.2"),
        51,
    )
    play(
        "horn",
        "r:4 | r | r | r | r:2 p < (b3:.5 c#4 d4 e4) | mp f#4:2' r:2 | r:2 pp < (b3:.5 c#4 d4 e4) | > d4:2' r:2",
        51,
    )
    play("timpani_roll", "ppp < b2:4 | pp > b2:2.9 r:1.1", 61)

    s.trim |= {
        "harp": -2,
        "violins": -6,
        "violas": 2,
        "violins_tremolo": 0,
        "violas_tremolo": 0,
        "cellos": 0,
        "basses": -4,
        "horn": 0,
        "oboe": -5,
        "clarinet": -5,
        "bassoon": -4,
        "trombone": -3,
        "tuba": -6,
        "timpani": -4,
        "timpani_roll": -4,
    }
    s.dynamics(
        [
            (0, 0.85),
            (9, 0.95),
            (17.9, 0.9),
            (18, 0.55),
            (25, 0.6),
            (26, 0.85),
            (33, 0.88),
            (37, 0.6),
            (44, 0.7),
            (46, 0.85),
            (50, 0.95),
            (55, 1),
            (63, 0.85),
        ]
    )
