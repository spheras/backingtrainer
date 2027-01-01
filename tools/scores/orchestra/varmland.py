"""Oh, Värmland: somebody who has gone away remembers the hills, one evening, at a piano. A river comes into the memory, since this is the tune that Smetana's river
sings; for four bars there is only water and a horn on the other bank. Then the whole valley is there, and at the end, again, the piano.

Who plays, and why. Piano: who remembers, alone in a room. Cellos: the first voice that answers, as low as a hum. Violins and violas: the hills, one behind the other.
Harp and plucked violins: the water; it is with them that Smetana makes his river be born. Horn: the other bank. Bassoon and double basses: the ground of the valley, only
when all of it is seen."""

from bt.band import legato

HALL = 2.3
LOUDNESS = -21.5
ROUND = (30, 2)
WHY = "It is a song with several verses. The two bars after the last note are for the last time only."
CODA = "ours"

Am = "a2:.5 e3 a3 c4 e4 c4 a3 e3"
E = "e2:.5 b2 g#3 b3 d4 b3 g#3 b2"
MOVE = "a2:.5 e3 c4 e3 d3 a3 g2 f3"
C = "c3:.5 g3 c4 e4 g4 e4 c4 g3"
DmE = "d3:.5 a3 d4 f4 d4 a3 e3 g#3"
G = "g2:.5 d3 g3 b3 f4 b3 g3 d3"
VERSE = [Am, E, MOVE, C, DmE, Am, E]


def write(s, _):
    p = s.play
    bars = " | ".join

    # 0-1: an evening
    p("piano", "p " + bars([Am, "e2:.5 b2 g#3 b3 d4:2"]), 0, level=0.46)

    # 2-9: who remembers, alone
    p("piano", "p " + bars([*VERSE, "a2:.5 e3 a3 c4 e4:2"]), 2, level=0.46)
    p("cellos", legato("ppp < c3:4 | pp d3 | e3:2 f3 | > e3:3.6 r:.4 | ppp < f3:3 d3:1 | pp c3:4 | > b2 | c3:2.6 r:1.4"), 2)  # fmt: skip

    # 10-17: the hills
    p("piano", "p " + bars([*VERSE, "a2:.5 e3 a3 c4 e4:2"]), 10, level=0.44)
    p("violins", legato("ppp < e4:4 | pp d4 | e4:2 d4 | > e4:3.6 r:.4 | ppp < f4:3 d4:1 | pp e4:4 | > d4 | c4:3.4 r:.6"), 10)  # fmt: skip
    p("violas", legato("ppp < a3:4 | pp g#3 | a3:3 b3:1 | > g3:3.6 r:.4 | ppp < a3:3 g#3:1 | pp a3:4 | > g#3 | a3:3.4 r:.6"), 10)  # fmt: skip
    p("cellos", legato("ppp < a2:4 | pp b2 | a2:2 d3:1 g2 | > c3:3.6 r:.4 | ppp < d3:3 e3:1 | pp a2:4 | > e2 | a2:3.4 r:.6"), 10)  # fmt: skip

    # 18-21: only the water, and the other bank
    water = ["c3:.5 g3 c4 e4 g4 c5 g4 e4", "g2:.5 d3 g3 b3 d4 f4 d4 b3", "a2:.5 e3 a3 c4 e4 a4 e4 c4", "e2:.5 b2 e3 g#3 b3 d4 b3 g#3"]  # fmt: skip
    p("harp", "p " + bars(water), 18, level=0.5)
    p(
        "violins_pizz",
        "p r:1 g4:.5. r e4. r g4. r | r:1 f4:.5. r d4. r f4. r | r:1 e4:.5. r c4. r e4. r | r:1 d4:.5. r b3. r d4. r",
        18,
        level=0.34,
    )
    p("horn", legato("ppp < c4:4 | pp b3 | < a3 | > g#3:3.6 r:.4"), 18)
    p("cellos", legato("ppp < c3:4 | pp g2 | < a2 | > e2:3.6 r:.4"), 18)

    # 22-29: the whole valley
    p("piano", "mp " + bars([*VERSE, "a2:.5 e3 a3 c4 e4:2"]), 22, level=0.5)
    p("harp", "p " + bars(["r:.5 a3 c4 e4 a4 e4 c4 a3", "r:.5 g#3 b3 d4 g#4 d4 b3 g#3", "r:.5 a3 c4 e4 f4 d4 b3 g3", "r:.5 g3 c4 e4 g4 e4 c4 g3", "r:.5 a3 d4 f4 a4 f4 d4 b3", "r:.5 a3 c4 e4 a4 e4 c4 a3", "r:.5 g#3 b3 d4 g#4 d4 b3 g#3"]), 22, level=0.3)  # fmt: skip
    p("violins", legato("pp < c5:4 | p d5 | < e5:2 d5 | p > c5:3.6 r:.4 | pp < a4:3 g#4:1 | p a4:4 | > g#4 | a4:3.6 r:.4"), 22)  # fmt: skip
    p("violas", legato("pp < e4:4 | p g#3 | < a3:2 f4:1 d4 | p > e4:3.6 r:.4 | pp < f4:3 d4:1 | p e4:4 | > d4 | c4:3.6 r:.4"), 22)  # fmt: skip
    p("cellos", legato("pp < a2:4 | p e3 | < a3:2 f3:1 g3 | p > c3:3.6 r:.4 | pp < d3:3 e3:1 | p c3:4 | > e3 | a2:3.6 r:.4"), 22)  # fmt: skip
    p("basses", legato("ppp < a2:4 | pp e2 | < a2:2 d2:1 g2 | pp > c3:3.6 r:.4 | ppp < d2:3 e2:1 | pp a2:4 | > e2 | a2:3.6 r:.4"), 22)  # fmt: skip
    p("bassoon", legato("ppp < e3:4 | pp d3 | < e3:2 a3:1 b3 | pp > g3:3.6 r:.4 | ppp < a3:3 b3:1 | pp a3:4 | > b3 | e3:3.6 r:.4"), 22)  # fmt: skip
    p("horn", legato("ppp < a3:4 | pp > b3 | c4:2.6 r:1.4"), 27)

    # 30-31: and the piano, again
    p("piano", "p > d3:.5 a3 d4 f4 e2 b2 g#3 d4 | pp [a2 e3 a3 c4 e4]!:4", 30, level=0.44)
    p("cellos", "ppp < (f3:2 > e3 | c3:3.4) r:.6", 30)

    s.trim |= {"harp": -3, "violins": -5, "violas": -3, "cellos": 1, "basses": -1, "bassoon": -3, "horn": -2, "violins_pizz": -3}  # fmt: skip
    s.dynamics([(0, 1), (9, 1), (10, 0.9), (17, 0.9), (18, 0.95), (21, 0.95), (22, 0.66), (29, 0.64), (30, 1.05), (31, 1.05)])  # fmt: skip
