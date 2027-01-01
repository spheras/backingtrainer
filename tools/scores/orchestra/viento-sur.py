"""Blow the Wind Southerly: a girl on a cliff asks the wind for a sail. The first verse has almost nothing under it, a low note and the air, since it is a song that is
best known sung by one voice alone. The wind turns when the tune goes up; the second time there is something white on the horizon, and the third one it is a ship.

Who plays, and why. Cellos with two long notes: the sea when it is flat. Harp: the water against the rock, from the moment when the wind moves. Violins and violas: the
wind itself, in very long notes. Clarinet: a sea bird, in the silences. Cymbal with soft sticks: one wave, before each turn. Horn: the ship, that answers from far away.
Piano and double basses: the harbour, when it comes in."""

from bt.band import legato

HALL = 2.4
LOUDNESS = -21.5
ROUND = (52, 4)
WHY = "It is a song with a refrain, and she asks again every day. The four bars after the last note are for the last time only."
CODA = "ours"

H = {
    "Bb": "bb2:.5 f3 bb3 d4 bb3 f3",
    "B/D": "d3:.5 f3 bb3 d4 bb3 f3",
    "Eb": "eb3:.5 g3 bb3 eb4 bb3 g3",
    "CmF": "c3:.5 g3 c4 eb4 f3 c4",
    "F": "f2:.5 c3 f3 a3 c4 a3",
    "F/A": "a2:.5 c3 f3 a3 c4 a3",
    "F7": "f2:.5 c3 eb3 a3 c4 a3",
    "Gm": "g2:.5 d3 g3 bb3 d4 bb3",
    "C7": "c3:.5 g3 bb3 e4 bb3 g3",
    "Cm": "c3:.5 g3 c4 eb4 c4 g3",
}
A = "Bb B/D Eb Bb Bb B/D CmF Bb".split()
B = "Bb F/A Gm F7 Bb F/A C7 F".split()
C = "Eb B/D F7 Bb Gm Cm F7 Bb".split()


