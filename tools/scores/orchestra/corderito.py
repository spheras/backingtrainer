"""Mary Had a Little Lamb: it happened. The girl was called Mary Sawyer, her brother dared her to take the lamb to school, and it waited for her under the desk until she was called to the blackboard. These were also the first words that a machine ever repeated to a man, and he turned pale.

Who plays, and why. Piano of the house: the school. Plucked strings: four small hooves on a wooden floor. Clarinet: the lamb, which answers out of its turn. Short bassoon: the master.
Violins, violas and cellos: the meadow that is seen through the window. Snare drum and triangle: the bell, and feet under the desks. Horns, piano and double basses: playtime."""

from bt.patterns import patterns

HALL = 1.5
LOUDNESS = -19
ROUND = (28, 4)
WHY = "Everywhere that Mary went, the lamb was sure to go, and she goes every day. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "g2 | b2 | d3 | g2 | g2 | b2 | d3 | g2",
        "violas": "b3 | b3 | a3 | b3 | b3 | b3 | a3 | b3",
        "violins": "d4 | d4 | c4 | d4 | d4 | d4 | c4 | d4",
    }

    # 0-3: the school
    feet("piano_upright", 0, 3, 0.48)
    off("piano_upright", 0, 3, 0.42)
    p("piano_upright", "p > [d3 a3 c4 f#4]!:2.5 r:1.5", 3, level=0.46)
    s.beat("triangle", "o.......", 0, 3, level=0.1)

    # 4-11: four small hooves
    feet("cellos_pizz", 4, 12, 0.44)
    off("violas_pizz", 4, 12, 0.38)
    p("clarinet", "r:3 p (d5:.5. b4:.4.) r:.1", 11, level=0.24)

    # 12-19: the master
    feet("bassoon_short", 12, 20, 0.38)
    off("piano_upright", 12, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.36)
    hold("violins", 12, lines["violins"])
    p("clarinet", "r:3 p (d5:.5. b4:.4.) r:.1", 19, level=0.24)
    s.beat("snare_tap", "..o...o.", 12, 8, level=0.09)

    # 20-27: playtime
    feet("piano", 20, 27, 0.48, "mp")
    off("piano", 20, 27, 0.4, "mp")
    feet("basses_pizz", 20, 27, 0.48, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 20, lines[inst], "pp", "mp")
    hold("horn", 20, lines["violas"], "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 27, level=0.46)
    s.beat("snare_tap", "x.o.x.oo", 20, 7, level=0.12)
    s.beat("triangle", "o.......", 20, 7, level=0.11)

    # 28-31: it waits at the gate
    p(
        "piano_upright",
        "p c3:1. [g3 c4 e4]:.5. r g2:1. [g3 c4 e4]:.5. r | g2:1. [g3 b3 d4]:.5. r d3:1. [g3 b3 d4]:.5. r | > [d3 a3 c4 f#4]!:2.5 r:1.5 | pp [g2 d3 g3 b3]!:3 r:1",
        28,
        level=0.42,
    )
    p("clarinet", "r:4 | r:3 p (d5:.5. b4:.4.) r:.1 | r:4 | r:4", 28, level=0.22)

    s.trim |= {"piano_upright": -5, "bassoon_short": -7, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.15), (11, 1.1), (12, 0.96), (19, 0.94), (20, 0.62), (27, 0.62), (28, 1), (31, 1)])  # fmt: skip
