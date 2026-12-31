"""The Barcarolle: a boat on a canal at night, that never stops rocking; one voice, then two, and at the end only the water. What the band says of its own is
that rocking, down and up in each half of a bar, and a call, E C B C, from another boat.

Who plays, and why. Harp: the water, as in the opera. Clarinet: in the opera two people sing it, and the second goes along under the first; here the
flute is one and the clarinet the other. Cellos and double basses: the tonic, that does not move under the harmony, like the bottom of the canal. Violins and
violas: first plucked, for the guitar that every boat has, and then bowed when the tune climbs. Oboe: the other boat. Horn and bassoon: only where it opens."""

from bt.band import legato

HALL = 2.8
ROUND = (52, 4)
WHY = "It is a song for a boat that goes nowhere in particular: it comes back as many times as one likes. The four bars after it are for the last time only."
CODA = "ours"

A = "C G7 | C G7 | C G7 | C F | C G7 | C G7 | C G7 | C"
B = "C F | G7 C | G7 F | C | C F | G7 C | G7 F | C"
VOICE = """c4:1 d4:.5 d4:1 c4:.5) | (c4:.5 b3 d4 d4:1 c4:.5) | (c4:.5 b3 d4 d4:1 c4:.5) | > (c4:1 f4:.5 f4:1 e4:.5)
     | pp < (c4:1 d4:.5 d4:1 c4:.5) | (c4:.5 b3 d4 d4:1 c4:.5) | > (c4:.5 b3 d4 d4:1 c4:.5) | c4:2.6 r:.4"""


