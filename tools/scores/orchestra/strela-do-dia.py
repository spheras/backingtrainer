"""Saint Mary, star of the day: the king who had it written down wanted to be remembered as a troubadour. In the pictures of his book there are Christians, Moors and Jews who play together, each one with what he brought from home, and that is how it is played here.

Who plays, and why. Frame drum: it is in nearly all of those pictures. Guitar: the oud and the citole. Plucked strings: the psalteries. Bassoon: the drone of the hurdy-gurdy. Tambourine: the dancer on the margin of the page.
Oboe: the shawm, which is played with the cheeks blown out. Violas, violins and cellos: the fiddles, held on the knee. Horns, piano and double basses: the king’s court, when he comes in himself."""

from bt.patterns import patterns

HALL = 1.9
LOUDNESS = -19.5
ROUND = (84, 4)
WHY = "Each of these songs tells a miracle in many verses, and the refrain comes back after every one. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "B7": ("b2", "f#3", "[f#3 a3 d#4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "A": ("a2", "e3", "[a3 c#4 e4]"),
    "Bm": ("b2", "f#3", "[f#3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": (
            "e3 | d3 | a2 e3 | e3 | e3 | d3 | e3 | e3",
            "g3 | a3 | a3 g3 | g3 | g3 | a3 | g3 | g3",
            "b3 | d4 | c#4 b3 | b3 | b3 | d4 | b3 | b3",
        ),
        "b": (
            "a2 e3 | a2 | b2 | a2 | a2 e3 | a2 | b2 | b2",
            "a3 g3 | a3 | f#3 | a3 | a3 g3 | a3 | f#3 | f#3",
            "c#4 b3 | c#4 | d4 | c#4 | c#4 b3 | c#4 | d4 | d4",
        ),
        "c": (
            "a2 d3 | a2 | d3 | a2 | a2 | a2 | b2 | a2",
            "a3 | a3 | a3 | a3 | a3 | a3 | f#3 | a3",
            "c#4 d4 | c#4 | d4 | c#4 | c#4 | c#4 | d4 | c#4",
        ),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 8 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: the drum of the pictures
    s.beat("frame_drum", "o.oo", 0, 20, level=0.19)
    hold("bassoon", 0, "e3 | e3 | e3 | b2", level=0.36)
    p("guitar", "r:2 | r:2 | p e3:.5 b3 e4 b3 | > [b2 f#3 a3 d#4]!:1.5 r:.5", 0, level=0.44)

    # 4-19: the oud
    feet("guitar", 4, 20, 0.46)
    off("guitar", 4, 20, 0.4)
    hold("bassoon", 12, parts["a"][0], level=0.3)

    # 20-35: the psalteries
    feet("cellos_pizz", 20, 36, 0.44)
    off("violas_pizz", 20, 36, 0.38)
    feet("basses_pizz", 20, 36, 0.36)
    strings(28, "c", ("violins",))
    s.beat("tambourine", "o.oo", 20, 16, level=0.11)

    # 36-59: the fiddles
    feet("guitar", 36, 60, 0.42)
    off("guitar", 36, 60, 0.36)
    feet("basses_pizz", 36, 60, 0.38)
    strings(44, "aa", ("violas", "cellos"))
    hold("oboe", 52, "e4 | d4 | c#4 e4 | e4 | e4 | d4 | e4 | e4", level=0.22)
    s.beat("frame_drum", "o.oo", 36, 24, level=0.18)

    # 60-83: the king’s court
    feet("piano", 60, 83, 0.48, "mp")
    off("piano", 60, 83, 0.38, "mp")
    feet("basses_pizz", 60, 83, 0.46, "mp")
    strings(60, "bca", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 68, parts["c"][1], "pp", "p")
    hold("horn", 76, parts["a"][1], "pp", "p")
    p("piano", "mp [e2 b2 e3 g3]!:1.6 r:.4", 83, level=0.46)
    s.beat("frame_drum", "x.oo", 60, 23, level=0.2)
    s.beat("tambourine", "o.oo", 60, 23, level=0.13)

    # 84-87: the book is closed
    s.beat("frame_drum", "o.oo", 84, 3, level=0.13)
    hold("bassoon", 84, "e3 | e3 | b2 | e3", level=0.32)
    p(
        "guitar",
        "p e3:.5 b3 e4 b3 | a2 e3 a3 c4 | > [b2 f#3 a3 d#4]!:1.5 r:.5 | pp [e3 b3 e4]!:1.7 r:.3",
        84,
        level=0.42,
    )

    s.trim |= {"guitar": -10, "oboe": -7, "bassoon": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.1), (19, 1.05), (20, 0.98), (35, 0.94), (36, 1), (43, 1), (44, 0.94), (59, 0.9), (60, 0.62), (83, 0.62), (84, 1.05), (87, 1.05)])  # fmt: skip
