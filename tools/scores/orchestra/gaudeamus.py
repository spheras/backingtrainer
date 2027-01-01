"""Gaudeamus igitur: it is sung standing up, in the great hall, by people who the night before sang it in a tavern. The hall comes first, with its organ; then the
memory of the tavern, with a piano that is none too serious; and at the end both are the same song. The tune lies low, so nobody stands in front of it.

Who plays, and why. Organ: the hall of the university, that was a chapel. Horn: the call to stand. Plucked cellos and double basses: the procession, that walks
slowly. Piano: the tavern. Bassoon: the eldest of the students. Violas and cellos with the bow: the others, arm in arm. Violins: only the last time, low. Trombones and
timpani: the gowns and the chains of silver, and no louder than they need to be."""

from bt.band import legato

HALL = 2.4
LOUDNESS = -21.5
ROUND = (36, 4)
WHY = "It has ten verses, and nobody remembers more than three. The two bars after the last note are for the last time only."
CODA = "ours"


def write(s, _):
    p = s.play
    bars = " | ".join

    def walk(inst, at, level, dyn="p", low=False):
        n = "g2 d3|c3 g2|d3 a2|g2 d3|g2 d3|c3 g2|d3 f#3|g2 b2|d3 a2|g2 d3|d3 a2|g2 d3|c3 a2|d3 g2|c3 a2|d3 g2".split("|")  # fmt: skip
        d = {"d3": "d2", "f#3": "f#2", "b2": "b2"} if low else {}
        p(inst, f"{dyn} " + bars("{}:1. r {}:1.".format(*[d.get(x, x) for x in b.split()]) for b in n[at[1] : at[2]]), at[0], level=level)  # fmt: skip

    # 0-3: the hall
    p("organ", legato("ppp < [g2 d3 b3]:3 | pp [c3 e3 g3]:3 | > [g2 d3 b3]:3 | [d3 f#3 c4]:2.7 r:.3"), 0)
    p("horn", legato("r:2 ppp < d4:1 | pp > e4:2 d4:1 | b3:2.6 r:.4 | r:3"), 0)

    # 4-11: in procession
    walk("cellos_pizz", (4, 0, 8), 0.46)
    p("organ", legato("ppp < [d3 b3]:3 | pp [e3 g3]:3 | > [f#3 c4]:3 | [d3 b3]:2.7 r:.3 | ppp < [d3 b3]:3 | pp [e3 g3]:3 | > [f#3 c4]:3 | [d3 b3]:2.7 r:.3"), 4)  # fmt: skip

    # 12-19: the eldest
    walk("cellos_pizz", (12, 8, 16), 0.44)
    walk("basses_pizz", (12, 8, 16), 0.4, low=True)
    p("bassoon", legato("ppp < f#3:3 | pp g3:1 > f#3:1.7 r:.3 | ppp < d3:3 | pp b2:1 > d3:1.7 r:.3 | ppp < e3:3 | pp d3:1 > c3 b2 | < a2:2 c3:1 | > d3:2 b2:.7 r:.3"), 12)  # fmt: skip
    p("violas", legato("ppp < c4:3 | pp b3:1 > d4:1.7 r:.3 | ppp < c4:3 | pp d4:1 > a3:1.7 r:.3 | ppp < g3:2 a3:1 | pp > b3:1 a3 g3 | ppp < a3:3 | > g3:1 f#3 g3:.7 r:.3"), 12)  # fmt: skip

    # 20-27: the night before
    oom = {"G": "g2:1 [g3 b3 d4]:.5. r [g3 b3 d4]. r", "C": "c3:1 [g3 c4 e4]:.5. r [g3 c4 e4]. r", "D": "d3:1 [f#3 a3 c4]:.5. r [f#3 a3 c4]. r", "g": "d3:1 [g3 b3 d4]:.5. r [g3 b3 d4]. r"}  # fmt: skip
    p("piano", "p " + bars(oom[x] for x in "GCDgGCDg"), 20, level=0.46)
    p("basses_pizz", "p " + bars(f"{x}:1. r:2" for x in "g2 c3 d2 g2 g2 c3 d2 g2".split()), 20, level=0.42)
    p(
        "bassoon",
        "r:3 | r:1 p c3:.5. b2. a2. g2. | r:3 | r:1 p g2:.5. b2. d3:1. | r:3 | r:1 p c3:.5. b2. a2. g2. | r:3 | r:1 p d3:.5. b2. g2:1.",
        20,
        level=0.36,
    )
    s.beat("tambourine", ".oo", 20, 8, level=0.16)

    # 28-35: everybody stands up
    walk("basses_short", (28, 8, 16), 0.46, "mp", low=True)
    p("piano", "mp " + bars(["[d2 d3]:1 [f#3 a3 c4] [f#3 a3]", "[g2 g3]:1 [d3 a3] [f#3 a3]", "[d2 d3]:1 [f#3 a3 c4] [f#3 a3]", "[g2 g3]:1 [d3 a3] [f#3 a3]", "[c2 c3]:1 [e3 g3] [a2 e3]", "[d2 d3 b3]:1 [d3 f#3 c4] [g2 d3 b3]", "[c2 c3]:1 [e3 g3] [a2 e3]", "[d2 d3 b3]:1 [d3 f#3 c4] [g2 d3 b3]"]), 28, level=0.48)  # fmt: skip
    p("violins", legato("pp < a4:3 | p d5:1 > d5:1.7 r:.3 | pp < a4:3 | p b4:1 > a4:1.7 r:.3 | pp < e5:2 c5:1 | p > b4:1 c5 b4 | pp < e5:2 c5:1 | p > d5:1 c5 b4:.7 r:.3"), 28)  # fmt: skip
    p("violas", legato("pp < c4:3 | p b3:1 > d4:1.7 r:.3 | pp < c4:3 | p d4:1 > f#4:1.7 r:.3 | pp < g4:2 e4:1 | p > d4:3 | pp < g4:2 e4:1 | p > d4:2 d4:.7 r:.3"), 28)  # fmt: skip
    p("cellos", legato("pp < d3:3 | p g3:1 > f#3:1.7 r:.3 | pp < a3:3 | p g3:1 > d3:1.7 r:.3 | pp < c3:2 a2:1 | p > d3:2 g2:1 | pp < c3:2 a2:1 | p > d3:2 g2:.7 r:.3"), 28)  # fmt: skip
    p("horn", legato("ppp < f#3:3 | pp > g3:1 a3:1.7 r:.3 | ppp < f#3:3 | pp > g3:1 a3:1.7 r:.3 | ppp < c4:3 | pp > b3:1 a3 b3 | ppp < c4:3 | pp > b3:1 a3 g3:.7 r:.3"), 28)  # fmt: skip
    p(
        "trombone",
        legato("ppp < e3:2 a3:1 | pp > g3:1 f#3 d3 | ppp < e3:2 a3:1 | pp > g3:1 f#3 d3:.7 r:.3"),
        32,
    )
    p("timpani", "mp " + bars(f"{x}:1 r:2" for x in "d2 g2 d2 g2 c3".split()) + " | d2:1 d2 g2 | c3:1 r:2 | d2:1 d2 g2", 28, level=0.34)  # fmt: skip

    # 36-37: and sit down
    p("organ", legato("pp > [c3 e3 a3]:2 [d3 f#3 c4]:1 | [g2 d3 b3]:2.7 r:.3"), 36)
    p("piano", "p > [c3 e3 a3]:2 [d3 f#3 c4]:1 | pp [g2 d3 g3 b3]!:3", 36, level=0.42)
    p("horn", "ppp > (e4:2 d4:1 | b3:2.6) r:.4", 36)

    s.trim |= {"piano": -2, "organ": -2, "horn": -2, "bassoon": -4, "bassoon_short": -9, "violins": -7, "violas": -1, "cellos": 0, "trombone": -1, "timpani": -3, "basses_pizz": -4, "basses_short": -2}  # fmt: skip
    s.dynamics([(0, 0.95), (3, 0.95), (4, 0.78), (11, 0.78), (12, 0.75), (19, 0.75), (20, 0.72), (27, 0.72), (28, 0.43), (35, 0.38), (36, 0.85), (37, 0.9)])  # fmt: skip
