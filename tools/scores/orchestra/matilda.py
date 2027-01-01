"""Waltzing Matilda: a man alone by the water, with his bundle and a kettle that will not boil. A guitar and the night. In the refrain he sings to his bundle as if it
were somebody, and the strings believe him. At the end only the water is left, and a voice that still sings.

Who plays, and why. Guitar: whoever walks carries little. Two dry sticks, far apart: the fire under the kettle. Cellos: the man's voice, one octave lower. Piano: from
the first refrain, the ground to walk on. Clarinet: the bird that answers over the water. Violins, violas and horn: the refrain, that a whole country has sung since.
Double basses: the last one."""

from bt.band import legato

HALL = 1.9
LOUDNESS = -20.5
ROUND = (37, 4)
WHY = "It is a song with a refrain and four verses, and each of them goes on with the story. The two bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = [x.split() for x in piece.chords.split("|")]
    song = [[c for c in x for _ in range(4 // len(x))] for x in song]  # a chord for each beat

    def walk(inst, a, b, level, dyn="p", only=""):
        out = []
        for w in song[a:b]:
            n = V[w[0]][0], V[w[2]][1] if w[2] == w[0] else V[w[2]][0]
            n = [x.replace("d3", "d2") if "basses" in inst else x for x in n]
            if only:
                out.append(f"{n[0]}:1. r {n[1]}:1. r")
            else:
                out.append(f"{n[0]}:1 {V[w[1]][2]}:1 {n[1]}:1 {V[w[3]][2]}:1")
        p(inst, f"{dyn} " + bars(out), a, level=level)

    def verse(at, dyn, high=True):
        if high:
            p("violins", legato(f"ppp < d5:4 | {dyn} b4:2 c5 | > b4:4~ | b4:3.6 r:.4 | ppp < d5:4 | {dyn} b4:2 c5 | > b4:4 | f#4:2 g4:1.6 r:.4"), at)  # fmt: skip
        p("violas", legato(f"ppp < b3:2 a3 | {dyn} b3 c4 | > d4:4 | b3:3.6 r:.4 | ppp < b3:2 a3 | {dyn} b3 c4 | > d4:4 | c4:2 b3:1.6 r:.4"), at)  # fmt: skip

    def man(at, dyn):
        p("cellos", legato(f"ppp < g2:2 f#2 | {dyn} g2 c3 | > b2:4 | g2:3.6 r:.4 | ppp < g2:2 f#2 | {dyn} g2 c3 | > b2:4 | d3:2 g2:1.6 r:.4"), at)  # fmt: skip

    def refrain(at, dyn):
        p("violins", legato(f"pp < b4:4 | {dyn} c5:2 b4~ | b4:2 c5:1 b4~ | > b4:2 f#4:1.7 r:.3 | pp < g4:2 f#4 | {dyn} g4:4 | > b4:4 | f#4:2 g4:1.6 r:.4"), at)  # fmt: skip
        p("violas", legato(f"pp < d4:4 | {dyn} e4:2 d4~ | d4:2 e4:1 d4~ | > d4:2 c4:1.7 r:.3 | pp < b3:2 a3 | {dyn} b3 c4 | > d4:4 | c4:2 b3:1.6 r:.4"), at)  # fmt: skip
        p("cellos", legato(f"pp < g2:4 | {dyn} c3:2 b2 | g2:2 c3:1 b2 | > d3:3.7 r:.3 | pp < g2:2 f#2 | {dyn} g2 c3 | > b2:4 | d3:2 g2:1.6 r:.4"), at)  # fmt: skip

    # 0-3: the night
    p("guitar", "p g2:1 [g3 b3 d4] d3 [g3 b3 d4] | c3:1 [g3 c4 e4] g2 [g3 c4 e4] | g2:1 [g3 b3 d4] d3 [g3 b3 d4] | > d3:1 [f#3 a3 c4] a2 [f#3 a3 c4]", 0, level=0.5)  # fmt: skip
    p("clarinet", "r:4 | r:2 ppp < (g4:1 b4 | > d5:1.8) r:2.2", 0)

    # 4-11: a man, a guitar, a fire
    walk("guitar", 4, 12, 0.5)
    man(4, "pp")
    s.beat("claves", "...o | ....", 4, 8, level=0.2)
    p("clarinet", "r:2 ppp < (d5:1 > b4:.9) r:.1", 11)

    # 12-19: he sings to his bundle
    walk("guitar", 12, 20, 0.44)
    walk("piano", 12, 20, 0.42)
    walk("basses_pizz", 12, 20, 0.38, only="feet")
    refrain(12, "pp")

    # 20-27: and somebody comes up to the water
    walk("guitar", 20, 28, 0.44)
    walk("piano", 20, 28, 0.38)
    walk("basses_pizz", 20, 28, 0.4, only="feet")
    verse(20, "pp")
    man(20, "pp")
    p("clarinet", "r:2.5 ppp < (d5:.5 > b4:.9) r:.1", 23)
    s.beat("snare_tap", "o..o", 20, 8, level=0.14)

    # 28-36: a whole country
    walk("guitar", 28, 36, 0.44, "mp")
    walk("piano", 28, 36, 0.46, "mp")
    walk("basses_pizz", 28, 32, 0.44, "mp", only="feet")
    refrain(28, "p")
    p("horn", legato("pp < d4:4 | p g3:2~ g3 | d4:2 g3 | > a3:3.7 r:.3 | pp < d4:4~ | p d4:2 c4 | > b3:4 | a3:2 b3:1.6 r:.4"), 28)  # fmt: skip
    p("basses", legato("pp < g2:2 d2 | p g2:2 c3 | > g2:4 | d2:2 g2:1.6 r:.4"), 32)
    s.beat("snare_tap", "o.oo", 28, 8, level=0.16)
    s.beat("tambourine", "..o.", 28, 8, level=0.16)
    p("guitar", "p g2:1 [g3 b3 d4] d3 [g3 b3 d4]", 36, level=0.46)
    p("piano", "p g2:1 [g3 b3 d4] d3 [g3 b3 d4]", 36, level=0.38)

    # 37-38: the water
    p("guitar", "p > c3:1 [g3 c4 e4] d3 [f#3 a3 c4] | pp [g2 d3 g3 b3 d4]!:4", 37, level=0.46)
    p("cellos", "ppp < (e3:2 > d3:2 | g2:3.4) r:.6", 37)
    p("clarinet", "r:2 ppp < (d5:1 > c5 | b4:2.4) r:1.6", 37)
    s.beat("claves", "...o | ....", 37, 2, level=0.18)

    s.trim |= {"violins": -5, "violas": -3, "cellos": -2, "basses": -3, "clarinet": -6, "horn": -5, "basses_pizz": -4, "guitar": -8}  # fmt: skip
    s.dynamics([(0, 1), (11, 1), (12, 0.68), (19, 0.68), (20, 0.7), (27, 0.75), (28, 0.56), (35, 0.54), (36, 0.85), (38, 1)])  # fmt: skip
