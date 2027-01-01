"""Hector the Hero: the general had been the son of a crofter and had risen from the ranks, and when he died in disgrace, and by his own hand, half of Scotland walked behind him. The fiddler was his friend, and did not write one word about it. He wrote this.

Who plays, and why. Harp: the friend, at home, with the letter. Cellos and bassoon: one note that is held, as pipes do when they walk before a coffin. Plucked strings: people on the road. Violins and violas: the fiddler, and those who learnt from him.
Horns: the hills of the north. Trombones: the regiment, which did come. Field drum, far away and with a cloth over it: the steps. Piano and double basses: all of them."""

from bt.patterns import patterns

HALL = 2.3
LOUDNESS = -20
ROUND = (132, 4)
WHY = "It is played twice with its repeats, and again while there is somebody on the road. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": (
            "g2 | c3 | b2 | g2 | e3 | c3 | a2 | d3",
            "b3 | g3 | b3 | b3 | g3 | g3 | a3 | a3",
            "d4 | e4 | d4 | d4 | b3 | c4 | c4 | d4",
        ),
        "b": (
            "e3 | c3 | b2 | c3 | g2 | d3 | g2 | g2",
            "g3 | g3 | b3 | g3 | b3 | a3 | b3 | b3",
            "b3 | c4 | d4 | e4 | d4 | d4 | d4 | d4",
        ),
        "c": (
            "e3 | c3 | b2 | g2 | e3 | e3 | a2 | d3",
            "g3 | g3 | b3 | b3 | g3 | g3 | a3 | a3",
            "b3 | e4 | d4 | d4 | b3 | e4 | c4 | d4",
        ),
        "d": (
            "c3 | c3 | b2 | g2 | e3 | e3 | a2 | d3",
            "g3 | g3 | b3 | b3 | g3 | g3 | a3 | a3",
            "e4 | e4 | d4 | d4 | e4 | b3 | c4 | d4",
        ),
        "e": (
            "c3 | c3 | b2 | c3 | g2 | d3 | g2 | g2",
            "g3 | g3 | b3 | g3 | b3 | a3 | b3 | b3",
            "e4 | e4 | d4 | e4 | d4 | d4 | d4 | d4",
        ),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 8 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    def more(inst, a, kinds, line, soft, loud, level=None):
        for k, x in enumerate(kinds):
            hold(inst, a + 8 * k, parts[x][line], soft, loud, level)

    # 0-3: the letter
    p(
        "harp",
        "p g2:.5 d3 g3 b3 g3 d3 | c3 g3 c4 e4 c4 g3 | g2 d3 g3 b3 g3 d3 | > [d3 a3 c4 f#4]!:1 r:2",
        0,
        level=0.44,
    )

    # 4-19: at home
    wave("harp", 4, 20, 0.42)
    strings(12, "b", ("cellos",))

    # 20-35: the fiddler
    wave("harp", 20, 36, 0.38)
    strings(20, "cb", ("cellos", "violas"))
    feet("basses_pizz", 28, 36, 0.34)

    # 36-51: the hills
    feet("cellos_pizz", 36, 52, 0.42)
    off("harp", 36, 52, 0.36)
    feet("basses_pizz", 36, 52, 0.36)
    more("horn", 36, "de", 1, "ppp", "pp", 0.36)
    strings(44, "e", ("violins",))

    # 52-67: those who learnt from him
    wave("harp", 52, 68, 0.34)
    feet("basses_pizz", 52, 68, 0.38)
    strings(52, "db", ("violins", "violas", "cellos"), "ppp", "p")

    # 68-83: before the coffin
    hold("bassoon", 68, " | ".join(["g2", "g2", "g2", "g2", "e3", "c3", "a2", "d3"]), level=0.36)
    hold("bassoon", 76, parts["b"][0], level=0.34)
    feet("cellos_pizz", 68, 84, 0.42)
    off("violas_pizz", 68, 84, 0.34)
    s.beat("snare_tap", "o...oo", 68, 16, level=0.06)

    # 84-99: people on the road
    feet("cellos_pizz", 84, 100, 0.4)
    off("harp", 84, 100, 0.34)
    feet("basses_pizz", 84, 100, 0.36)
    strings(84, "cb", ("violas", "violins"))
    s.beat("snare_tap", "o...oo", 84, 16, level=0.06)

    # 100-115: the regiment, which did come
    more("trombone", 100, "de", 1, "pp", "p", 0.36)
    strings(100, "de", ("cellos", "violins"), "ppp", "p")
    feet("basses_pizz", 100, 116, 0.42)
    feet("harp", 100, 116, 0.36)
    off("harp", 100, 116, 0.32)
    s.beat("snare_tap", "o...oo", 100, 16, level=0.07)

    # 116-131: all of them
    feet("piano", 116, 130, 0.46, "mp")
    off("piano", 116, 130, 0.34, "mp")
    wave("harp", 116, 130, 0.28)
    feet("basses_pizz", 116, 130, 0.44, "mp")
    strings(116, "db", ("violins", "violas", "cellos"), "pp", "mp")
    more("horn", 116, "db", 1, "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5 | r:3", 130, level=0.44)
    s.beat("snare_tap", "o...oo", 116, 14, level=0.07)

    # 132-135: the letter again
    p(
        "harp",
        "p c3:.5 g3 c4 e4 c4 g3 | g2 d3 g3 b3 g3 d3 | > [d3 a3 c4 f#4]!:2.4 r:.6 | pp [g2 d3 g3 b3]!:2.6 r:.4",
        132,
        level=0.42,
    )
    hold("cellos", 132, "c3 | b2 | a2 | g2")

    s.trim |= {"harp": -4, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trombone": -4, "bassoon": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.1), (11, 1.1), (12, 1), (19, 1), (20, 0.95), (35, 0.9), (36, 0.95), (51, 0.92), (52, 0.76), (67, 0.74), (68, 1.05), (83, 1.05), (84, 0.94), (99, 0.92), (100, 0.74), (115, 0.72), (116, 0.56), (131, 0.56), (132, 1.05), (135, 1.05)])  # fmt: skip
