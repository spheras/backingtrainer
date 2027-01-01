"""Muss i denn: I have to leave the little town, and you, my darling, stay here. He says it with a light step, so that nobody cries; she walks beside him as far as the last house;
and from there on one only hears him, smaller each time.

Who plays, and why. Guitar: what he carries on his back. Glass bells and plucked strings: the music box that he leaves her. Clarinet: she, who answers when he stops. Piano: the road.
Violins, violas and cellos: what neither of them says. Horn: the post coach. Double basses, plucked: his boots."""

from bt.band import legato
from bt.patterns import patterns

HALL = 1.7
LOUDNESS = -20.5
ROUND = (42, 4)
WHY = "It is a song of somebody who promises to come back. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "Bb": ("bb2", "f2", "[f3 bb3 d4]"),
    "C7": ("c3", "g2", "[e3 bb3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    def second(h):
        return V[h[2]][0] if h[2] != h[0] else V[h[2]][1]

    # 0-3: the knapsack
    p("guitar", "p f2:1 [f3 a3 c4]:.5. r c3:1 [f3 a3 c4]:.5. r | bb2:1 [f3 bb3 d4]:.5. r f2:1 [f3 bb3 d4]:.5. r | f2:1 [f3 a3 c4]:.5. r c3:1 [f3 a3 c4]:.5. r | > c3:1 [e3 bb3 c4]:.5. r [c3 g3 bb3 e4]!:1. r", 0, level=0.48)  # fmt: skip

    # 4-13: with a light step
    feet("guitar", 4, 14, 0.46)
    off("guitar", 4, 14, 0.36)
    feet("basses_pizz", 9, 14, 0.4)
    p("glockenspiel", "r:2 p c6:.5 a5 f5 r", 8, level=0.18)
    p("cellos", legato("ppp < f3:2 d3 | pp f3:4 | > f3:4 | e3:3.6 r:.4 | f3:3.6 r:.4"), 9)

    # 14-22: she answers
    feet("piano", 14, 23, 0.46)
    off("piano", 14, 23, 0.36)
    feet("basses_pizz", 14, 23, 0.42)
    p("clarinet", "r:4 | r:4 | r:4 | p (e4:1 g4 > bb4:1.5) r:.5 | r:4 | r:2 p (f4:.5 a4 > c5:.8) r:.2 | r:4 | r:4 | r:2 p (c5:.5 a4 > f4:.8) r:.2", 14, level=0.34)  # fmt: skip
    p("violas", legato("ppp < bb3:4 | c4 | pp bb3 | > bb3:3.6 r:.4 | ppp < a3:4~ | a3 | pp c4 | > bb3 | a3:3.6 r:.4"), 14)  # fmt: skip
    p("cellos", legato("ppp < e3:4 | f3 | pp d3 | > e3:3.6 r:.4 | ppp < f3:4~ | f3~ | pp f3 | > g3 | f3:3.6 r:.4"), 14)  # fmt: skip

    # 23-31: the music box
    feet("cellos_pizz", 23, 32, 0.42)
    off("violas_pizz", 23, 32, 0.38)
    feet("basses_pizz", 23, 32, 0.38)
    p("vibraphone", "p " + bars({"F": "f4:.5 a4 c5 a4 f4 a4 c5 a4", "FBb": "f4:.5 a4 c5 a4 f4 bb4 d5 bb4", "C7": "e4:.5 g4 bb4 g4 e4 g4 bb4 g4"}[h[0] if h[0] == h[2] else h[0] + h[2]] for h in song[23:32]), 23, level=0.28)  # fmt: skip

    # 32-41: the last house
    feet("piano", 32, 41, 0.5, "mp")
    off("piano", 32, 41, 0.4, "mp")
    feet("basses_pizz", 32, 41, 0.46, "mp")
    p("violins", legato("pp < f4:4 | e4 | f4 | mp d4:2 bb4 | > bb4:3.6 r:.4 | p < a4:4 | mp f4~ | f4 | > e4 | f4:3.6 r:.4"), 32)  # fmt: skip
    p("violas", legato("pp < c4:4 | bb3 | c4 | mp bb3:2 f4 | > e4:3.6 r:.4 | p < c4:4 | mp a3~ | a3 | > bb3 | a3:3.6 r:.4"), 32)  # fmt: skip
    p(
        "cellos",
        legato("pp < a3:4 | g3 | f3 | mp d3 | > g3:3.6 r:.4 | p < f3:4~ | mp f3~ | f3 | > c3 | f2:3.6 r:.4"),
        32,
    )
    p("horn", legato("ppp < c4:4~ | c4 | pp a3 | p bb3 | > c4:3.6 r:.4 | pp < c4:4~ | p c4~ | c4 | > g3 | a3:3.6 r:.4"), 32)  # fmt: skip
    p("piano", "mp [f2 c3 f3 a3]:3.5 r:.5", 41, level=0.46)

    # 42-45: from there on
    p("guitar", "p bb2:1 [f3 bb3 d4]:.5. r f2:1 [f3 bb3 d4]:.5. r | f2:1 [f3 a3 c4]:.5. r c3:1 [f3 a3 c4]:.5. r | > c3:1 [e3 bb3 c4]:.5. r g2:1 [e3 bb3 c4]:.5. r | pp [f2 c3 f3 a3 c4]!:3.5 r:.5", 42, level=0.44)  # fmt: skip
    p("clarinet", "r:4 | r:2 p (c5:.5 a4 > f4:.8) r:.2 | r:4 | r:4", 42, level=0.3)
    p("glockenspiel", "r:2 p c6:.5 a5 f5 r", 45, level=0.16)

    s.trim |= {"guitar": -11, "clarinet": -5, "vibraphone": -5, "violins": -2, "violas": 0, "cellos": 2, "cellos_pizz": -1, "horn": -3, "basses_pizz": -4, "glockenspiel": -8}  # fmt: skip
    s.dynamics([(0, 1), (4, 1), (13, 1), (14, 0.78), (22, 0.76), (23, 1.1), (31, 1.1), (32, 0.64), (41, 0.62), (42, 1), (45, 1)])  # fmt: skip
