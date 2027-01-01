"""The Leaving of Liverpool: a man on the deck of a ship that is still tied up. Nothing moves yet, and he sings as if he were not leaving. The ropes are let go in the
refrain, and then it is the quay that goes away. In the last refrain the city is already small, and everybody on board sings with him.

Who plays, and why. Guitar: what fits in a bunk. Strumstick: another one of the crew, who joins in. Cellos: who stays. Piano: the ship, when it begins to move. Frame drum: the
capstan. Violins and violas: the water between the ship and the quay, wider each time. Horn: the ship says goodbye. Plucked double basses: the steps on the boards."""

from bt.band import legato

HALL = 1.9
LOUDNESS = -20.5
ROUND = (68, 4)
WHY = "It is a song of verses and a refrain, and a long voyage. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 c4 d4]"),
    "D/F#": ("f#2", "a2", "[f#3 a3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "A": ("a2", "e3", "[e3 a3 c#4]"),
    "Bm": ("b2", "f#3", "[f#3 b3 d4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "E7": ("e3", "b2", "[g#3 b3 d4]"),
    "B7": ("b2", "f#3", "[f#3 a3 b3]"),
}
VERSE = "D D7 G DA D Bm Em A7 D D7 G DA DBm EmA D D".split()
REFRAIN = "A A7 G D/F# D B7 E7 A7 D D7 G DA DBm EmA D D".split()
TWO = {"DA": ("D", "A7"), "DBm": ("D", "Bm"), "EmA": ("Em", "A7")}
SONG = VERSE + REFRAIN + VERSE + REFRAIN


def write(s, _):
    p = s.play
    bars = " | ".join

    def pair(c):
        return TWO.get(c, (c, c))

    def strum(inst, a, b, level, dyn="p"):
        out = []
        for c in SONG[a - 4 : b - 4]:
            x, y = pair(c)
            low = V[y][0] if y != x else V[x][1]
            out.append(f"{V[x][0]}:.5 {V[x][2]}:.25 {V[x][2]}:.25 {low}:.5 {V[y][2]}:.5")
        p(inst, f"{dyn} " + bars(out), a, level=level)

    def feet(a, b, level, dyn="p"):
        deep = {"d3": "d2", "e3": "e2", "f#3": "f#2"}
        out = []
        for c in SONG[a - 4 : b - 4]:
            x, y = pair(c)
            n = V[x][0], V[y][0] if y != x else V[x][1]
            out.append(" ".join(f"{deep.get(k, k)}:.75. r:.25" for k in n))
        p("basses_pizz", f"{dyn} " + bars(out), a, level=level)

    def waves(a, b, level, dyn="p"):
        out = []
        for c in SONG[a - 4 : b - 4]:
            x, y = pair(c)
            u, v = (V[k][2][1:-1].split() for k in (x, y))
            out.append(
                f"{V[x][0]}:.5 {u[0]} {v[1]} {v[2]}" if x == y else f"{V[x][0]}:.5 {u[1]} {V[y][0]} {v[1]}"
            )
        p("piano", f"{dyn} " + bars(out), a, level=level)

    # 0-3: tied up
    p("guitar", "p d3:.5 a3 d4 f#4 | g2:.5 d3 g3 b3 | d3:.5 a3 d4 a3 | > [a2 e3 g3 c#4]!:2", 0, level=0.5)
    p("cellos", legato("r:2 | ppp < b2:2 | > a2~ | a2:1.6 r:.4"), 0)

    # 4-19: as if he were not leaving
    strum("guitar", 4, 20, 0.5)
    p("cellos", legato("ppp < d3:2 | c3 | b2 | > a2:1.6 r:.4 | ppp < d3:2 | f#3 | > e3~ | e3:1.6 r:.4 | ppp < f#3:2~ | f#3 | g3 | > f#3:1 e3:.6 r:.4"), 8)  # fmt: skip
    s.beat("frame_drum", "x...", 12, 7, level=0.16)

    # 20-35: the ropes are let go
    waves(20, 36, 0.46)
    strum("guitar", 20, 36, 0.4)
    feet(20, 36, 0.4)
    p("violas", legato("pp < c#4:2~ | c#4 | p d4 | > d4:1.6 r:.4 | pp < a3:2~ | a3 | p > b3 | a3:1.6 r:.4 | pp < a3:2 | c4 | p b3 | > a3:1.6 r:.4 | pp < d4:2 | p > b3:1 a3 | f#3:1.6 r:.4 | r:2"), 20)  # fmt: skip
    p("cellos", legato("pp < e3:2 | g3~ | p g3 | > f#3:1.6 r:.4 | pp < f#3:2~ | f#3 | p > e3~ | e3:1.6 r:.4 | pp < f#3:2~ | f#3 | p g3 | > f#3:1 e3:.6 r:.4 | pp < d3:1 b2 | p > e3:1 a2 | d3:1.6 r:.4 | r:2"), 20)  # fmt: skip
    p("horn", legato("ppp < d4:2~ | pp > d4:1.6 r:.4"), 34)
    s.beat("frame_drum", "x..x", 20, 15, level=0.18)

    # 36-51: the quay goes away
    strum("guitar", 36, 52, 0.44)
    p("strumstick", "p " + bars(f"r:.5 {V[pair(c)[0]][2]}:.25. r r:.5 {V[pair(c)[1]][2]}:.25. r" for c in SONG[32:48]), 36, level=0.34)  # fmt: skip
    feet(36, 52, 0.42)
    p("violins", legato("ppp < a4:2 | f#4 | pp g4 | > f#4:1.6 r:.4 | ppp < d4:2~ | d4 | > e4~ | e4:1.6 r:.4 | ppp < a4:2 | f#4 | pp g4 | > e4:1.6 r:.4 | ppp < d4:2 | > e4 | f#4:1.6 r:.4 | r:2"), 36)  # fmt: skip
    p("violas", legato("ppp < d4:2 | c4 | pp b3 | > a3:1.6 r:.4 | ppp < a3:2 | b3 | > g3 | a3:1.6 r:.4 | ppp < d4:2 | c4 | pp b3 | > a3:1.6 r:.4 | ppp < a3:2 | > b3 | a3:1.6 r:.4 | r:2"), 36)  # fmt: skip
    s.beat("frame_drum", "x..x x.x.", 36, 15, level=0.18)

    # 52-67: and the city is small
    waves(52, 68, 0.52, "mp")
    strum("guitar", 52, 68, 0.44, "mp")
    feet(52, 68, 0.46, "mp")
    p("strumstick", "p " + bars(f"r:.5 {V[pair(c)[0]][2]}:.25. r r:.5 {V[pair(c)[1]][2]}:.25. r" for c in SONG[48:63]), 52, level=0.32)  # fmt: skip
    p("violins", legato("p < c#5:2~ | c#5 | mp b4 | > a4:1.6 r:.4 | p < d5:2 | d#5 | mp > d5 | c#5:1.6 r:.4 | p < a4:2~ | a4 | mp g4 | > f#4:1.6 r:.4 | p < a4:2 | mp > g4 | f#4~ | f#4:1.6 r:.4"), 52)  # fmt: skip
    p("violas", legato("p < e4:2~ | e4 | mp d4 | > d4:1.6 r:.4 | p < a3:2~ | a3 | mp > b3 | e4:1.6 r:.4 | p < d4:2 | c4 | mp b3 | > a3:1.6 r:.4 | p < d4:2 | mp > e4 | d4~ | d4:1.6 r:.4"), 52)  # fmt: skip
    p("cellos", legato("p < a2:2 | e3 | mp g3 | > f#3:1.6 r:.4 | p < f#3:2~ | f#3 | mp > e3 | a3:1.6 r:.4 | p < f#3:2~ | f#3 | mp g3 | > f#3:1 e3:.6 r:.4 | p < d3:1 b2 | mp > e3:1 a2 | d3:2~ | d3:1.6 r:.4"), 52)  # fmt: skip
    p("horn", legato("pp < a3:2 | c#4 | p d4~ | > d4:1.6 r:.4 | pp < a3:2 | b3~ | p > b3 | a3:1.6 r:.4 | pp < d4:2~ | d4 | p d4 | > c#4:1.6 r:.4 | pp < a3:2 | p > b3:1 c#4 | d4:2~ | d4:1.6 r:.4"), 52)  # fmt: skip
    s.beat("frame_drum", "x..x x.x.", 52, 15, level=0.2)
    s.beat("tambourine", "..o.", 52, 15, level=0.16)

    # 68-71: only the sea
    p(
        "guitar",
        "p g2:.5 d3 g3 b3 | d3:.5 a3 d4 f#4 | > [a2 e3 g3 c#4]!:2 | pp [d3 a3 d4 f#4]!:2",
        68,
        level=0.46,
    )
    p("cellos", legato("ppp < b2:2 | a2~ | > a2 | d3:1.6 r:.4"), 68)
    p("horn", legato("r:2 | ppp < a3:2 | > c#4 | d4:1.6 r:.4"), 68)

    s.trim |= {"guitar": -11, "strumstick": -5, "violins": -2, "violas": 1, "cellos": 3, "horn": -3, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 0.85), (19, 0.85), (20, 0.7), (35, 0.7), (36, 0.72), (51, 0.7), (52, 0.5), (67, 0.48), (68, 0.95), (71, 0.95)])  # fmt: skip
