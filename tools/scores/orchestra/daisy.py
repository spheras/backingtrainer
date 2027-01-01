"""Daisy Bell: somebody proposes marriage with no money for a carriage: there is only a bicycle, but it has two saddles. It is heard to start, with its bell, and it goes
light and a little wobbly. The second time they both pedal. At the end it is lost round a corner, and the bell rings once more.

Who plays, and why. Piano: the one of the music halls where the song was born, one bass and two chords. Triangle and glockenspiel: the bell. Plucked double basses and
bassoon: the one who pedals and is short of breath. Clarinet: the other one, who laughs. Violins, violas and cellos with the bow: the second time, for it was a
proposal after all."""

from bt.band import legato

HALL = 1.6
LOUDNESS = -20.5
ROUND = (68, 4)
WHY = "It is a waltz and a chorus to be sung by everybody; the bicycle goes round the block. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "A7": ("a2", "e3", "[g3 c#4 e4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = [x.strip() for x in piece.chords.split("|")]
    foot = [V[c][1 if k % 2 and c == song[k - 1] else 0] for k, c in enumerate(song)]

    def waltz(inst, a, b, level, dyn="p", bass=True):
        cut = (lambda c: "[" + c.split(" ", 1)[1]) if "violins" in inst else str
        p(inst, f"{dyn} " + bars((f"{foot[k]}:1" if bass else "r:1") + f" {cut(V[song[k]][2])}:.5. r {cut(V[song[k]][2])}:.5. r" for k in range(a, b)), a, level=level)  # fmt: skip

    def pedal(inst, a, b, level, dyn="p"):
        deep = {"d3": "d2", "e3": "e2"} if "basses" in inst else {}
        p(inst, f"{dyn} " + bars(f"{deep.get(n, n)}:1. r:2" for n in foot[a:b]), a, level=level)

    def bell(at):
        p("glockenspiel", "p d6:.25 d6 d6 d6 r:2", at, level=0.34)
        s.beat("triangle", "x..", at, 1, level=0.2)

    # 0-3: it starts
    bell(0)
    waltz("piano", 0, 3, 0.44)
    p("piano", "p d3:1. r:2", 3, level=0.44)
    p("clarinet", "r:3 | r:1 pp < (g4:1 a4 | b4:1 a4 g4 | > a4:2) r:1", 0)

    # 4-19: the one who proposes
    waltz("piano", 4, 20, 0.46)
    pedal("basses_pizz", 4, 20, 0.38)
    p("bassoon", "p d3:.5. r f#3. r g3. r", 11, level=0.38)
    p("clarinet", legato("ppp < f#4:3 | pp > a4:2.6 r:.4"), 18)

    # 20-35: with arguments
    waltz("piano", 20, 36, 0.44)
    pedal("basses_pizz", 20, 36, 0.4)
    waltz("violas_pizz", 20, 36, 0.32, bass=False)
    p("bassoon", legato("pp < f#3:3 | a3 | > b3 | g3:3 | pp < g3:3 | e3 | > f#3 | d3:3 | pp < b2:3 | d3 | b2 | > d3 | < g3 | f#3 | > d3:2.6 r:.4"), 20)  # fmt: skip
    bell(35)

    # 36-51: both of them pedal
    waltz("piano", 36, 52, 0.42)
    pedal("basses_pizz", 36, 52, 0.42)
    p("violins", legato("ppp < g4:3~ | g4 | pp b4~ | > b4 | < c5~ | c5 | > b4~ | b4:3 | ppp < c5:3 | pp a4 | > g4 | b4 | < c#5~ | c#5 | > c5~ | c5:2.6 r:.4"), 36)  # fmt: skip
    p("violas", legato("ppp < b3:3 | d4~ | pp d4 | > b3 | < e4 | c4 | > d4 | b3:3 | ppp < c4:3 | pp f#4 | > d4 | e4~ | < e4~ | e4 | > f#4 | d4:2.6 r:.4"), 36)  # fmt: skip
    p("cellos", legato("ppp < g3:3~ | g3 | pp d3 | > b2 | < c3~ | c3 | > b2 | g2:3 | ppp < a2:3 | pp d3 | > g3 | e3 | < c#3 | a2 | > d3~ | d3:2.6 r:.4"), 36)  # fmt: skip
    p("clarinet", "r:1 ppp < (d5:1 > b4:.9) r:.1", 43)

    # 52-67: and it flies
    waltz("piano", 52, 68, 0.48, "mp")
    pedal("basses_pizz", 52, 68, 0.46, "mp")
    pedal("cellos_pizz", 52, 68, 0.38, "mp")
    waltz("violas_pizz", 52, 68, 0.36, "mp", bass=False)
    waltz("violins_pizz", 52, 68, 0.32, "mp", bass=False)
    p("violins", legato("pp < a4:3~ | a4 | p b4 | > d5:3 | pp < d5:3 | c5~ | p c5 | > a4:3 | pp < d5:3 | c5 | p b4 | > f#4 | < g4 | f#4 | > b4~ | b4:2.6 r:.4"), 52)  # fmt: skip
    p("violas", legato("pp < f#4:3~ | f#4 | p d4 | > b3:3 | pp < d4:3 | e4 | p f#4 | > c4:3 | pp < d4:3 | f#4 | p d4 | > c4 | < b3 | c4 | > d4~ | d4:2.6 r:.4"), 52)  # fmt: skip
    p("bassoon", legato("pp < a2:3 | d3 | p g3~ | > g3:3 | pp < b2:3 | c3 | p a2 | > d3:3 | pp < b2:3 | a2 | p b2 | > d3 | < g3 | d3 | > g2~ | g2:2.6 r:.4"), 52)  # fmt: skip
    p("horn", legato("ppp < d4:3 | c4 | pp b3 | > d4 | < b3 | c4 | > d4~ | d4:2.6 r:.4"), 60)
    s.beat("triangle", "o..", 52, 15, level=0.16)
    bell(67)

    # 68-71: round the corner
    p("piano", "p > g2:1 [g3 b3 d4]:.5. r [g3 b3 d4]. r | d3:1 [f#3 a3 c4]:.5. r [f#3 a3 c4]. r | pp g2:1 [g3 b3 d4]:.5. r [g3 b3 d4]. r | [g2 d3 g3 b3 d4]!:3", 68, level=0.44)  # fmt: skip
    pedal("basses_pizz", 68, 70, 0.36)
    p("clarinet", "r:1 pp < (d5:1 b4 | > a4:1 f#4 a4 | g4:2.4) r:.6", 68)
    bell(70)

    s.trim |= {"bassoon_short": -10, "violins": -5, "violas": -4, "cellos": -3, "bassoon": -5, "clarinet": -6, "horn": -6, "basses_pizz": -4, "glockenspiel": -8}  # fmt: skip
    s.dynamics([(0, 0.95), (3, 0.9), (4, 0.72), (19, 0.72), (20, 0.8), (35, 0.8), (36, 0.85), (51, 0.9), (52, 0.62), (67, 0.6), (68, 1), (71, 1)])  # fmt: skip
