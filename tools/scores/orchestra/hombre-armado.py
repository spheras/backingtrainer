"""The armed man: he is to be feared, and it has been cried in every street that whoever has a coat of iron should put it on. Nobody knows who he was. So many masses were written over this song that it must have been on everybody’s lips, also in church.

Who plays, and why. Field drum: the crier. Trombones: the iron, that is how the tower bands sounded. Short bassoon: the one who puts on the coat in a hurry. Plucked strings: people who run home. Horns: the call from the wall, which the tune itself has inside.
Violins, violas, cellos and double basses: the town, all together behind its gate. Timpani: the gate. Harpsichord: the coins of the one who sells the armours."""

from bt.patterns import patterns

HALL = 2
LOUDNESS = -21
ROUND = (68, 4)
WHY = "It is a street song, and it was cried in every street of the town. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "Bb": ("bb2", "f3", "[f3 bb3 d4]"),
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "Eb": ("eb3", "bb2", "[g3 bb3 eb4]"),
    "C7": ("c3", "g2", "[g3 bb3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    man = {
        "cellos": "f2 | bb2 | f2:1 g2:2 | f2 | f2 | f2 | f2:1 bb2:2 | f2:1 g2:2 | f2",
        "violas": "a3 | bb3 | a3:1 bb3:2 | a3 | a3 | a3 | a3:1 bb3:2 | a3:1 bb3:2 | a3",
        "violins": "c4 | d4 | c4:1 d4:2 | c4 | c4 | c4 | c4:1 d4:2 | c4:1 d4:2 | c4",
    }
    cry = {
        "cellos": "f2 | f2 | f2 | eb3 | f2 | f2 | f2 | eb3 | f2 | f2 | eb3:1 bb2:2 | eb3:1 bb2:2 | f2",
        "violas": "a3 | a3 | a3 | g3 | a3 | a3 | a3 | g3 | a3 | a3 | g3:1 f3:2 | g3:1 f3:2 | a3",
        "violins": "c4 | c4 | c4 | bb3 | c4 | c4 | c4 | bb3 | c4 | c4 | bb3 | bb3 | c4",
    }

    # 0-3: the crier
    s.beat("snare_tap", "o.ooo.", 0, 13, level=0.11)
    s.beat("bass_drum", "o.....", 0, 13, level=0.14)
    p(
        "trombone",
        "p f3:2 f3:1. | [f3 bb3]:2 [f3 bb3]:1. | [f3 c4]:2 [f3 a3]:1. | > [g3 c4]:2.4 r:.6",
        0,
        level=0.34,
    )

    # 4-14: a coat of iron
    feet("bassoon_short", 4, 15, 0.42)
    off("violas_pizz", 4, 15, 0.38)
    feet("cellos_pizz", 8, 15, 0.42)

    # 15-26: people who run home
    feet("cellos_pizz", 15, 27, 0.44)
    off("violas_pizz", 15, 27, 0.38)
    feet("basses_pizz", 15, 27, 0.38)
    off("harpsichord", 15, 26, 0.3)
    p("horn", "r:3 | r:3 | r:3 | r:1 p [f3 c4]:.5. [f3 c4]. [f3 c4]:.8 r:.2", 15, level=0.32)
    p("horn", "r:3 | p [f3 c4]:1. [f3 c4]:.5. [f3 c4]. [f3 c4]:.8 r:.2", 25, level=0.32)

    # 27-35: the iron
    feet("cellos_pizz", 27, 36, 0.4)
    feet("basses_pizz", 27, 36, 0.38)
    off("violas_pizz", 27, 36, 0.36)
    hold("trombone", 27, man["violas"], level=0.32)
    hold("bassoon", 27, man["cellos"], level=0.32)
    s.beat("snare_tap", "o.ooo.", 27, 9, level=0.1)
    s.beat("bass_drum", "o.....", 27, 9, level=0.14)

    # 36-46: the one who sells them
    feet("harpsichord", 36, 47, 0.42)
    off("harpsichord", 36, 47, 0.36)
    feet("basses_pizz", 36, 47, 0.36)
    hold("violas", 36, man["violas"] + " | a3 | a3")
    hold("violins", 36, man["violins"] + " | c4 | c4")

    # 47-67: behind the gate
    feet("piano", 47, 67, 0.48, "mp")
    off("piano", 47, 67, 0.38, "mp")
    feet("basses_pizz", 47, 67, 0.46, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 47, " | ".join(cry[inst].split(" | ")[2:]), "pp", "mp")
        hold(inst, 59, man[inst], "pp", "mp")
    hold("horn", 47, "a3 | g3 | a3 | a3 | a3 | g3 | a3 | a3 | g3:1 f3:2 | g3:1 f3:2 | a3", "pp", "p")
    p("horn", "p [f3 c4]:1. [f3 c4]:.5. [f3 c4]. [f3 c4]:.8 r:.2", 58, level=0.34)
    hold("trombone", 59, man["violas"], "pp", "p", 0.32)
    p("timpani", "p f2:1 r:2 | r:3 | r:3 | f2:1 r c3 | f2:1 r:2 | f2:1 r:2 | r:3 | r:3", 59, level=0.26)
    p("piano", "mp [f2 c3 f3 a3]!:2.5 r:.5", 67, level=0.46)
    s.beat("snare_tap", "x.ooo.", 47, 20, level=0.13)
    s.beat("bass_drum", "x.....", 47, 20, level=0.16)

    # 68-71: round the corner
    s.beat("snare_tap", "o.ooo.", 68, 3, level=0.07)
    s.beat("bass_drum", "o.....", 68, 4, level=0.1)
    p(
        "trombone",
        "p f3:2 f3:1. | [f3 bb3]:2 [f3 bb3]:1. | > [f3 c4]:2 [f3 a3]:1. | pp [f3 c4]:2.5 r:.5",
        68,
        level=0.3,
    )

    s.trim |= {"harpsichord": -8, "violins": -2, "violas": 0, "cellos": 2, "trombone": -4, "horn": -3, "bassoon": -5, "bassoon_short": -7, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.3), (4, 1.15), (14, 1.1), (15, 0.98), (26, 0.98), (27, 0.95), (35, 0.95), (36, 0.95), (46, 0.9), (47, 0.62), (67, 0.62), (68, 1.3), (71, 1.3)])  # fmt: skip
