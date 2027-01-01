"""Canon in D: a real canon in three voices. A bass alone; the violins say what the flute has just said, a clarinet what the violins said, and at the
end a harp and an oboe. Nobody has a figure of accompaniment for its own sake: what grows is how many are singing."""

import re

from bt.band import legato

HALL = 2.4
ROUND = (28, 4)
WHY = "The ground never stops, and its first note is the one where the last variation lands; only the held chord of the end is left for the last time."
CODA = "work"

V1 = "(f#5:2 e5) | (d5 c#5) | (b4 a4) | (b4 c#5)'"
V2 = "(d5:2 c#5) | (b4 a4) | (g4 f#4) | (g4 e4)'"
V3 = "(d5:1 f#5) (a5 g5) | (f#5 d5) (f#5 e5) | (d5 b4) (d5 a5) | (g5 b5) (a5 g5)'"
V4 = """(d5:.5 c#5 d5 d4) (c#4 a4 e4 f#4) | (d4 d5) (c#5 b4) (c#5 f#5) (a5 b5) | (g5 f#5 e5 g5) (f#5 e5 d5 c#5)
 | (b4 a4 g4 f#4 e4 g4 f#4 e4)'"""
V5 = """a5:.5 (f#5:.25 g5) a5:.5 (f#5:.25 g5) (a5 a4 b4 c#5) (d5 e5 f#5 g5) | f#5:.5 (d5:.25 e5) f#5:.5 (f#4:.25 g4) (a4 b4 a4 g4) (a4 f#4 g4 a4)
 | g4:.5 (b4:.25 a4) g4:.5 (f#4:.25 e4) (f#4 e4 d4 e4) (f#4 g4 a4 b4) | g4:.5 (b4:.25 a4) b4:.5 (c#5:.25 d5) (a4 b4 c#5 d5) (e5 f#5 g5 a5)"""
GROUND = "d3:2 a2 | b2 f#2 | g2 d2 | g2 a2"
CHORDS = "D A | Bm F#m | G D | G A"


