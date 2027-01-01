"""La Carmagnole: a square in Paris, in 1792, and a ring of people who have stopped being afraid. They sing it dancing, and that is what makes it terrible: first a drum and a few
voices; then the ring closes; and at the end nobody can leave it.

Who plays, and why. Frame drum: the feet on the stones. Plucked strings: wooden shoes. Bassoon and oboe: the instruments of the street bands of that time. Snare: the National
Guard. Violins, violas and cellos: the ring, that turns. Horns, trumpet and bass drum: the cannon that the refrain speaks of. Timpani: when it is no longer a game."""

from bt.band import legato

HALL = 1.7
LOUDNESS = -18.5
ROUND = (70, 4)
WHY = "It is a dance in a ring, with more verses than one can count. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = [(x.split()[0], x.split()[-1]) for x in piece.chords.split("|")]

    def low(n):
        return {"d3": "d2", "e3": "e2"}.get(n, n)

    def feet(inst, a, b, level, dyn="p"):
        f = low if "basses" in inst else str
        p(inst, f"{dyn} " + bars(f"{f(V[x][0])}:1. r:.5 {f(V[y][0] if x != y else V[x][1])}:1. r:.5" for x, y in song[a:b]), a, level=level)  # fmt: skip

    def trot(inst, a, b, level, dyn="p"):
        p(
            inst,
            f"{dyn} " + bars(f"r:1 {V[x][2]}:.5. r:1 {V[y][2]}:.5." for x, y in song[a:b]),
            a,
            level=level,
        )

    def ring(inst, a, b, level, dyn="p"):
        out = []
        for h in song[a:b]:
            out.append(" ".join("{0}:.5 {2} {1}".format(*V[k][2][1:-1].split()) for k in h))
        p(inst, f"{dyn} " + bars(out), a, level=level)

    def round_(inst, a, lines, dyn):
        """The held notes of a verse: 22 bars, in five sentences"""
        p(inst, legato(lines.format(*dyn)), a)

    # 0-3: a drum
    s.beat("frame_drum", "x.xx..", 0, 3, level=0.2)
    p("bassoon", "r:3 | r:3 | p g2:1. g2:.5. d3:1. d3:.5. | d3:1. c3:.5. a2:1. r:.5", 0, level=0.44)

    # 4-25: a few voices
    feet("bassoon", 4, 26, 0.4)
    trot("violas_pizz", 4, 26, 0.38)
    feet("basses_pizz", 13, 26, 0.38)
    s.beat("frame_drum", "x.xx..", 4, 21, level=0.16)
    p(
        "oboe",
        "p < (a4:1. f#4:.5. a4:1.) r:.5 | r:3 | r:3 | r:3 | p < (a4:1. f#4:.5. a4:1.) r:.5",
        18,
        level=0.3,
    )

    # 26-47: the ring closes
    hold = (
        "{0} < d4:3 | e4:1.5 d4 | {1} d4 d4 | > d4 c4:1.1 r:.4 | {0} < d4:3~ | d4 | e4:1.5 d4 | {1} d4 d4 | > d4 c4:1.1 r:.4 | d4:2.6 r:.4 | "
        "{0} < g4:3 | {1} > f#4:2.6 r:.4 | {0} < g4:3 | {1} > f#4:2.6 r:.4 | {0} < f#4:3 | g4:1.5 a4 | {1} b4 > g4 | f#4:2.6 r:.4 | {0} < f#4:3 | g4:1.5 a4 | {1} b4 > c5 | b4:2.5 r:.5"
    )
    mid = (
        "{0} < b3:3 | c4:1.5 b3 | {1} a3 b3 | > b3 a3:1.1 r:.4 | {0} < b3:3~ | b3 | c4:1.5 b3 | {1} a3 b3 | > b3 a3:1.1 r:.4 | b3:2.6 r:.4 | "
        "{0} < d4:3 | {1} > d4:2.6 r:.4 | {0} < d4:3 | {1} > c4:2.6 r:.4 | {0} < c4:3 | d4:1.5 c4 | {1} d4 > b3 | a3:2.6 r:.4 | {0} < c4:3 | d4:1.5 c4 | {1} d4 > a3 | g3:2.5 r:.5"
    )
    deep = (
        "{0} < g3:3 | g3 | {1} f#3:1.5 g3 | > g3 f#3:1.1 r:.4 | {0} < g3:3~ | g3 | g3 | {1} f#3:1.5 g3 | > g3 f#3:1.1 r:.4 | g3:2.6 r:.4 | "
        "{0} < b2:3 | {1} > d3:2.6 r:.4 | {0} < b2:3 | {1} > d3:2.6 r:.4 | {0} < d3:3 | g3:1.5 f#3 | {1} g3 > e3 | d3:2.6 r:.4 | {0} < d3:3 | g3:1.5 f#3 | {1} g3 > d3 | g2:2.5 r:.5"
    )
    feet("cellos_pizz", 26, 48, 0.42)
    feet("basses_pizz", 26, 48, 0.42)
    ring("harpsichord", 26, 48, 0.34)
    mended = (hold.replace("d4 d4 |", "d4:3 |").replace("| > d4 c4", "| > d4:1.5 c4"), mid.replace("| {1} d4 > b3", "| {1} d4:1.5 > b3"))  # fmt: skip
    round_("violins", 26, mended[0], ("ppp", "pp"))
    round_("violas", 26, mended[1], ("ppp", "pp"))
    s.beat("snare_tap", "o.oo.o", 26, 21, level=0.16)
    s.beat("frame_drum", "x..x..", 26, 21, level=0.18)

    # 48-69: nobody can leave it
    feet("basses_short", 48, 69, 0.4, "mp")
    feet("bassoon", 48, 69, 0.36, "mp")
    trot("violas_short", 48, 69, 0.34, "mp")
    round_("violins", 48, mended[0], ("p", "mp"))
    round_("cellos", 48, deep, ("p", "mp"))
    round_("horn", 48, mended[1], ("pp", "p"))
    p("trumpet", "r:1.5 p d4:.5. d4. d4. | r:3 | r:1.5 d4:.5. d4. d4. | r:3", 58, level=0.3)
    p("timpani", "mp g2:.5. r g2. d3. r:1 | p d3:.5. r d3. d3. r:1 | mp g2:.5. r g2. d3. r:1 | p d3:.5. r d3. d3. r:1", 58, level=0.34)  # fmt: skip
    p("timpani", "mp d3:.5. r d3. g2:1. r:.5 | g2:1. r:2", 68, level=0.34)
    s.beat("snare_tap", "x.oo.o", 48, 21, level=0.2)
    s.beat("bass_drum", "x..x..", 48, 21, level=0.18)

    # 70-73: the square is empty
    s.beat("frame_drum", "x.xx..", 70, 3, level=0.18)
    p("bassoon", "p g2:1. g2:.5. d3:1. d3:.5. | c3:1. c3:.5. g2:1. g2:.5. | > d3:1. c3:.5. a2:1. a2:.5. | pp g2:1. r:2", 70, level=0.4)  # fmt: skip
    p("cellos_pizz", "p g2:1. r:.5 d3:1. r:.5 | c3:1. r:.5 g2:1. r:.5 | > d3:1. r:.5 a2:1. r:.5 | pp g2:1. r:2", 70, level=0.4)  # fmt: skip

    s.trim |= {"harpsichord": -9, "bassoon_short": -9, "oboe": -5, "oboe_short": -7, "violins": -4, "violas": 0, "cellos": 1, "violas_short": -2, "basses_short": -2, "horn": -3, "trumpet_short": -6, "timpani": -4, "basses_pizz": -4, "cellos_pizz": -2}  # fmt: skip
    s.dynamics(
        [(0, 1), (4, 0.95), (25, 0.9), (26, 0.85), (47, 0.82), (48, 0.78), (69, 0.76), (70, 1), (73, 1)]
    )
