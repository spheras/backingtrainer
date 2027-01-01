"""Blaydon Races: an excursion to the races in an omnibus with too many people in it. They leave singing; one wheel does not sound right from the beginning; it flies off halfway,
and half of them go on on foot. In the refrain nobody cares any more, and in the last one the whole road sings.

Who plays, and why. Upright piano: the music hall where the song was first sung. Bassoon: the wheel. Plucked strings: the trot. Clarinet: the one who tells jokes. Tuba,
trumpet and snare: the band of the racecourse, that is heard when one is getting near. Violins, violas and cellos: the whole road, at the end."""

from bt.band import legato

HALL = 1.5
LOUDNESS = -19.0
ROUND = (68, 4)
WHY = "It is a song of verses and a refrain, and there are races every year. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "C7": ("bb2", "g2", "[g3 c4 e4]"),
    "C/E": ("e3", "g2", "[g3 c4 e4]"),
    "C7/Bb": ("bb2", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[a3 c4 f4]"),
    "F/A": ("a2", "c3", "[a3 c4 f4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "G7": ("g2", "d3", "[f3 g3 b3]"),
    "G7/D": ("d3", "g2", "[f3 g3 b3]"),
    "G7/B": ("b2", "g2", "[f3 g3 d4]"),
    "G7/F": ("f2", "g2", "[f3 g3 b3]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "D7/F#": ("f#2", "a2", "[f#3 a3 c4]"),
    "A7/E": ("e3", "a2", "[g3 a3 c#4]"),
    "Dm": ("d3", "a2", "[f3 a3 d4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = [(x.split()[0], x.split()[-1]) for x in piece.chords.split("|")]

    def low(n):
        return {"d3": "d2", "e3": "e2"}.get(n, n)

    def feet(inst, a, b, level, dyn="p"):
        f = low if "basses" in inst or "tuba" in inst else str
        p(inst, f"{dyn} " + bars(f"{f(V[x][0])}:1. r:.5 {f(V[y][0] if x != y else V[x][1])}:1. r:.5" for x, y in song[a:b]), a, level=level)  # fmt: skip

    def up(inst, c):
        """A trumpet has nothing so low: it takes the two notes above"""
        x = V[c][2]
        return "[" + x[1:-1].split(" ", 1)[1] + "]" if "trumpet" in inst else x

    def trot(inst, a, b, level, dyn="p"):
        p(
            inst,
            f"{dyn} " + bars(f"r:1 {up(inst, x)}:.5. r:1 {up(inst, y)}:.5." for x, y in song[a:b]),
            a,
            level=level,
        )

    def ride(inst, a, b, level, dyn="p"):
        p(inst, f"{dyn} " + bars(f"r:.5 {V[x][2]}. {V[x][2]}. r {V[y][2]}. {V[y][2]}." for x, y in song[a:b]), a, level=level)  # fmt: skip

    # 0-3: everybody up
    p("piano_upright", "p c3:1. [g3 c4 e4]:.5. g2:1. [g3 c4 e4]:.5. | f2:1. [a3 c4 f4]:.5. c3:1. [a3 c4 f4]:.5. | c3:1. [g3 c4 e4]:.5. g2:1. [g3 c4 e4]:.5. | g2:1. [f3 g3 b3]:.5. [f3 g3 b3]:1. r:.5", 0, level=0.48)  # fmt: skip
    p(
        "bassoon",
        "r:3 | r:1.5 p f2:1. a2:.5. | c3:1. g2:.5. c3:1. r:.5 | g2:1. d3:.5. g2:1. r:.5",
        0,
        level=0.34,
    )

    # 4-19: the omnibus leaves
    feet("piano_upright", 4, 20, 0.46)
    trot("piano_upright", 4, 20, 0.36)
    feet("bassoon", 12, 20, 0.34)
    trot("violas_pizz", 12, 20, 0.36)
    feet("basses_pizz", 12, 20, 0.42)

    # 20-35: the refrain
    feet("piano_upright", 20, 36, 0.46)
    ride("piano_upright", 20, 36, 0.32)
    feet("basses_pizz", 20, 36, 0.44)
    p("violins", legato("pp < e4:1.5 f4 | g4 > a4:1.1 r:.4 | pp < a4:1.5 g4 | p g4 > e4:1.1 r:.4 | pp < a4:1.5 b4 | c5 > g4:1.1 r:.4 | pp < a4:1.5 f#4 | p g4 > f4:1.1 r:.4 | pp < e4:1.5 f4 | g4 > a4:1.1 r:.4 | pp < a4:1.5 g4 | p g4 > e4:1.1 r:.4 | pp < a4:1.5 b4 | c5 > a4:1.1 r:.4 | p < a4:1.5 > g4 | e4:2.5 r:.5"), 20)  # fmt: skip
    p("violas", legato("pp < c4:1.5 b3 | c4 > c4:1.1 r:.4 | pp < c4:1.5 b3 | p c4 > c4:1.1 r:.4 | pp < c4:1.5 d4 | e4 > c4:1.1 r:.4 | pp < c4:1.5 c4 | p b3 > b3:1.1 r:.4 | pp < c4:1.5 c4 | c4 > c4:1.1 r:.4 | pp < c4:1.5 b3 | p c4 > c4:1.1 r:.4 | pp < c4:1.5 d4 | e4 > c#4:1.1 r:.4 | p < d4:1.5 > b3 | c4:2.5 r:.5"), 20)  # fmt: skip
    p("cellos", legato("pp < g3:1.5 g3 | e3 > f3:1.1 r:.4 | pp < f#3:1.5 d3 | p e3 > g3:1.1 r:.4 | pp < f3:1.5 g3 | g3 > g3:1.1 r:.4 | pp < f3:1.5 d3 | p d3 > d3:1.1 r:.4 | pp < g3:1.5 f3 | e3 > f3:1.1 r:.4 | pp < f#3:1.5 d3 | p e3 > g3:1.1 r:.4 | pp < f3:1.5 g3 | g3 > g3:1.1 r:.4 | p < f3:1.5 > d3 | c3:2.5 r:.5"), 20)  # fmt: skip
    s.beat("tambourine", "x.ox.o", 20, 15, level=0.16)

    # 36-51: the wheel flies off
    feet("bassoon", 36, 52, 0.42)
    trot("violas_pizz", 36, 52, 0.38)
    feet("cellos_pizz", 36, 52, 0.42)
    p("clarinet", "r:3 | r:3 | r:3 | r:1.5 p (g4:.5 e4 c4.) | r:3 | r:3 | r:3 | p (d4:.5 g4 b4 > d5:1.) r:.5 | r:3 | r:3 | r:3 | r:1.5 p (g4:.5 e4 c4.)", 36, level=0.36)  # fmt: skip
    feet("tuba_short", 44, 52, 0.3)
    s.beat("snare_tap", "o.oo.o", 44, 7, level=0.16)

    # 52-67: the whole road sings
    feet("piano_upright", 52, 67, 0.48, "mp")
    ride("piano_upright", 52, 67, 0.34, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    feet("tuba_short", 52, 67, 0.34, "mp")
    trot("trumpet_short", 60, 67, 0.28)
    p("violins", legato("p < e4:1.5 f4 | g4 > a4:1.1 r:.4 | p < a4:1.5 g4 | mp g4 > e4:1.1 r:.4 | p < a4:1.5 b4 | c5 > g4:1.1 r:.4 | p < a4:1.5 f#4 | mp g4 > f4:1.1 r:.4 | p < g4:1.5 a4 | g4 > a4:1.1 r:.4 | p < a4:1.5 g4 | mp g4 > e4:1.1 r:.4 | p < a4:1.5 b4 | c5 > a4:1.1 r:.4 | mp < a4:1.5 > g4 | e4:2.5 r:.5"), 52)  # fmt: skip
    p("violas", legato("p < c4:1.5 b3 | c4 > c4:1.1 r:.4 | p < c4:1.5 b3 | mp c4 > c4:1.1 r:.4 | p < c4:1.5 d4 | e4 > c4:1.1 r:.4 | p < c4:1.5 c4 | mp b3 > b3:1.1 r:.4 | p < c4:1.5 c4 | c4 > c4:1.1 r:.4 | p < c4:1.5 b3 | mp c4 > c4:1.1 r:.4 | p < c4:1.5 d4 | e4 > c#4:1.1 r:.4 | mp < d4:1.5 > b3 | c4:2.5 r:.5"), 52)  # fmt: skip
    p("cellos", legato("p < g3:1.5 g3 | e3 > f3:1.1 r:.4 | p < f#3:1.5 d3 | mp e3 > g3:1.1 r:.4 | p < f3:1.5 g3 | g3 > g3:1.1 r:.4 | p < f3:1.5 d3 | mp d3 > d3:1.1 r:.4 | p < g3:1.5 f3 | e3 > f3:1.1 r:.4 | p < f#3:1.5 d3 | mp e3 > g3:1.1 r:.4 | p < f3:1.5 g3 | g3 > g3:1.1 r:.4 | mp < f3:1.5 > d3 | c3:2.5 r:.5"), 52)  # fmt: skip
    p("piano_upright", "mp [c3 g3 c4 e4]:2. r:1", 67, level=0.46)
    s.beat("snare_tap", "x.oo.o", 52, 15, level=0.18)
    s.beat("bass_drum", "x..x..", 52, 15, level=0.18)

    # 68-71: and the wheel, by itself, down the hill
    p("bassoon", "p f2:1. a2:.5. c3:1. a2:.5. | g2:1. c3:.5. e3:1. c3:.5. | > g2:1. a2:.5. b2:1. d3:.5. | c3:1. g2:.5. c3:1. r:.5", 68, level=0.42)  # fmt: skip
    p("piano_upright", "p r:1 [a3 c4 f4]:.5. r:1 [a3 c4 f4]:.5. | r:1 [g3 c4 e4]:.5. r:1 [g3 c4 e4]:.5. | > r:1 [f3 g3 b3]:.5. r:1 [f3 g3 b3]:.5. | mp [c3 g3 c4 e4]:1. r:2", 68, level=0.42)  # fmt: skip

    s.trim |= {"piano_upright": -5, "bassoon_short": -8, "clarinet": -4, "clarinet_short": -6, "violins": -2, "violas": 1, "cellos": 2, "tuba_short": -4, "trumpet_short": -5, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 0.88), (19, 0.85), (20, 0.68), (35, 0.66), (36, 1.35), (51, 1.3), (52, 0.58), (67, 0.56), (68, 0.95), (71, 0.95)])  # fmt: skip
