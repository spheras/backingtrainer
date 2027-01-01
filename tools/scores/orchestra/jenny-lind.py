"""Jenny Lind Polka: in 1847 everybody wanted something of the Swedish soprano: her gloves, her portrait, a polka. This one begins in a shop window, as a music box; then it comes out to
dance in a hall with mirrors; and since she was called a nightingale, a nightingale answers.

Who plays, and why. Vibraphone and harp: the music box. Plucked strings: the shop window. Piano: the dancing hall. Clarinet: the nightingale, when the tune leaves it a place.
Violins, violas and cellos: the skirts. Horns: the gentlemen. Triangle and snare: the polka, that is danced on the toes."""

from bt.band import legato

HALL = 1.6
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a polka, and the hall is paid for until midnight. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D/F#": ("f#2", "a2", "[f#3 a3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "A7/E": ("e3", "a2", "[g3 a3 c#4]"),
    "A7/C#": ("c#3", "a2", "[g3 a3 e4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "Bm": ("b2", "f#3", "[f#3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = []
    for x in piece.chords.split("|"):
        x = x.split()
        song.append([x[i * len(x) // 4] for i in range(4)])

    def low(n):
        return {"d3": "d2", "e3": "e2", "eb3": "eb2"}.get(n, n)

    def second(h):
        return V[h[2]][0] if h[2] != h[0] else V[h[2]][1]

    def feet(inst, a, b, level, dyn="p"):
        f = low if "basses" in inst else str
        p(
            inst,
            f"{dyn} " + bars(f"{f(V[h[0]][0])}:1. r {f(second(h))}:1. r" for h in song[a:b]),
            a,
            level=level,
        )

    def off(inst, a, b, level, dyn="p", quick=False):
        def c(k):
            x = V[k][2]
            return "[" + " ".join(x[1:-1].split()[1:]) + "]" if "violins" in inst else x

        beat = "r:.5 {0}:.5. r {1}." if quick else "r:1 {1}:.5. r"
        p(inst, f"{dyn} " + bars(beat.format(c(h[0]), c(h[1])) + " " + beat.format(c(h[2]), c(h[3])) for h in song[a:b]), a, level=level)  # fmt: skip

    # 0-3: the music box
    p("vibraphone", "p d5:.5 a4 f#4 a4 d5 a4 f#4 a4 | d5 b4 g4 b4 d5 b4 g4 b4 | d5 a4 f#4 a4 d5 a4 f#4 a4 | > [c#5 e5]:2 r", 0, level=0.36)  # fmt: skip
    p("harp", "p d3:1. r a3. r | g3. r d3. r | d3. r a3. r | > [a2 e3 g3 c#4]!:2 r", 0, level=0.42)

    # 4-19: the shop window
    feet("cellos_pizz", 4, 20, 0.42)
    off("violas_pizz", 4, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.38)
    off("harp", 12, 20, 0.36)
    s.beat("triangle", "..o...o.", 12, 7, level=0.12)

    # 20-35: the dancing hall
    feet("piano", 20, 36, 0.46)
    off("piano", 20, 36, 0.36)
    feet("basses_pizz", 20, 36, 0.42)
    p(
        "violins",
        legato("ppp < e4:4 | g4 | pp > f#4 | g4:3.6 r:.4 | ppp < e4:4 | g4 | pp > f#4 | d4:3.6 r:.4"),
        28,
    )
    p(
        "violas",
        legato("ppp < c4:4 | d4 | pp > c4 | b3:3.6 r:.4 | ppp < c4:4 | d4 | pp > c4 | b3:3.6 r:.4"),
        28,
    )
    p(
        "cellos",
        legato("ppp < g3:4~ | g3 | pp > a3 | g3:3.6 r:.4 | ppp < g3:4~ | g3 | pp > a3 | g3:3.6 r:.4"),
        28,
    )
    s.beat("triangle", "..o...o.", 20, 15, level=0.12)

    # 36-51: the nightingale
    feet("cellos_pizz", 36, 52, 0.42)
    off("violas_pizz", 36, 52, 0.38, "p", True)
    feet("basses_pizz", 36, 52, 0.38)
    p("vibraphone", "p " + bars("d5:.5. r r:1 r:2" if i % 2 == 0 else "r:2 a5:.5. r r:1" for i in range(7)) + " | r:4", 36, level=0.26)  # fmt: skip
    p("clarinet", "r:4 | r:1 p (d5:.25 e5 d5 c#5 > d5:.9) r:1.1 | r:4 | r:4 | r:4 | r:1 p (d5:.25 e5 d5 c#5 > d5:.9) r:1.1 | r:4 | r:4", 44, level=0.3)  # fmt: skip

    # 52-67: until midnight
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.48, "mp")
    off("violas_pizz", 52, 60, 0.32, "p", True)
    p("violins", legato("p < e4:4 | g4 | mp > e4 | d4:3.6 r:.4 | p < e4:4 | g4 | mp > f#4 | d4:3.6 r:.4 | p < c5:4 | b4 | mp > a4 | b4:3.6 r:.4 | p < c5:4 | b4 | mp > f#4 | g4:3 r:1"), 52)  # fmt: skip
    p("violas", legato("p < e4:4 | d4 | mp > e4:2 c4 | d4:3.6 r:.4 | p < e4:4 | d4 | mp > c4 | b3:3 r:1"), 60)
    p("cellos", legato("p < g3:4~ | g3 | mp > a3 | g3:3.6 r:.4 | p < g3:4~ | g3 | mp > a3 | g3:3.6 r:.4 | p < g3:4~ | g3 | mp > a3 | g3:3.6 r:.4 | p < g3:4~ | g3 | mp > d3 | g2:3 r:1"), 52)  # fmt: skip
    p("horn", legato("pp < c4:4 | b3 | p > c4 | b3:3.6 r:.4 | pp < c4:4 | b3 | p > a3 | b3:3 r:1"), 60)
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 67, level=0.46)
    s.beat("triangle", "..o...o.", 52, 15, level=0.14)
    s.beat("snare_tap", "x.ooo.o.", 52, 15, level=0.16)

    # 68-71: the lid is closed
    p("vibraphone", "p e5:.5 c5 g4 c5 e5 c5 g4 c5 | d5 b4 g4 b4 d5 b4 g4 b4 | > [c5 f#5]:2 r | pp [b4 g5]:2 r", 68, level=0.32)  # fmt: skip
    p("harp", "p c3:1. r g3. r | g2. r d3. r | > [d3 a3 c4]!:2 r | pp [g2 d3 g3]!:2 r", 68, level=0.4)

    s.trim |= {"vibraphone": -5, "harp": -4, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "cellos_pizz": -1, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.2), (19, 1.15), (20, 0.85), (35, 0.76), (36, 1.2), (51, 1.15), (52, 0.66), (67, 0.64), (68, 1.1), (71, 1.1)])  # fmt: skip
