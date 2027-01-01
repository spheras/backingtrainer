"""Turkey in the Straw: a turkey gets into the straw and nobody can get it out. The flute is the one that runs; the band only tries to close the doors, each time with more
people, and always arrives half a beat late.

Who plays, and why. Bassoon: the turkey, when it stops to think. Upright piano: the one of the silent films, where this tune chased half of Hollywood. Plucked strings: tiptoes.
Woodblock and hi-hat: legs. Violins, violas and cellos: the field, at sunset, when one sees it from far away. Trumpet, trombone and snare: the whole village runs behind."""

from bt.band import legato

HALL = 1.4
LOUDNESS = -18.5
ROUND = (69, 4)
WHY = "It is a tune to dance, and the turkey is still loose. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Bb": ("bb2", "f2", "[f3 bb3 d4]"),
    "Bb7": ("bb2", "f2", "[ab3 bb3 d4]"),
    "Eb": ("eb3", "bb2", "[g3 bb3 eb4]"),
    "F7": ("f2", "c3", "[a3 c4 eb4]"),
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "Cm": ("c3", "g2", "[g3 c4 eb4]"),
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

    # 0-3: somebody has left the door open
    p("bassoon", "p bb2:.5. r bb2. r d3. r f3. r | eb3. r bb2. r g2. r bb2. r | bb2. r d3. r f3. d3. bb2. r | mp f2. r a2. r c3. r r:1", 0, level=0.46)  # fmt: skip
    p("violas_pizz", "r:1 p [f3 bb3 d4]:.5. r r:1 [f3 bb3 d4]:.5. r | r:1 [g3 bb3 eb4]:.5. r r:1 [g3 bb3 eb4]:.5. r | r:1 [f3 bb3 d4]:.5. r r:1 [f3 bb3 d4]:.5. r | r:1 [a3 c4 eb4]:.5. r r:2", 0, level=0.4)  # fmt: skip

    # 4-19: on tiptoe
    feet("cellos_pizz", 4, 20, 0.44)
    off("violas_pizz", 4, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.4)
    p(
        "bassoon",
        "r:4 | r:2 p d3:.5. bb2. f3. r | r:4 | r:4 | r:4 | r:2 p d3:.5. bb2. f3. r | r:4 | r:4",
        12,
        level=0.36,
    )
    s.beat("claves", "....x...", 12, 8, level=0.14)

    # 20-35: the piano of the films
    feet("piano_upright", 20, 36, 0.46)
    off("piano_upright", 20, 36, 0.36)
    feet("basses_pizz", 20, 36, 0.44)
    off("violas_pizz", 28, 36, 0.34, "p", True)
    p("trumpet_muted", "p [d4 f4]:.5. r r:3 | r:4 | [eb4 g4]:.5. r r:3 | r:4 | [d4 f4]:.5. r r:3 | r:4 | r:4 | r:4", 28, level=0.32)  # fmt: skip
    s.beat("hihat", "..x...x.", 20, 15, level=0.18)

    # 36-51: the field, from far away
    wet = {"Bb": "bb2:.5 f3 bb3 d4", "Eb": "eb3:.5 g3 bb3 eb4", "F7": "f2:.5 c3 eb3 a3", "Gm": "g2:.5 d3 g3 bb3", "Cm": "c3:.5 g3 c4 eb4"}  # fmt: skip
    turn = {"Bb": "f4:.5 d4 bb3 f3", "Eb": "g4:.5 eb4 bb3 g3"}
    p("piano_upright", "p " + bars(f"{wet[h[0]]} {turn[h[2]] if h[0] == h[2] else wet[h[2]]}" for h in song[36:51]) + " | > f2:.5 c3 eb3 a3 bb2 f3 bb3 r", 36, level=0.44)  # fmt: skip
    p("violins", legato("ppp < f4:4 | bb4 | pp f4:2 d4 | > eb4:2 f4:1.6 r:.4 | ppp < f4:4 | bb4 | pp bb4:2 d4 | > f4:3.6 r:.4 | ppp < d4:4 | f4 | pp f4:2 bb4 | > g4:2 a4:1.6 r:.4 | ppp < d4:4 | f4 | pp bb4:2 g4 | > eb4:2 d4:1.6 r:.4"), 36)  # fmt: skip
    p("violas", legato("ppp < d4:4~ | d4 | pp d4:2 bb3 | > c4:3.6 r:.4 | ppp < d4:4~ | d4 | pp d4:2 bb3 | > c4:2 d4:1.6 r:.4 | ppp < bb3:4 | d4 | pp d4:4 | > eb4:2 c4:1.6 r:.4 | ppp < bb3:4 | d4 | pp d4:2 bb3 | > c4:2 bb3:1.6 r:.4"), 36)  # fmt: skip
    p("cellos", legato("ppp < bb3:4~ | bb3 | pp f3:2 g3 | > g3:2 f3:1.6 r:.4 | ppp < bb3:4~ | bb3 | pp f3:2 g3 | > a3:2 bb3:1.6 r:.4 | ppp < f3:4 | bb3 | pp bb3:2 g3 | > g3:2 f3:1.6 r:.4 | ppp < f3:4 | bb3 | pp f3:2 g3 | > a3:2 bb2:1.6 r:.4"), 36)  # fmt: skip

    # 52-68: the whole village runs behind
    feet("piano_upright", 52, 67, 0.48, "mp")
    off("piano_upright", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.48, "mp")
    off("violas_pizz", 52, 67, 0.34, "p", True)
    p("violins", legato("p < bb4:4 | ab4 | mp bb4 | > bb4:2 a4:1.6 r:.4 | p < bb4:4 | bb4:2 a4:1.6 r:.4 | mp bb4:2 > d4 | eb4 d4:1.6 r:.4 | p < bb4:4 | ab4 | mp bb4 | > bb4:2 a4:1.6 r:.4 | p < d5:4 | bb4:2 a4:1.6 r:.4 | mp bb4:2 > d4 | eb4 d4~ | d4:3.5 r:.5"), 52)  # fmt: skip
    p(
        "violas_tremolo",
        "p < [f3 d4]:4 | [f3 d4] | mp [g3 eb4]:4 | > [g3 eb4]:2 [f3 c4]:1.6 r:.4",
        60,
        level=0.3,
    )
    p("cellos", legato("p < bb2:4 | d3 | mp eb3 | > g3:2 f3:1.6 r:.4 | p < d3:4 | f3:3.6 r:.4 | mp f3:2 > g3 | a3 bb3:1.6 r:.4 | p < bb2:4 | d3 | mp eb3 | > g3:2 f3:1.6 r:.4 | p < d3:4 | f3:3.6 r:.4 | mp f3:2 > g3 | a3 bb2~ | bb2:3.5 r:.5"), 52)  # fmt: skip
    p("trombone", "p " + bars(f"{V[h[0]][1]}:.5. r r:3" for h in song[52:67]), 52, level=0.32)
    p("trumpet_muted", "p [d4 f4]:.5. r r:3 | r:4 | [eb4 g4]:.5. r r:3 | r:4 | [d4 f4]:.5. r r:3 | r:4 | r:4 | r:4", 60, level=0.34)  # fmt: skip
    p(
        "piano_upright",
        "mp f2:1. [a3 c4 eb4]. [bb2 f3 bb3 d4]:2~ | > [bb2 f3 bb3 d4]:3.5 r:.5",
        67,
        level=0.46,
    )
    s.beat("hihat", "x.xxx.xx", 52, 15, level=0.18)
    s.beat("snare_tap", "..o...o.", 52, 15, level=0.18)

    # 69-72: it is asleep in the straw, where it always was
    p("bassoon", "p eb3:.5. r bb2. r g2. r bb2. r | bb2. r d3. r f3. r d3. r | > f2. r a2. r c3. r a2. r | mp bb2:1. r bb2. r", 69, level=0.42)  # fmt: skip
    p("violas_pizz", "p r:1 [g3 bb3 eb4]:.5. r r:1 [g3 bb3 eb4]:.5. r | r:1 [f3 bb3 d4]:.5. r r:1 [f3 bb3 d4]:.5. r | r:1 [a3 c4 eb4]:.5. r r:1 [a3 c4 eb4]:.5. r | mp [f3 bb3 d4]:1. r [f3 bb3 d4]. r", 69, level=0.38)  # fmt: skip

    s.trim |= {"piano_upright": -5, "bassoon_short": -7, "violins": -3, "violas_tremolo": -3, "cellos": 2, "cellos_pizz": -2, "trumpet_muted": -6, "trombone_short": -4, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.25), (19, 1.2), (20, 0.78), (35, 0.74), (36, 0.72), (51, 0.68), (52, 0.54), (68, 0.54), (69, 1), (72, 1)])  # fmt: skip
