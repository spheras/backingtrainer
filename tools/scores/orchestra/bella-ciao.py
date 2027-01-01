"""Bella ciao: one person leaves home before it is day, with a guitar. In the second verse somebody walks beside them, and claps where the song says ciao. In the third
one it is a whole road of people. Then the road bends, and only the guitar is heard, going away.

Who plays, and why. Guitar: it is how it has been sung round every fire. Piano and double basses: the steps, once there are more feet than two. Hands that clap: the
song asks for them. Cellos and bassoon: the voices of men that come in below. Violins and violas: the morning, in the last verse. Horn: a call far away, in the two
places where the tune waits. Snare drum, hardly touched: a road, and not a parade."""

from bt.band import legato

HALL = 1.8
LOUDNESS = -20.5
ROUND = (28, 4)
WHY = "It is sung verse after verse, and there are always more of them. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "Cm": ("c3", "g2", "[g3 c4 eb4]"),
    "D7": ("d3", "d3", "[f#3 a3 c4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = [x.strip() for x in piece.chords.split("|")]

    def strum(a, b, level, full=False, dyn="p"):
        beat = "{0}:1 {2}:.5 {2}. {1}:1 {2}:.5 {2}." if full else "{0}:1 {2}:1 {1}:1 {2}:1"
        p("guitar", f"{dyn} " + bars(beat.format(*V[c]) for c in song[a:b]), a, level=level)

    def feet(inst, a, b, level, dyn="p"):
        low = (lambda n: n.replace("d3", "d2")) if "basses" in inst else str
        p(
            inst,
            f"{dyn} " + bars(f"{low(V[c][0])}:1. r {low(V[c][1])}:1. r" for c in song[a:b]),
            a,
            level=level,
        )

    def chords(inst, a, b, level, dyn="p"):
        p(
            inst,
            f"{dyn} " + bars("r:1 {0}:.5. r r:1 {0}:.5. r".format(V[c][2]) for c in song[a:b]),
            a,
            level=level,
        )

    # 0-3: before it is day
    p("guitar", "p g2:1 [g3 bb3 d4] d3 [g3 bb3 d4] | c3:1 [g3 c4 eb4] g2 [g3 c4 eb4] | g2:1 [g3 bb3 d4] d3 [g3 bb3 d4] | > d3:1 [f#3 a3 c4] r:2", 0, level=0.52)  # fmt: skip

    # 4-11: one
    strum(4, 12, 0.52)
    p(
        "cellos",
        legato("ppp < g2:4~ | pp g2~ | > g2 | bb2:3.6 r:.4 | ppp < c3:4 | pp bb2 | > f#2 | g2:2 r:2"),
        4,
    )

    # 12-19: two
    strum(12, 20, 0.48)
    feet("piano", 12, 20, 0.46)
    chords("piano", 12, 20, 0.36)
    feet("basses_pizz", 12, 20, 0.4)
    s.beat("clap", ".xx. | .xx.", 12, 2, level=0.16)
    p("bassoon", legato("pp < d3:4~ | > d3 | < g3:2 f3 | > g3:2 d3:1.6 r:.4 | pp < eb3:4 | > d3 | c3:2 d3 | > g2:2 r:2"), 12)  # fmt: skip
    p(
        "cellos",
        legato("ppp < bb2:4~ | pp bb2~ | > bb2~ | bb2:3.6 r:.4 | ppp < c3:4 | pp bb2 | > f#2 | g2:2 r:2"),
        12,
    )
    s.beat("snare_tap", "o..o o.o.", 18, 2, level=0.14)

    # 20-27: the whole road
    strum(20, 28, 0.5, True, "mp")
    feet("piano", 20, 28, 0.5, "mp")
    chords("piano", 20, 28, 0.4, "mp")
    feet("basses_pizz", 20, 28, 0.46, "mp")
    feet("cellos_pizz", 20, 28, 0.42, "mp")
    s.beat("clap", ".xx. | .xx.", 20, 2, level=0.18)
    p("horn", "r:1 pp < (g3:.5 bb3 d4:1.6) r:.4 | r:1 p < (g3:.5 bb3 > d4:1.6) r:.4", 20)
    p(
        "violins",
        legato("ppp < d5:4~ | p d5~ | > d5 | bb4:3.6 r:.4 | pp < g4:4 | p bb4 | > f#4 | g4:3.6 r:.4"),
        20,
    )
    p(
        "violas",
        legato("ppp < bb3:4~ | p bb3~ | > bb3 | d4:3.6 r:.4 | pp < c4:4 | p d4 | > c4 | bb3:3.6 r:.4"),
        20,
    )
    p(
        "cellos",
        legato("ppp < g3:4~ | p g3~ | > g3~ | g3:3.6 r:.4 | pp < eb3:4 | p d3~ | > d3 | g2:3.6 r:.4"),
        20,
    )
    p(
        "bassoon",
        legato("pp < g2:4~ | p g2 | > bb2 | g2:3.6 r:.4 | pp < c3:4 | p g2 | > d3 | g2:3.6 r:.4"),
        20,
    )
    s.beat("snare_tap", "o.oo", 20, 7, level=0.15)
    s.beat("bass_drum", "x.x.", 20, 7, level=0.15)

    # 28-31: the road bends
    p("guitar", "p g2:1 [g3 bb3 d4] d3 [g3 bb3 d4] | > g2:1 [g3 bb3 d4] d3 [g3 bb3 d4] | pp c3:1 [g3 c4 eb4] d3 [f#3 a3 c4] | [g2 d3 g3 bb3 d4]!:4", 28, level=0.5)  # fmt: skip
    p("clarinet", "r:2.5 p < (d4:.5 g4 a4 | bb4 > g4:2) r:1.5", 28)
    p("cellos", "r:4 | r:2.5 pp < (d3:.5 g3 a3 | bb3:.5 > g3:1.5 f#3:2 | g3:3) r:1", 28)

    s.trim |= {"violins": -5, "violas": -2, "cellos": -2, "bassoon": -4, "clarinet": -5, "horn": -4, "basses_pizz": -4, "guitar": -8}  # fmt: skip
    s.dynamics(
        [
            (0, 1),
            (11, 1),
            (12, 0.9),
            (15, 0.9),
            (16, 0.8),
            (19, 0.8),
            (20, 0.6),
            (27, 0.52),
            (28, 0.95),
            (31, 0.95),
        ]
    )
