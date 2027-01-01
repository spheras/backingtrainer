"""Scotland the Brave: a band of pipes comes along a glen. First one hears only the drones, a long way off, and does not know where they come from; then the drums; then they go past,
and the ground shakes; and the last time everybody is walking behind.

Who plays, and why. Cellos and bassoon with two open notes: the drones, that do not stop from the first bar to the last. Snare: the drums of the band, with their little
flourishes. Bass drum: the biggest of them. Violas and violins: the kilts, the wind, the hill. Horns and trombones: the glen that gives it back. Piano: the village. Timpani: when
they go past."""

from bt.band import legato

HALL = 1.8
LOUDNESS = -18.5
ROUND = (68, 4)
WHY = "It is a march, and a march goes on until one gets there. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "F/A": ("a2", "c3", "[f3 a3 c4]"),
    "Bb": ("bb2", "f2", "[f3 bb3 d4]"),
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "C7": ("c3", "g2", "[e3 bb3 c4]"),
    "Dm": ("d3", "a2", "[f3 a3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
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

    # 0-3: one does not know where it comes from
    p("bassoon", "pp < ([f2 c3]:4~ | [f2 c3]~ | [f2 c3]~ | > [f2 c3]:3.5) r:.5", 0, level=0.4)
    p("cellos", legato("ppp < [f2 c3]:4~ | pp [f2 c3]~ | [f2 c3]~ | > [f2 c3]:3.6 r:.4"), 0)
    s.beat("snare_tap", "o..oo.o.", 1, 2, level=0.16)

    # 4-19: the drums
    feet("cellos_pizz", 4, 20, 0.42)
    feet("basses_pizz", 4, 20, 0.4)
    off("violas_pizz", 12, 20, 0.38)
    p("horn", legato("ppp < f3:2 bb3 | pp c4:4 | c4:2 d4 | > c4:3.6 r:.4 | ppp < bb3:4 | pp c4 | > d4:2 c4 | c4:3.6 r:.4"), 12)  # fmt: skip
    s.beat("snare_tap", "x..oo.o.", 4, 15, level=0.18)

    # 20-27: the hill
    feet("piano", 20, 28, 0.46)
    off("piano", 20, 28, 0.38)
    feet("basses_pizz", 20, 28, 0.44)
    p(
        "violins",
        legato("ppp < e4:4 | g4 | pp a4~ | > a4:3.6 r:.4 | ppp < a4:4 | g4 | pp > f4 | e4:3.6 r:.4"),
        20,
    )
    p("violas", legato("ppp < c4:4~ | c4~ | pp c4~ | > c4:3.6 r:.4 | ppp < d4:4 | c#4 | pp > d4 | bb3:3.6 r:.4"), 20)  # fmt: skip
    p(
        "cellos",
        legato("ppp < g3:4 | e3 | pp f3~ | > f3:3.6 r:.4 | ppp < d3:4 | e3 | pp > d3 | c3:3.6 r:.4"),
        20,
    )
    s.beat("snare_tap", "x..oo.oo", 20, 7, level=0.18)

    # 28-43: they go past
    feet("piano", 28, 44, 0.46)
    off("piano", 28, 44, 0.36)
    feet("basses_pizz", 28, 44, 0.44)
    off("violas_pizz", 28, 36, 0.34, "p", True)
    p("trombone", legato("pp < a3:2 bb3 | c4:4 | p c4:2 bb3 | > a3:3.6 r:.4 | pp < bb3:4 | a3 | p > bb3~ | bb3:3.6 r:.4"), 36, level=0.28)  # fmt: skip
    s.beat("snare", "x..oo.oo", 28, 15, level=0.2)
    s.beat("bass_drum", "x...x...", 28, 15, level=0.16)

    # 44-67: everybody walks behind
    feet("piano", 44, 67, 0.48, "mp")
    off("piano", 44, 67, 0.38, "mp")
    feet("basses_pizz", 44, 67, 0.48, "mp")
    p("violins", legato("p < c4:2 d4 | f4:4 | mp a4:2 bb4 | > a4:3.6 r:.4 | p < f4:4~ | f4 | mp > d4:2 c4 | f4:3.6 r:.4 | p < e4:4 | g4 | mp a4~ | > a4:3.6 r:.4 | p < a4:4 | g4 | mp > f4 | e4:3.6 r:.4 | p < c4:2 d4 | f4:4 | mp a4:2 bb4 | > a4:3.6 r:.4 | p < f4:4~ | f4 | mp > d4:2 c4 | f4:3 r:1"), 44)  # fmt: skip
    p("violas", legato("p < a3:2 bb3 | c4:4~ | mp c4:2 d4 | > c4:3.6 r:.4 | p < d4:4 | c4 | mp > bb3:2 g3 | a3:3.6 r:.4 | p < c4:4~ | c4~ | mp c4~ | > c4:3.6 r:.4 | p < d4:4 | c#4 | mp > d4 | bb3:3.6 r:.4 | p < a3:2 bb3 | c4:4~ | mp c4:2 d4 | > c4:3.6 r:.4 | p < d4:4 | c4 | mp > bb3:2 g3 | a3:3 r:1"), 44)  # fmt: skip
    p("cellos", legato("p < f3:4~ | f3 | mp f3~ | > f3:3.6 r:.4 | p < bb3:4 | a3:2 f3 | mp > g3 c3 | f3:3.6 r:.4 | p < g3:4 | e3 | mp f3~ | > f3:3.6 r:.4 | p < d3:4 | e3 | mp > d3 | c3:3.6 r:.4 | p < f3:4~ | f3 | mp f3~ | > f3:3.6 r:.4 | p < bb3:4 | a3:2 f3 | mp > g3 c3 | f2:3 r:1"), 44)  # fmt: skip
    p(
        "horn",
        legato(
            "pp < a3:2 bb3 | a3:4 | p a3:2 bb3 | > a3:3.6 r:.4 | pp < bb3:4 | c4 | p > bb3:2 g3 | a3:3.6 r:.4"
        ),
        60,
    )
    p("timpani", "mp f2:1 r c3 r | r:4 | r:4 | r:4 | mp f2:1 r:3", 60, level=0.32)
    p("piano", "mp [f2 c3 f3 a3]!:3 r:1", 67, level=0.46)
    s.beat("snare", "x..oo.oo", 44, 23, level=0.2)
    s.beat("bass_drum", "x...x...", 44, 23, level=0.18)

    # 68-71: the other side of the hill
    p("bassoon", "p ([f2 c3]:4~ | [f2 c3]~ | > [f2 c3]~ | [f2 c3]:3.5) r:.5", 68, level=0.4)
    p("cellos", legato("pp [f2 c3]:4~ | [f2 c3]~ | > [f2 c3]~ | [f2 c3]:3.6 r:.4"), 68)
    s.beat("snare_tap", "x..oo.o.", 68, 3, level=0.16)

    s.trim |= {"bassoon": -4, "violins": -1, "violas": 1, "cellos": 2, "horn": -3, "trombone": -1, "timpani": -5, "cellos_pizz": -1, "basses_pizz": -4, "snare": 2}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.2), (19, 1.15), (20, 0.84), (27, 0.8), (28, 0.8), (43, 0.74), (44, 0.6), (67, 0.56), (68, 1.1), (71, 1.1)])  # fmt: skip
