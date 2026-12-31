"""Morning Mood: the sun comes up, once. First the horizon, a held chord and a horn; the woods wake up one by one and answer; it grows without anybody
pushing, and the light arrives when the tune comes back.

Who plays, and why: it is the orchestra of Grieg, and nobody else. Oboe: it shares the tune with the flute in the work, and here it answers. Clarinet and bassoon:
the woods that wake up. Horn: the open air, and the call of the beginning. Strings: the light, held at first and moving (violas) when the sun is out.
Timpani: only to bring the sun."""

HALL = 2.6
ROUND = (24, 2)
WHY = "The tune has closed in bar 24; the last two bars say its end once more, higher, and are for the last time only."
CODA = "ours"  # the arrangement is shorter than the work, and closes in its own way


def write(s, _):
    p = s.play

    # 0-1: the horizon
    p("violins", "pp < b4:3 | p > b4:2.9 r:.1", 0)
    p("cellos", "pp < e2:3 | p > e2:2.9 r:.1", 0)
    p("horn", "r:1 pp < (e3:.5 b3:1.5 | p > e4:2.8) r:.2", 0)

    # 2-5: the flute is high: a floor of strings, and the clarinet answers
    p("violas", "pp < g#3:3 | p (g#3 | a3 | > g#3:2.9) r:.1", 2)
    p("violins", "pp b3:3 | (e4 | e4 | > b3:2.9) r:.1", 2)
    p("cellos", "pp < e2:3 | p (e2 | c#3 | > b2:2.9) r:.1", 2)
    p("bassoon", "r:3 | r | r:1.5 pp < (c#3:.5 e3 a3 | p > g#3:1.5) r", 2)
    p("clarinet", "r:1.5 pp < (g#4:.5 a4 b4 | p e5:1 > b4:1.8) r:.2", 5)

    # 6-9: the flute is low: a bassoon walks under it, almost alone, and the oboe answers
    p("bassoon", "p (g#2:1.5 b2) | (c#3 e3) | (a2 c#3) | > (b2 e3:1.3) r:.2", 6)
    p("violas", "pp b3:3 | (g#3 | e3 | > g#3:2.8) r:.2", 6)
    p("oboe", "r:1.5 pp < (g#4:.5 a4 b4 | p > d5:1.4) r:1.6", 9)

    # 10-13: a cloud goes by, in G. The cellos sing against it, and the bass is plucked
    p(
        "cellos",
        "pp < (g3:1.5 b3) | p (e3:1 g3:.5 b3:1.5) | mp (g3:1 f#3:.5 e3:1.5) | > (c3:1.5 e3:1.4) r:.1",
        10,
    )
    p("basses_pizz", "p g2:1.5 d2 | e2 b1 | e2:1.5 b1 | c2:3", 10, level=0.4)
    p("violas", "pp < d4:3 | p b3:3 | g3:3 | > g3:2.9 r:.1", 10)
    p("horn", "r:3 | r:1.5 pp < (e3:.5 g3 b3 | p > d4:2.8) r:.2", 11)
    p("clarinet", "r:1.5 pp < (e4:.5 g4 a4 | p > f#4:1.4) r:1.6", 13)

    # 14-17: it grows. While the flute holds, the woods climb over the strings that tremble
    p("violas_tremolo", "pp < a3:3 | p b3:3 | < b3:3 | mp a3:3", 14, level=0.5)
    p("violins_tremolo", "pp < d#4:3 | p f#4:3 | < e4:3 | mp d#4:3", 14, level=0.4)
    p("cellos", "pp < d#3:3 | p b2:3 | (b2:1.5 c#3) | < (d#3 f#3)", 14)
    p("basses", "pp < b1:3 | p b1:3 | b1:3 | < mf b1:3", 14)
    p("clarinet", "r:3 | p < (g#3:.5 b3 e4 g#4 b4 e5) | mf (d#5:.5 b4 a4 f#4 a4 b4)", 15)
    p("oboe", "p < (b4:.5 e5 g#5:2) | mf (a5:1.5 f#5)", 16)
    p("horn", "r:3 | p < (b3:3 | mf b3:1.5 a3)", 15)
    p("timpani_roll", "pp < b2:5.9 mf r:.1", 16)

    # 18-21: the sun
    p("violins", "f (g#5:3 | e5:1.5 g#5) | (e5 c#5) | > mf (b4 g#4:1.4) r:.1", 18)
    p(
        "violas",
        "mf (g#3:.5 b3 e4 g#4 e4 b3) | (g#3 c#4 e4 g#4 e4 c#4) | (a3 c#4 e4 a4 e4 c#4) | > (g#3 b3 e4 g#4 e4 b3)",
        18,
    )
    p("clarinet", "mf (g#4:1.5 b4) | (c#5:1.5 g#4) | (a4 e4) | > (g#4:3)", 18)
    p("cellos", "f (e3:1.5 b2) | (c#3:1.5 g#2) | (a2 e3) | > mf (b2:1.5 e3:1.4) r:.1", 18)
    p("basses", "mf e2:3 | c#2 | a1 | > b1:2.9 r:.1", 18)
    p("horn", "f (e3:.5 b3:2.5 | c#4:3) | (e4:1.5 c#4) | > mf b3:2.8 r:.2", 18)
    p("timpani", "mf e3:3 | r | mp a2:3", 18)

    # 22-23: day. Everybody lets go; the horn says again how it began
    p("violins", "p > (g#4:3 | pp e4:2.8) r:.2", 22)
    p("violas", "p > (e4:3 | pp b3:2.8) r:.2", 22)
    p("cellos", "p > (c#3:3 | pp e3:2.8) r:.2", 22)
    p("basses", "pp c#2:3 | e2:2.8 r:.2", 22)
    p("horn", "r:1.5 pp < (b3:.5 g#3 b3 | p > e4:1.4) r:1.6", 23)
    # 24-25: the last time
    p("violins", "pp < (e5:3 | > g#5:3)", 24)
    p("violas", "pp (c#4:3 | > b3:3)", 24)
    p("cellos", "pp (a2:3 | > e3:3)", 24)
    p("basses", "pp a1:3 | > e2:3", 24)
    p("clarinet", "pp (e4:3 | > e4:2.8) r:.2", 24)

    s.trim |= {
        "horn": -3,
        "timpani": -4,
        "timpani_roll": -3,
        "oboe": -3,
        "clarinet": -3,
        "bassoon": -1,
        "violins": -3,
        "basses": -2,
    }
    s.dynamics([(0, 0.95), (16, 0.9), (17, 0.75), (18, 0.72), (21, 0.75), (22, 0.95), (25, 0.95)])