def write(s, _):
    p = s.play
    bars = " | ".join

    def water(inst, at, what, level, dyn="p"):
        p(inst, f"{dyn} " + bars(H[x] for x in what), at, level=level)

    # 0-3: a flat sea
    p("cellos", "ppp < [bb2 f3]:3~ | pp [bb2 f3]:3~ | [bb2 f3]:3~ | > [bb2 f3]:2.6 r:.4", 0)
    p("harp", "r:3 | r:1 p f4:.5 bb4 d5:1 | r:3 | p [f2 c3 a3]!:3", 0, level=0.4)

    # 4-11: one voice alone
    p("cellos", legato("ppp < [bb2 f3]:3~ | [bb2 f3]:3 | pp [bb2 g3]:3 | > [bb2 f3]:2.6 r:.4 | ppp < [bb2 f3]:3~ | pp [bb2 f3]:3 | > [c3 eb3]:2 [f2 c3]:1 | [bb2 f3]:2.6 r:.4"), 4)  # fmt: skip
    p("harp", "r:3 | r | r | r:1 p d4:.5 f4 bb4:1 | r:3 | r | r | p bb2:.5 f3 bb3 d4 f4:1", 4, level=0.38)

    # 12-19: the air begins to move
    water("harp", 12, A, 0.46)
    p("violas", legato("ppp < d4:3~ | pp d4 | eb4 | > d4:2.6 r:.4 | ppp < f3:3~ | pp f3 | > g3:2 a3:1 | bb3:2.6 r:.4"), 12)  # fmt: skip
    p("clarinet", "r:3 | r | r | r:1 ppp < (f4:.5 bb4 > d5:.9) r:.1", 12)
    s.beat("cymbal_swell", "..x", 19, 1, level=0.3)

    # 20-27: the wind turns
    water("harp", 20, B, 0.46)
    p("violins", legato("ppp < f4:3~ | f4 | pp d4 | > eb4:2.6 r:.4 | ppp < f4:3~ | pp f4 | < g4 | p > a4:2.6 r:.4"), 20)  # fmt: skip
    p("violas", legato("ppp < bb3:3 | c4 | pp bb3 | > a3:2.6 r:.4 | ppp < bb3:3 | pp c4~ | < c4 | p > c4:2.6 r:.4"), 20)  # fmt: skip
    p("cellos", legato("ppp < d3:3 | c3 | pp g2 | > f2:2.6 r:.4 | ppp < bb2:3 | pp a2 | < c3 | p > f3:2.6 r:.4"), 20)  # fmt: skip

    # 28-35: nothing yet; only waves
    water("harp", 28, C, 0.44)
    p("violins", legato("pp < bb4:3~ | p bb4 | > a4 | f4:2.6 r:.4 | ppp < d4:3 | pp eb4~ | > eb4 | d4:2.6 r:.4"), 28)  # fmt: skip
    p(
        "violas",
        legato("pp < g3:3 | p f4 | > eb4 | d4:2.6 r:.4 | ppp < bb3:3 | pp c4~ | > c4 | bb3:2.6 r:.4"),
        28,
    )
    p(
        "cellos",
        legato("pp < eb3:3 | p d3 | > f2 | bb2:2.6 r:.4 | ppp < g2:3 | pp c3 | > f2 | bb2:2.6 r:.4"),
        28,
    )
    p("horn", legato("r:3 | ppp < f3:3 | pp > d4:2.6 r:.4"), 33)
    s.beat("cymbal_swell", "..x", 35, 1, level=0.3)

    # 36-43: a sail
    water("piano", 36, B, 0.48)
    p("harp", "p " + bars(["r:.5 bb3 d4 f4 d4 bb3", "r:.5 a3 c4 f4 c4 a3", "r:.5 bb3 d4 g4 d4 bb3", "r:.5 a3 c4 eb4 c4 a3", "r:.5 bb3 d4 f4 d4 bb3", "r:.5 a3 c4 f4 c4 a3", "r:.5 bb3 e4 g4 e4 bb3", "r:.5 a3 c4 f4 c4 a3"]), 36, level=0.32)  # fmt: skip
    p(
        "violins",
        legato("pp < bb4:3 | a4 | p g4 | > c5:2.6 r:.4 | pp < bb4:3 | c5 | p > bb4 | a4:2.6 r:.4"),
        36,
    )
    p("violas", legato("pp < d4:3 | f4 | p d4 | > eb4:2.6 r:.4 | pp < d4:3 | f4 | p > e4 | f4:2.6 r:.4"), 36)
    p("basses", legato("ppp < bb2:3 | a2 | pp g2 | > f2:2.6 r:.4 | ppp < bb2:3 | a2 | pp > c3 | f2:2.6 r:.4"), 36)  # fmt: skip
    p(
        "horn",
        legato("ppp < f3:3~ | f3 | pp g3 | > a3:2.6 r:.4 | ppp < f3:3~ | f3 | pp > g3 | f3:2.6 r:.4"),
        36,
    )

    # 44-51: the harbour
    water("piano", 44, C, 0.5, "mp")
    p("harp", "p " + bars(["r:.5 bb3 eb4 g4 eb4 bb3", "r:.5 bb3 d4 f4 d4 bb3", "r:.5 a3 c4 eb4 c4 a3", "r:.5 bb3 d4 f4 d4 bb3", "r:.5 bb3 d4 g4 d4 bb3", "r:.5 c4 eb4 g4 eb4 c4", "r:.5 a3 c4 eb4 c4 a3", "r:.5 bb3 d4 f4 d4 bb3"]), 44, level=0.32)  # fmt: skip
    p(
        "violins",
        legato("p < bb4:3~ | mp bb4 | > c5 | bb4:2.6 r:.4 | p < bb4:3 | mp c5~ | > c5 | bb4:2.6 r:.4"),
        44,
    )
    p(
        "violas",
        legato("p < g4:3 | mp f4 | > eb4 | f4:2.6 r:.4 | p < g4:3~ | mp g4 | > eb4 | d4:2.6 r:.4"),
        44,
    )
    p(
        "cellos",
        legato("p < eb3:3 | mp d3 | > a3 | bb3:2.6 r:.4 | p < d3:3 | mp eb3 | > f3~ | f3:2.6 r:.4"),
        44,
    )
    p(
        "basses",
        legato("pp < eb2:3 | p d2 | > f2 | bb2:2.6 r:.4 | pp < g2:3 | p c3 | > f2 | bb2:2.6 r:.4"),
        44,
    )
    p("horn", legato("pp < eb4:3 | p d4 | > c4 | d4:2.6 r:.4 | pp < d4:3 | p > eb4:2 c4:1~ | < c4:3 | pp > bb3:2.6 r:.4"), 44)  # fmt: skip
    s.beat("cymbal_swell", "..x", 43, 1, level=0.34)

    # 52-55: a flat sea, and somebody walks home
    p("harp", "p bb2:.5 f3 bb3 d4 f4 bb4 | > eb3:.5 bb3 eb4 g4:1.5 | p bb2:.5 f3 bb3 d4:1.5 | pp [bb2 f3 bb3 d4 f4]!:3", 52, level=0.42)  # fmt: skip
    p("cellos", legato("ppp < [bb2 f3]:3 | [bb2 g3]:3 | > [bb2 f3]:3~ | [bb2 f3]:2.6 r:.4"), 52)
    p("horn", legato("r:3 | r:2 ppp < f3:1 | > d4:3~ | d4:2.4 r:.6"), 52)

    s.trim |= {"harp": -2, "violins": -5, "violas": -3, "cellos": 0, "basses": -1, "horn": -2, "clarinet": -6}  # fmt: skip
    s.dynamics([(0, 1.1), (11, 1.1), (12, 0.95), (19, 0.95), (20, 0.85), (27, 0.82), (28, 0.8), (35, 0.85), (36, 0.68), (43, 0.64), (44, 0.46), (51, 0.46), (52, 1), (55, 1)])  # fmt: skip