def write(s, _):
    p, H = s.play, s.harmony

    # The ground, that never changes its notes, and does change its voice: plucked, bowed, plucked again under the fast notes, and with everybody
    p("cellos_pizz", "mp " + GROUND, 0, level=0.5)
    p("cellos_pizz", "p " + GROUND, 4, level=0.42)
    p("basses_pizz", "p d2:2 a1 | b1 f#1 | g1 d2 | g1 a1", 4, level=0.36)
    p("cellos", legato("pp < (d3:2 a2) | (b2 f#2) | p (g2 d3) | > (g2 a2:1.9) r:.1"), 8)
    p("cellos", legato("p (d3:2 a2) | (b2 f#2) | (g2 d3) | (g2 a2:1.9) r:.1"), 12)
    p("basses", "pp d2:2 a1 | b1 f#1 | g1 d2 | g1 a1:1.9 r:.1", 12)
    p("cellos", legato("p < (d3:2 a2) | (b2 f#2) | mp (g2 d3) | (g2 a2:1.9) r:.1"), 16)
    p("basses", "p d2:2 a1 | b1 f#1 | g1 d2 | g1 a1:1.9 r:.1", 16)
    p("cellos_pizz", "mf " + GROUND, 20, level=0.5)
    p("basses", "p < d2:2 a1 | b1 f#1 | g1 d2 | mp g1 a1", 20)
    p("cellos", legato("mf d3:2 a2 | b2 f#2 | > g2 d3 | g2 a2 | p d3:4"), 24)
    p("basses", "mf d2:2 a1 | b1 f#1 | > g1 d2 | g1 a1 | p d2:4", 24)

    # What fills it: an organ far away, a lute, and later the harp
    p("organ", "r:4 | r | pp [b3 d4 g4]:2 [a3 d4 f#4] | [b3 d4 g4] [a3 c#4 e4]", 0, level=0.25)
    for at in (4, 8, 12):
        s.add("organ", H(CHORDS, at).pad(55, 69, 3), level=0.25 if at < 12 else 0.3)
    p(
        "guitar",
        """p [d3 a3 d4 f#4]!:1.5 a3:.5 [a2 e3 c#4]!:1.5 e3:.5 | [b2 f#3 d4]!:1.5 b3:.5 [f#2 c#3 a3]!:1 c#4:.5 a3
 | [g2 d3 b3]!:1.5 d4:.5 [d3 a3 f#4]!:1.5 d4:.5 | [g2 d3 b3]!:1 d4:.5 b3 [a2 e3 a3]!:.5 c#4 e4 c#4""",
        4,
        level=0.42,
    )
    p(
        "guitar",
        """p d3:.5 a3 f#4 d4 a2 e3 c#4 e4 | b2 f#3 d4 b3 f#2 c#3 a3 c#4 | g2 d3 b3 g3 d3 a3 d4 f#4
 | g2 d3 g3 b3 a2 e3 a3 c#4""",
        8,
        level=0.38,
    )
    s.add("harp", H(CHORDS, 12).arpeggio(45, 78, "0 3 2 4 3 5 4 2"), level=0.34)
    p(
        "guitar",
        "p [d3 a3]:1 f#4 [a2 e3] c#4 | [b2 f#3] d4 [f#2 c#3] a3 | [g2 d3] b3 [d3 a3] f#4 | [g2 d3] b3 [a2 e3] c#4",
        16,
        level=0.38,
    )
    s.add("violas_pizz", H(CHORDS, 20).strum(54, 69, 2, ".x.x.x.x"), level=0.34)
    p("harp", "p [d3 a3 d4 f#4 a4 d5]!:4", 28)

    # The canon. The violins, four bars behind the flute
    p("violins", legato("pp < " + V1.replace("(b4 a4)", "p (b4 a4)")), 8)
    p("violins", legato("p " + V2), 12)
    p("violins", legato("p < " + V3.replace("(d5 b4)", "mp (d5 b4)")), 16)
    p("violins", "p " + V4.replace("(b4 a4", "> (b4 a4").replace(" e4)'", " pp e4)'"), 20)
    # Its semiquavers are too fast for the bows: they are plucked, by a harp and the violins, and the bows sing over them
    for k, l in (("harp", 0.4), ("violins_pizz", 0.38)):
        p(k, re.sub(r"[()]", "", V5), 24, level=l)
    p("violins", legato("p < a4:4 | f#4:2 a4 | mp d5:4~ | > d5:2 e5"), 24)
    # …a clarinet, four more behind, an octave lower
    p("clarinet", "pp < " + V1.replace("(b4 a4)", "p (b4 a4)"), 12, shift=-12)
    p("clarinet", "p " + V2, 16, shift=-12)
    p("clarinet", "mp " + V3, 20, shift=-12)
    # …and at the end the oboe takes the third voice at its own height
    p("oboe", "p < " + V4.replace("(g5 f#5 e5 g5)", "mp (g5 f#5 e5 g5)"), 24)

    # Held behind: a horn that goes up when the bass goes down
    p("horn", "pp < (a3:2 c#4) | p (d4 c#4) | (b3 a3) | > (b3 c#4:1.8) r:.2", 16)
    p("horn", "p < (d4:2 c#4) | (b3 a3) | mp (b3 d4) | (d4 c#4:1.8) r:.2", 20)
    p("horn", "mf (d4:2 c#4) | (d4 c#4) | > (b3 a3) | (d4 c#4) | p a3:4", 24)
    p("violas", legato("pp < (f#4:2 e4) | (d4 c#4) | p (d4 f#4) | > (d4 e4:1.8) r:.2"), 16)
    p("violas", legato("mp < (a3:2 e4) | mf (f#4 a4) | > (g4 f#4) | (d4 e4) | p f#4:4"), 24)
    p(
        "trombone",
        "p < [f#3 a3]:2 [e3 a3] | mp [f#3 b3] [f#3 a3] | > [d3 g3] [f#3 a3] | [d3 g3] [e3 a3]:1.8 r:.2",
        24,
        level=0.45,
    )
    p("timpani", "p d3:2 a2 | r:4 | r | r | mp d3:2 a2 | r:4 | g2:2 d3 | r:2 a2 | pp d3:4", 20)
    p("timpani_roll", "pp < a2:1.9 p r:.1", 23.5)
    p("violins", "p > d5:4", 28)
    p("oboe", "pp > a4:4", 28)

    s.trim |= {
        "guitar": -9,
        "violins": 1,
        "oboe": -2,
        "clarinet": 0,
        "organ": -1,
        "harp": 1,
        "trombone": -6,
        "timpani": -4,
        "timpani_roll": -4,
        "horn": -4,
        "basses": -2,
        "violas_pizz": 2,
        "cellos_pizz": -1,
    }
    s.dynamics([(0, 0.9), (16, 0.9), (20, 0.9), (24, 0.95), (28, 0.85)])


def back(s, at):
    """The last variation lands on the ground that begins again: the voices let go one by one, coming down with the tune, until the bass is alone"""
    p = s.play
    p("violins", "mp > (d5:2 c#5) | p (b4 a4) | > pp (g4:2 f#4:1.8) r:.2", at)
    p("violas", "mp > (f#4:2 e4) | pp (d4 c#4:1.8) r:.2", at)
    p("cellos", "mp > (d3:2 a2) | pp (b2 f#2:1.8) r:.2", at)
    p("horn", "p > a3:3.8 r:.2", at)
    p("oboe", "p > a4:3.8 r:.2", at)
    p("harp", "p [d3 a3 d4 f#4 a4 d5]!:4", at)