def write(s, _):
    p, H = s.play, s.harmony
    # without the notes a semitone from the tune, that leans on the F over the chord of C and on the E over that of G
    chord = {
        "violas_pizz": {"C": "[g3 c4]", "G7": "[g3 b3 d4]", "F": "[a3 c4]"},
        "violins_pizz": {"C": "[c4 g4]", "G7": "[b3 d4 g4]", "F": "[a3 c4]"},
    }

    def water(line, at, level, hi=67):
        s.add("harp", H(line, at).arpeggio(43, hi, "0 2 3 4 3 2"), level=level)

    def guitars(line, at, inst, level):
        halves = [(x.split() * 2)[:2] for x in line.split(" | ")]
        p(
            inst,
            "p " + " | ".join(" ".join(f"r:.5 {chord[inst][c]} {chord[inst][c]}" for c in h) for h in halves),
            at,
            level=level,
        )

    # 0-3: the water
    water("C | F | C | G7", 0, 0.36)
    p("basses", legato("ppp < c2:3 | c2 | pp c2 | > c2:2.8 r:.2"), 0)
    p("violins", "ppp < (e4:3 | f4 | pp g4 | > f4:2.8) r:.2", 0)
    p("oboe", "r:3 | r:1.5 ppp < (e5:.5 c5 b4 | > c5:2.6) r:.4", 0)

    # 4-11: one voice
    water(A, 4, 0.36)
    p("basses_pizz", "p " + " | ".join(["c2:3"] * 8), 4, level=0.46)
    p(
        "cellos",
        legato("ppp < g3:3 | pp g3:3 | g3 | > g3:1.5 f3 | < c4:1.5 b3 | c4 b3 | > c4 b3 | c4:2.8 r:.2"),
        4,
    )

    # 12-19: it climbs, and from another boat somebody answers
    water(B, 12, 0.36)
    p(
        "basses",
        legato(
            "pp < c2:1.5 f2 | p g2 c2 | > g2 f2 | c2:2.8 r:.2 | pp < c2:1.5 f2 | p g2 c2 | > g2 f2 | c2:2.8 r:.2"
        ),
        12,
    )
    p(
        "violins",
        legato(
            "pp < e4:1.5 f4 | p f4 e4 | > d4 c4 | c4:2.8 r:.2 | pp < e4:1.5 f4 | p f4 e4 | > d4 c4 | c4:2.8 r:.2"
        ),
        12,
    )
    p(
        "violas",
        legato(
            "ppp < c4:3 | pp d4:1.5 g3 | > b3 a3 | g3:2.8 r:.2 | ppp < c4:3 | pp d4:1.5 g3 | > b3 a3 | g3:2.8 r:.2"
        ),
        12,
    )
    p("oboe", "r:1 pp < (e5:.5 c5:1 b4:.5 | > c5:1.8) r:1.2", 15)
    p("oboe", "r:1 pp < (e5:.5 c5:1 b4:.5 | > c5:1.8) r:1.2", 19)

    # 20-27: two voices, and a guitar
    p("clarinet", "pp < (" + VOICE, 20)
    guitars(A, 20, "violas_pizz", 0.36)
    p("cellos_pizz", "p " + " | ".join(["c3:1.5 g2"] * 7 + ["c3:3"]), 20, level=0.5)

    # 28-35: the cellos go down to the water
    guitars(A, 28, "violins_pizz", 0.34)
    p("basses_pizz", "p " + " | ".join(["c2:3"] * 8), 28, level=0.5)
    p(
        "cellos",
        legato("pp < c3:1.5 d3 | p g3 b3 | c4 d4 | > c4 a3 | < g3 b3 | p c4 b3 | > g3 d3 | c3:2.8 r:.2"),
        28,
    )
    p("harp", "p [c3 g3 c4]!:3", 28, level=0.34)
    p("harp", "r:3 | p r:.5 g3 c4 e4 g4 c5", 34, level=0.34)

    # 36-43: where it opens
    water(B, 36, 0.42, 72)
    p(
        "basses",
        legato(
            "p < c2:1.5 f2 | mp g2 c2 | > g2 f2 | c2:2.8 r:.2 | p < c2:1.5 f2 | mf g2 c2 | > g2 f2 | p c2:2.8 r:.2"
        ),
        36,
    )
    p(
        "bassoon",
        "p < (c3:1.5 f3 | mp g3 e3 | > d3 c3 | c3:2.8) r:.2 | p < (c3:1.5 f3 | mf g3 e3 | > d3 c3 | p c3:2.8) r:.2",
        36,
    )
    p(
        "violins",
        legato(
            "p < e5:1.5 f5 | mp d5 e5 | > d5 c5 | c5:1.5 e5 | p < e5 f5 | mf d5 e5 | > d5 c5 | p e4:2.8 r:.2"
        ),
        36,
    )
    p(
        "violas",
        legato(
            "p < c4:3 | mp d4:1.5 c4 | > b3 a3 | g3:2.8 r:.2 | p < c4:3 | mf f4:1.5 e4 | > d4 c4 | p g3:2.8 r:.2"
        ),
        36,
    )
    p(
        "horn",
        "pp < (g3:1.5 a3 | p g3:3 | > g3:1.5 a3 | g3:2.8) r:.2 | pp < (g3:1.5 a3 | mp b3 c4 | > g3 a3 | p g3:2.8) r:.2",
        36,
    )
    s.beat("triangle", "x.....", 36, 8, level=0.22)

    # 44-51: the two again, and it is late
    p("clarinet", "pp < (" + VOICE, 44)
    water(A, 44, 0.32)
    p("violins_tremolo", "ppp g5:3 | g5 | g5 | g5:1.5 a5 | > g5:3 | g5 | g5 | g5:2.8 r:.2", 44, level=0.34)
    p("basses_pizz", "p " + " | ".join(["c2:3"] * 8), 44, level=0.44)
    p("cellos", legato("ppp g3:3 | g3 | g3 | > g3:1.5 a3 | c4:1.5 b3 | c4 b3 | c4 b3 | c4:2.8 r:.2"), 44)

    # 52-55: the water
    water("C | F | C", 52, 0.3)
    p("basses", legato("pp c2:3 | c2 | > c2:5 r:1"), 52)
    p("oboe", "r:1 pp (e5:.5 c5:1 b4:.5 | > c5:2.6) r:.4", 52)
    p("violins", "ppp (g4:3 | a4 | > g4:4.6) r:1.4", 52)
    p("harp", "pp [c3 g3 c4 e4 g4]!:3", 55, level=0.32)

    s.trim |= {
        "violas_pizz": -4,
        "violins_pizz": -4,
        "basses_pizz": -3,
        "harp": -3,
        "violins": -6,
        "clarinet": -4,
        "oboe": -7,
        "horn": -5,
        "bassoon": -5,
        "cellos": -2,
        "violas": -3,
        "basses": -2,
    }
    s.dynamics([(0, 0.95), (12, 0.9), (20, 0.95), (35, 0.9), (36, 0.64), (43, 0.72), (44, 0.95)])
