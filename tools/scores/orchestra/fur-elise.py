"""Für Elise, whole: a letter that somebody plays at home and does not dare to send. The piano keeps every note of Beethoven's left hand, and the strings only read over its
shoulder: they come in when the letter gets warmer, and go out when it doubts. What the flute cannot reach of the great climb of the end goes back to the piano, and
they share it, one bar each.

Who plays, and why. Piano: it is a piece for piano, and its left hand is half of it. Violins, violas and cellos with long notes: they are what a pedal does, chords
that stay in the air, and here they can grow. Bassoon: the bass of the two episodes, that in the piano is a single finger. Double basses and a roll of timpani: only in
the dark episode, where the same low A beats seventy times, like a heart. Plucked strings: the sunny one, that dances."""

from bt.band import legato

HALL = 1.8
LOUDNESS = -21

# The left hand of Beethoven: three notes that climb, and the bar is left open for whoever plays the tune
A, E, C, G = ("a2:.25 e3 a3 r:.75", "e2:.25 e3 g#3 r:.75", "c3:.25 g3 c4 r:.75", "g2:.25 g3 b3 r:.75")
HUSH = "r:1.5"


def write(s, _):
    p = s.play
    bars = " | ".join

    def theme(at, level=0.5, last=A):
        p("piano", "p " + bars([HUSH, A, E, A, HUSH, A, E, last]), at, level=level)

    def bridge(at, level=0.52):
        """And its echo of two hands: the left one answers the E an octave below"""
        p("piano", "mp " + bars([C, G, A, "e2:.25 e3 e4 r:.5 > e4:.25", "e5:.25 r:1.25"]), at, level=level)

    def warm(at, dyn="pp"):
        """The bridge, a third under the tune"""
        p("violins", legato(f"ppp < c5:1.5 | {dyn} b4 | > a4 | g#4:1.2 r:.3"), at)
        p("violas", legato(f"ppp < e4:1.5 | {dyn} d4 | > c4 | b3:1.2 r:.3"), at)
        p("cellos", legato(f"ppp < g3:1.5 | {dyn} g3 | > e3 | e3:1.2 r:.3"), at)

    def shoulder(at, dyn="ppp"):
        """Under the theme: two chords that change into each other"""
        for k in (1, 5):
            p("violas", legato(f"{dyn} < c4:1.5 | > b3 | a3:1 r:.5"), at + k)
            p("cellos", legato(f"{dyn} < e3:1.5 | > e3 | c3:1 r:.5"), at + k)

    # 1-22: the piano, alone; one cello in the bridge
    theme(1)
    theme(9)
    bridge(17)
    p("cellos", legato("ppp < e3:1.5 | pp d3 | > c3 | b2:1.2 r:.3"), 17)

    # 23-43: somebody reads over its shoulder
    theme(23)
    shoulder(23)
    bridge(31)
    warm(31)
    theme(37)
    shoulder(37)

    # 44: three chords that open the window
    p("piano", "p r:.75 [e4]:.25 [f4] [e4 g4]", 44, level=0.4)
    p("piano", "p r:.75 [bb3 c4]:.25 [a3 c4] [g3 bb3 c4]", 44, level=0.4)

    # 45-58: the sun
    sun = ["f3:.25 a3 c4 a3 c4 a3", "f3:.25 bb3 d4 bb3 d4 bb3", "f3:.25 e4 [f3 g3 bb3] e4 [f3 g3 bb3] e4", "f3:.25 a3 c4 a3 c4 a3", "f3:.25 a3 c4 a3 c4 a3", "e3:.25 a3 c4 a3 [d3 d4] f3", "g3:.25 e4 g3 e4 g3 f4"]  # fmt: skip
    steps = ["[c4 e4]:.5 r:.25 [f4 g4] [e4 g4] [d4 f4 g4]", "[c4 e4 g4]:.5 [f3 a3] [g3 b3]"]
    p("piano", "p " + bars(sun + steps * 2 + ["[g#3 b3]:.5 r:1"]), 45, level=0.42)
    p("bassoon", legato("ppp < f2:1.5 | pp bb2 | > c3 | f2:1.3 r:.2 | ppp < f3:1.5 | pp e3:1 d3:.5 | > g2:1.3 r:.2"), 45)  # fmt: skip
    p("violas", legato("ppp < a3:1.5 | pp bb3~ | > bb3 | a3:1.3 r:.2 | ppp < c4:1.5~ | pp c4:1 a3:.5 | > b3:1.3 r:.2"), 45)  # fmt: skip
    for inst, one, two, last in (("violas_pizz", "[g3 c4 e4]", "[f3 a3]", "[g3 b3]"), ("cellos_pizz", "c3", "f3", "g3")):  # fmt: skip
        p(inst, "p " + bars([f"{one}:.5 r:1", f"{one}:.5 {two} {last}"] * 2), 52, level=0.34)
    p("basses_pizz", "p c3:.5 r:1 | c3:.5 f2 g2 | c3:.5 r:1 | c3:.5 f2 g2", 52, level=0.3)
    p(
        "violins",
        legato("ppp < e4:1.25 f4:.25 | pp e4:.5 f4 > d4 | ppp < e4:1.25 f4:.25 | pp e4:.5 f4 > d4:.3 r:.2"),
        52,
    )
    p("violas_pizz", "p [g#3 b3]:.5 r:1", 56, level=0.34)

    # 60-80: the letter again, and now everybody knows it
    theme(60)
    shoulder(60)
    bridge(68)
    warm(68, "p")
    theme(74, last=HUSH)  # the low A begins there
    shoulder(74)

    # 81-98: what the letter does not say. The same low A, like a heart
    six = "{0}:.25 {0} {0} {0} {0} {0}"
    beat = [six.format("a2")] * 5 + ["[d2 a2]:.25 [d2 a2] [d2 a2] [d2 a2] [d2 a2] [d2 a2]", "[d#2 a2]:.25 [d#2 a2] [d#2 a2] [d#2 a2] [d#2 a2] [d#2 a2]", "[e2 a2]:.25 [e2 a2] [e2 a2] [e2 a2] [e2 g#2] [e2 g#2]", "[a1 a2]:.25 a2 a2 a2 a2 a2"]  # fmt: skip
    beat += (
        [six.format("a2")] * 3 + [six.format("bb2")] * 3 + [six.format("b2"), "c3:1 r:.5", "[e3 g#3]:.5 r:1"]
    )
    p("piano", "pp < " + bars(beat[:5]) + " | mp " + bars(beat[5:8]) + " | p < " + bars(beat[8:12]) + " | mf " + bars(beat[12:15]) + " | > " + bars(beat[15:]), 81, level=0.44)  # fmt: skip
    p("piano", "p [e4 g4 bb4]:1.5 | [f4 a4]:1 c#5:.25 d5 | [g#4 d5]:1 [g#4 d5]:.5 | [a4 c5]:1.5 | f4:1 e4:.25 d4 | [c4 f#4]:1 c4:.5 | c4:.5 e4 d4 | c4:1.5 | mp [e4 g4 bb4]:1.5 | [f4 a4]:1 c#5:.25 d5 | d5:1 d5:.5 | mf d5:1.5 | g4:1 f4:.25 eb4 | > [d4 f4]:1 [d4 f4]:.5 | [d4 f4]:1 [d4 f4]:.5 | p [c4 e4]:1 r:.5 | [d4 e4]:.5 r:1", 82, level=0.4)  # fmt: skip
    p("violins", legato("ppp < bb4:1.5 | a4 | p g#4 | a4 | f4 | > f#4 | e4 | c4:1.3 r:.2 | pp < bb4:1.5 | a4 | mp d5 | d5 | > g4 | f4 | pp f4 | e4:1 r:.5"), 82)  # fmt: skip
    p("violas", legato("ppp < g4:1.5 | f4 | p d4 | e4 | a3 | > c4 | a3:1 g#3:.5 | a3:1.3 r:.2 | pp < g4:1.5 | f4~ | mp f4~ | f4 | > eb4 | d4~ | pp d4 | c4:1 r:.5"), 82)  # fmt: skip
    p("cellos", legato("ppp < a2:1.5 | a2 | a2 | p a2 | a2 | d3 | > d#3 | e3 | a2:1.3 r:.2 | pp < a2:1.5 | a2 | a2 | mp bb2 | bb2 | > bb2 | b2 | pp c3:1 r:.5"), 81)  # fmt: skip
    p("bassoon", legato("ppp < d3:1.5 | pp d#3 | > e3 | a2:1.3 r:.2 | ppp < a2:1.5 | pp a2 | a2 | p bb2 | bb2 | > bb2 | b2 | pp c3:1 r:.5"), 86)  # fmt: skip
    p("basses", legato("ppp < d2:1.5 | pp d#2 | > e2 | a1:1.3 r:.2 | ppp < a1:1.5 | pp a1 | a1 | p bb1 | bb1 | > bb1 | b1 | pp c2:1 r:.5"), 86)  # fmt: skip
    p("timpani_roll", "ppp < a2:1.5 | pp a2:1.5 | > bb2:1.3 r:.2", 91)

    # 99-103: the great climb, one bar for the piano, one for the flute, two for the piano, one for the flute
    p("piano", "p < a3:1/6 c4 e4 a4 c5 e5 > d5 c5 b4 | r:1.5 | mp a5:1/6 c6 e6 a6 c7 e7 > d7 c7 b6 | bb6 a6 g#6 g6 f#6 f6 p e6 d#6 d6", 99, level=0.5)  # fmt: skip
    p("piano", "p a1:.5 r [a3 c4 e4] | [a3 c4 e4]:.5 r [a3 c4 e4] | [a3 c4 e4]:.5 r [a3 c4 e4] | [a3 c4 e4]:.5 r:1", 99, level=0.4)  # fmt: skip

    # 104-125: the letter is put away
    theme(104)
    bridge(112)
    warm(112)
    theme(118, 0.44, last="[a1 a2]:1.5")
    p("violas", legato("ppp < c4:1.5 | > b3 | c4:1.4 r:.1"), 123)
    p("cellos", legato("ppp < e3:1.5 | > e3 | a2:1.4 r:.1"), 123)
    p("violins", "r:.1 ppp > a4:1.3 r:.1", 125)

    s.trim |= {"piano": 0, "violins": -5, "violas": -3, "cellos": -2, "bassoon": -5, "timpani_roll": -4}
    s.dynamics([(0, 1.3), (16, 1.3), (17, 1), (22, 1), (23, 1.3), (30, 1.3), (31, 0.95), (36, 0.95), (37, 1.3), (44, 1.2), (45, 1), (51, 1), (52, 0.8), (56, 0.8), (60, 1.35), (67, 1.35), (68, 0.95), (73, 0.95), (74, 1.3), (80, 1.2), (84, 0.8), (88, 0.72), (92, 0.55), (95, 0.55), (97, 0.9), (99, 1.1), (103, 1.1), (104, 1.35), (111, 1.35), (112, 0.95), (117, 0.95), (118, 1.3), (126, 1.3)])  # fmt: skip
