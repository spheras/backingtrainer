"""Goiko mendian: up there on the mountain there is snow, and down here somebody is so happy that they go up to look for it. First with a stick and a drum; then the path goes
through the wood; and from the top one sees the other valley.

Who plays, and why. Frame drum: the drum that goes with the three-holed whistle in those valleys, played by one person with the other hand. Harp: the snow, from below. Plucked
strings: the path. Bassoon: the dog. Oboe and horns: shepherds who call to each other. Piano, violins, violas and cellos: the view from the top."""

from bt.band import legato

HALL = 1.8
LOUDNESS = -19.5
ROUND = (52, 4)
WHY = "It is a tune to dance, and there is always another mountain. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[a3 c4 f4]"),
    "G7": ("g2", "d3", "[f3 g3 b3]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}
VERSE = "C FC G7 C C FC G7 C C D7 GD7 G C FC G7 C".split()
TWO = {"FC": ("F", "C"), "GD7": ("G", "D7")}


def write(s, _):
    p = s.play
    bars = " | ".join

    def pair(c):
        return TWO.get(c, (c, c))

    def feet(inst, at, what, level, dyn="p"):
        d = {"d3": "d2"} if "basses" in inst else {}
        out = []
        for c in what:
            x, y = pair(c)
            n = V[x][0], V[y][0] if y != x else V[x][1]
            out.append(" ".join(f"{d.get(k, k)}:1. r:.5" for k in n))
        p(inst, f"{dyn} " + bars(out), at, level=level)

    def trot(inst, at, what, level, dyn="p", quick=False):
        one = "r:.5 {0}. {0}." if quick else "r:1 {0}:.5."
        p(
            inst,
            f"{dyn} " + bars(" ".join(one.format(V[k][2]) for k in pair(c)) for c in what),
            at,
            level=level,
        )

    def flow(inst, at, what, level, dyn="p"):
        out = []
        for c in what:
            x, y = pair(c)
            a, b, d = V[x][2][1:-1].split()
            e, f, g = V[y][2][1:-1].split()
            out.append(
                f"{V[x][0]}:.5 {a} {b} {d} {b} {a}" if x == y else f"{V[x][0]}:.5 {a} {b} {V[y][0]} {e} {f}"
            )
        p(inst, f"{dyn} " + bars(out), at, level=level)

    # 0-3: a stick and a drum
    s.beat("frame_drum", "x.xx.x", 0, 3, level=0.18)
    p(
        "harp",
        "p c4:.5 g4 c5 e5:1.5 | c4:.5 f4 a4 c5:1.5 | c4:.5 g4 c5 e5:1.5 | > [g2 d3 g3 b3 f4]!:1.5 r",
        0,
        level=0.46,
    )

    # 4-19: from below
    feet("harp", 4, VERSE, 0.42)
    trot("harp", 4, VERSE, 0.36)
    s.beat("frame_drum", "x.xx.x", 4, 15, level=0.16)
    feet("cellos_pizz", 12, VERSE[8:], 0.42)
    p("oboe", "r:3 | r:3 | r:1.5 p (d4:.5 f#4 > a4:.9) r:.6", 12, level=0.3)

    # 20-35: through the wood
    feet("cellos_pizz", 20, VERSE, 0.44)
    feet("basses_pizz", 20, VERSE, 0.38)
    trot("violas_pizz", 20, VERSE, 0.38, quick=True)
    p("bassoon", "r:3 | r:3 | r:3 | p c3:.5. g2. e3. c3:1. r:.5 | r:3 | r:3 | r:3 | p c3:.5. g2. e3. c3:1. r:.5", 20, level=0.34)  # fmt: skip
    p("horn", legato("ppp < g3:3 | a3 | pp b3:1.5 > c4 | b3:2.6 r:.4"), 28)
    s.beat("frame_drum", "x..x..", 20, 15, level=0.16)

    # 36-51: from the top
    flow("piano", 36, VERSE[:-1], 0.48, "mp")
    feet("basses_pizz", 36, VERSE[:-1], 0.44, "mp")
    trot("violas_pizz", 36, VERSE[:8], 0.34)
    p("violins", legato("p < e4:3 | f4:1.5 g4 | mp > f4:3 | e4:2.6 r:.4 | p < e4:3 | f4:1.5 g4 | mp > f4:3 | e4:2.6 r:.4 | p < g4:3 | f#4 | mp g4:1.5 f#4 | > d4:2.6 r:.4 | p < e4:3 | f4:1.5 g4 | mp > f4:3 | e4:2.6 r:.4"), 36)  # fmt: skip
    p("violas", legato("p < c4:3~ | c4 | mp > b3:3 | c4:2.6 r:.4 | p < e4:3 | d4 | mp b3:1.5 c4 | > b3:2.6 r:.4 | p < c4:3~ | c4 | mp > b3:3 | c4:2.6 r:.4"), 40)  # fmt: skip
    p("cellos", legato("p < g3:3 | a3:1.5 g3 | mp > g3:3 | g3:2.6 r:.4 | p < g3:3 | a3:1.5 g3 | mp > d3:3 | c3:2.6 r:.4 | p < c3:3 | d3 | mp g3:1.5 d3 | > g3:2.6 r:.4 | p < g3:3 | a3:1.5 g3 | mp > d3:3 | c3:2.6 r:.4"), 36)  # fmt: skip
    p(
        "horn",
        legato("pp < g3:3 | a3 | p b3:1.5 > c4 | b3:2.6 r:.4 | pp < c4:3~ | c4 | p > d4 | c4:2.6 r:.4"),
        44,
    )
    p("piano", "mp [c3 g3 c4 e4]!:2.5 r:.5", 51, level=0.46)
    s.beat("frame_drum", "x.xx.x", 36, 15, level=0.18)
    s.beat("tambourine", "..o..o", 44, 7, level=0.14)

    # 52-55: and the snow, near
    p(
        "harp",
        "p f2:.5 c3 f3 a3 c4 f4 | c3 g3 c4 e4 g4 c5 | > [g2 d3 f3 b3]!:3 | pp [c3 g3 c4 e4 g4]!:3",
        52,
        level=0.42,
    )
    p("horn", legato("ppp < c4:3~ | c4 | > b3 | c4:2.6 r:.4"), 52)
    p("cellos", legato("ppp < a3:3 | g3~ | > g3 | c3:2.6 r:.4"), 52)

    s.trim |= {"harp": -3, "oboe": -7, "bassoon_short": -7, "violins": -3, "violas": 0, "cellos": 2, "horn": -3, "cellos_pizz": -1, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 1), (19, 1), (20, 1.1), (35, 1.05), (36, 0.66), (51, 0.64), (52, 1), (55, 1)])
