"""Ring, little bell: a child knocks at the door, in the snow, with a bell in the hand, and asks to be let in. Inside they take a while. In the last verse the door is open and everything that can ring is ringing.

Who plays, and why. Glockenspiel: the little bell, which answers in the places where the tune says “klingelingeling”. Plucked strings: the snow under the feet. Harp: the light behind the window.
Clarinet: a cat on the other side of the glass. Piano, violins, violas and cellos: the house, warm. Horn: the chimney. Triangle and sleigh bells: all the rest that can ring."""

from bt.patterns import patterns

HALL = 1.9
LOUDNESS = -20
ROUND = (52, 4)
WHY = "It is a carol of several verses, with the same refrain before and after. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "C": ("c3", "g2", "[e3 g3 c4]"),
    "Bb": ("bb2", "f3", "[f3 bb3 d4]"),
    "C7": ("c3", "g2", "[e3 g3 bb3]"),
    "G7": ("g2", "d3", "[f3 g3 b3]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    def walk(low_, high, a, b, level, dyn="p"):
        """A low note and a chord in each half of the bar"""

        def bar(h):
            second = V[h[1]][0] if h[1] != h[0] else V[h[0]][1]
            return f"{V[h[0]][0]}:.5. r {second}. r", f"r:.5 {V[h[0]][2]}:.5. r {V[h[1]][2]}."

        if low_:
            p(low_, f"{dyn} " + bars(bar(h)[0] for h in song[a:b]), a, level=level)
        if high:
            p(high, f"{dyn} " + bars(bar(h)[1] for h in song[a:b]), a, level=level * 0.86)

    parts = {
        "r": ("f2 | f2 | c3 | f2", "a3 | a3 | bb3 | a3", "c4 | f4 | e4 | c4"),
        "s": ("c3 f2 | f2 c3 | c3 | c3 f2", "bb3 a3 | a3 g3 | bb3 | bb3 a3", "e4 c4 | c4 | e4 | e4 c4"),
        "t": ("g2 | c3 | f2 g2 | g2 c3", "b3 | c4 | a3 b3 | b3 g3", "d4 | e4 | c4 d4 | f4 e4"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    ring = "r:2 | r:2 | r:2 | r:1 p c6:.25 a5 c6 a5"

    # 0-3: somebody is coming
    walk("cellos_pizz", "violas_pizz", 0, 3, 0.42)
    p("cellos_pizz", "p > c3:1. r", 3, level=0.42)
    p("glockenspiel", "r:2 | r:2 | p c6:.25 a5 c6 a5 c6:1 | r:2", 0, level=0.14)

    # 4-19: in the snow
    walk("cellos_pizz", "violas_pizz", 4, 20, 0.44)
    p("glockenspiel", ring, 4, level=0.13)
    p("glockenspiel", ring, 16, level=0.13)
    walk("basses_pizz", None, 12, 20, 0.38)

    # 20-35: the light behind the window
    walk("harp", "harp", 20, 36, 0.44)
    walk("basses_pizz", None, 20, 36, 0.38)
    strings(20, "rstr", ("violas",))
    strings(28, "tr", ("cellos",))
    p("glockenspiel", ring, 20, level=0.12)
    p("clarinet", "r:2 | r:2 | r:2 | r:1 p (e4:.25 f4 > g4:.4) r:.1", 28, level=0.24)
    p("glockenspiel", ring, 32, level=0.12)

    # 36-51: the door is open
    walk("piano", "piano", 36, 51, 0.48, "mp")
    walk("basses_pizz", None, 36, 51, 0.44, "mp")
    strings(36, "rstr", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 44, "g3 | g3 | a3 g3 | g3 | a3 | a3 | g3 | a3", "pp", "p")
    p("glockenspiel", ring, 36, level=0.12)
    p("glockenspiel", ring, 48, level=0.12)
    p("piano", "mp [f2 c3 f3 a3]!:1.6 r:.4", 51, level=0.46)
    s.beat("triangle", ".o.o", 36, 15, level=0.11)
    s.beat("sleigh_bells", "oooo", 44, 7, level=0.08)

    # 52-55: once more, from inside
    p(
        "harp",
        "p [bb2 f3 bb3 d4]!:2 | [f2 c3 f3 a3]!:2 | > [c3 g3 bb3 e4]!:1.5 r:.5 | pp [f2 c3 f3 a3 c4]!:2",
        52,
        level=0.42,
    )
    p("glockenspiel", "r:2 | p c6:.25 a5 c6 a5 f5:1 | r:2 | pp c6:.25 a5 c6 a5 f5:1", 52, level=0.13)

    s.trim |= {"harp": -4, "glockenspiel": -8, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.15), (19, 1.1), (20, 0.95), (35, 0.9), (36, 0.66), (51, 0.66), (52, 1.05), (55, 1.05)])  # fmt: skip
