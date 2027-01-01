"""I have seen the wolf: the wolf, the fox and the hare, dancing round a tree in the middle of the night. He who tells it has walked home alone, and swears that he had drunk nothing. They dance as animals do: with one note underneath and a drum.

Who plays, and why. Frame drums: the ground under the paws. Bassoon and cellos: the night, one note and no more. Strumstick: the hare. Clarinet: the fox. Double basses and low drum: the wolf.
Violas and violins: the trees, that have come closer. Horn: the moon."""

from bt.patterns import patterns

HALL = 1.9
LOUDNESS = -19.5
ROUND = (37, 4)
WHY = "They dance round a tree, and a circle has no end. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": ("a2 | g2 a2 | a2 | g2 a2", "a3 | b3 a3 | a3 | b3 a3", "e4 | d4 c4 | e4 | d4 c4"),
        "b": ("a2 | g2 | a2 | e3", "a3 | b3 | a3 | g3", "e4 | d4 | e4 | b3"),
        "c": ("a2 | g2 | a2 | g2 a2", "a3 | b3 | a3 | b3 a3", "e4 | d4 | e4 | d4 c4"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    def night(a, b, level=0.34):
        hold("bassoon", a, " | ".join(["a2"] * (b - a)), level=level)
        hold("cellos", a, " | ".join(["e3"] * (b - a)))

    # 0-3: night
    night(0, 4)
    s.beat("frame_drum", "o..oo.o.", 0, 12, level=0.19)

    # 4-11: one note and a drum
    night(4, 12)
    off("violas_pizz", 8, 12, 0.36)

    # 12-19: the hare
    off("strumstick", 12, 20, 0.3)
    feet("cellos_pizz", 12, 20, 0.44)
    off("violas_pizz", 12, 20, 0.34)
    s.beat("frame_drum", "o..oo.oo", 12, 8, level=0.18)
    s.beat("frame_drum_small", "..o..o.o", 12, 8, level=0.12)

    # 20-27: the fox
    feet("cellos_pizz", 20, 28, 0.42)
    off("violas_pizz", 20, 28, 0.38)
    off("strumstick", 20, 28, 0.26)
    feet("basses_pizz", 20, 28, 0.38)
    strings(20, "aa", ("violins",))
    p("clarinet", "r:4 | r:4 | r:4 | r:3 p (c5:.25 b4 > a4:.3) r:.2", 20, level=0.24)
    s.beat("frame_drum", "o..oo.oo", 20, 8, level=0.19)

    # 28-36: the wolf
    feet("piano", 28, 35, 0.48, "mp")
    off("piano", 28, 35, 0.38, "mp")
    feet("basses_pizz", 28, 35, 0.48, "mp")
    strings(28, "bc", ("violins", "violas", "cellos"), "pp", "mf")
    hold("horn", 28, "a3 | g3 | a3 | g3 | a3 | g3 | a3 | g3 a3", "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:1 [a2 e3 a3 c4]!:3 | r:4", 35, level=0.46)
    s.beat("frame_drum", "x..oo.oo", 28, 7, level=0.21)
    s.beat("tom_low", "x...x...", 28, 7, level=0.16)
    s.beat("tambourine", "..o...o.", 28, 7, level=0.13)

    # 37-40: who would believe it?
    night(37, 41)
    s.beat("frame_drum", "o..oo.o.", 37, 3, level=0.14)
    p("clarinet", "r:4 | r:2 p (e5:.5 c5:.5 > a4:.7) r:.3 | r:4 | r:4", 37, level=0.22)

    s.trim |= {"strumstick": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon": -5, "clarinet": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.5), (11, 1.4), (12, 1.05), (19, 1.05), (20, 1), (27, 0.95), (28, 0.6), (36, 0.62), (37, 1.1), (40, 1.1)])  # fmt: skip
