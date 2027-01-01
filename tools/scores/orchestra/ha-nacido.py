"""He is born, the holy Child: “play, oboes; sound, bagpipes”, say the words, and it would be a pity not to take any notice. In France that is how it was announced: in the street, and with the lungs.

Who plays, and why. Bassoon and cellos: the bagpipes, with their note that does not stop. Oboe: the oboes that the words ask for. Frame drum and tambourine: those who dance. Plucked strings: the clogs.
Piano, violins, violas and double basses: the square. Horns and trumpet: the town gate. Harp: the verses, which tell of the stable and are quieter."""

from bt.patterns import patterns

HALL = 1.8
LOUDNESS = -19.5
ROUND = (100, 4)
WHY = "It is a refrain with verses, and it always comes back to the refrain. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "x": ("g2 | g2 | g2 | g2", "b3 | b3 | b3 | b3", "d4 | d4 | d4 | d4"),
        "y": ("g2 | b2 | d3 g2 | d3", "b3 | b3 | a3 g3 | a3", "d4 | d4 | c4 b3 | c4"),
        "z": ("g2 d3 | g2 | d3 | g2", "b3 a3 | b3 | a3 | g3", "d4 c4 | d4 | f#4 | d4"),
        "u": ("g2 d3 | b2 | c3 | d3", "b3 c4 | b3 | c4 | a3", "d4 f#4 | g4 | e4 | f#4"),
        "v": ("g2 d3 | g2 | d3 g2 | g2 d3", "b3 c4 | b3 | a3 b3 | b3 a3", "d4 f#4 | g4 | f#4 d4 | d4 c4"),
        "w": ("g2 d3 | g2 | d3 g2 | d3", "b3 c4 | b3 | a3 b3 | a3", "d4 f#4 | g4 | f#4 d4 | d4"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    def pipes(a, b):
        hold("bassoon", a, " | ".join(["g2"] * (b - a)), level=0.34)
        hold("cellos", a, " | ".join(["d3"] * (b - a)))

    # 0-3: the bagpipes
    pipes(0, 4)
    p("oboe", "r:2 | r:2 | p (d5:.5 b4 c5 > a4) | r:2", 0, level=0.28)

    # 4-19: the refrain, in the street
    pipes(4, 20)
    off("violas_pizz", 12, 20, 0.38)
    s.beat("frame_drum", "o.oo", 4, 15, level=0.18)

    # 20-35: a verse
    wave("harp", 20, 36, 0.42)
    feet("basses_pizz", 20, 36, 0.36)
    strings(20, "uvuw", ("violas",))
    strings(28, "uw", ("cellos",))
    p("oboe", "r:2 | r:2 | r:2 | r:1 p (a4:.5 f#4:.4) r:.1", 20, level=0.22)

    # 36-51: the clogs
    feet("cellos_pizz", 36, 52, 0.44)
    off("violas_pizz", 36, 52, 0.38)
    feet("basses_pizz", 36, 52, 0.36)
    s.beat("tambourine", ".o.o", 36, 15, level=0.12)

    # 52-67: the square
    feet("piano", 52, 68, 0.44)
    off("piano", 52, 68, 0.34)
    feet("basses_pizz", 52, 68, 0.4)
    strings(52, "xyxz", ("violas", "cellos"))
    strings(60, "xz", ("violins",))
    s.beat("frame_drum", "o.oo", 52, 15, level=0.17)

    # 68-83: the other verse
    wave("harp", 68, 84, 0.4)
    feet("basses_pizz", 68, 84, 0.36)
    strings(68, "uvuw", ("violins", "violas", "cellos"))
    hold("horn", 76, "b3 a3 | b3 | g3 | a3 | b3 a3 | b3 | a3 b3 | a3", level=0.32)

    # 84-99: oboes and bagpipes
    feet("piano", 84, 99, 0.48, "mp")
    off("piano", 84, 99, 0.38, "mp")
    feet("basses_pizz", 84, 99, 0.46, "mp")
    strings(84, "xyxz", ("violins", "violas", "cellos"), "pp", "mp")
    hold("bassoon", 84, " | ".join(["g2"] * 6), level=0.32)
    hold("horn", 92, "b3 | b3 | b3 | b3 | b3 a3 | b3 | a3 | b3", "pp", "p")
    p("trumpet", "r:1 p g4:.5. b4. | d5:.7. r:1.3", 91, level=0.18)
    p("piano", "mp [g2 d3 g3 b3]!:1.6 r:.4", 99, level=0.46)
    s.beat("frame_drum", "x.oo", 84, 15, level=0.2)
    s.beat("tambourine", ".o.o", 84, 15, level=0.13)

    # 100-103: the bag is emptied
    pipes(100, 104)
    p("oboe", "r:2 | p (d5:.5 b4 c5 > a4) | r:2 | r:1 pp g4:.9 r:.1", 100, level=0.26)
    s.beat("frame_drum", "o.oo", 100, 2, level=0.12)

    s.trim |= {"harp": -4, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trumpet": -5, "bassoon": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 2.1), (11, 2.1), (12, 0.98), (19, 1), (20, 0.95), (35, 0.9), (36, 0.78), (51, 0.8), (52, 0.64), (67, 0.6), (68, 0.98), (83, 0.94), (84, 0.5), (99, 0.5), (100, 1.1), (103, 1.1)])  # fmt: skip
