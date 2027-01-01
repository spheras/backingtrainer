"""The march of the Kings: somebody is on the road early, hears drums, and has to step aside. First one sees only dust; then the guards, the pages, the chariots; at the end the three of them, and the camels. And then the dust again.

Who plays, and why. Snare drum and timpani: the procession, from the first bar to the last. Short bassoon and plucked basses: the camels. Plucked strings: the pages. Clarinet: a page who is out of step.
Horns, trombones and trumpet: the guard. Piano, violins, violas and cellos: the kings. Tambourine and cymbal: the harness, all of gold."""

from bt.patterns import patterns

HALL = 1.9
LOUDNESS = -19.5
ROUND = (36, 4)
WHY = "It is a march for a long procession, and three kings take time to go by. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "Cm": ("c3", "g2", "[g3 c4 eb4]"),
    "D7": ("d3", "a2", "[f#3 c4 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": ("g2 | g2 c3 | c3 d3 | d3 g2", "bb3 | bb3 c4 | c4 | c4 bb3", "d4 | d4 eb4 | g4 f#4 | f#4 d4"),
        "b": ("g2 | g2 c3 | c3 d3 | g2 d3", "bb3 | bb3 c4 | c4 | bb3 c4", "d4 | d4 eb4 | g4 f#4 | d4 f#4"),
        "c": ("g2 d3 | c3 | g2 c3 | d3", "bb3 c4 | eb4 | bb3 c4 | c4", "d4 f#4 | g4 | d4 eb4 | d4"),
        "d": ("g2 d3 | c3 | c3 d3 | g2", "bb3 c4 | eb4 | c4 | bb3", "d4 f#4 | g4 | g4 f#4 | d4"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: dust
    s.beat("snare_tap", "o..oo.o.", 0, 12, level=0.11)
    p("timpani", "p g2:1 d2 g2 d2 | g2 d2 g2 d2 | g2 d2 g2 d2 | > d2 r d2 r", 0, level=0.22)
    p("bassoon_short", "r:4 | r:4 | p g2:1. d3. g2. d3. | > d3. a2. d3. r", 0, level=0.38)

    # 4-11: the pages
    feet("cellos_pizz", 4, 12, 0.44)
    off("violas_pizz", 4, 12, 0.38)
    feet("bassoon_short", 8, 12, 0.34)

    # 12-19: the guard
    feet("bassoon_short", 12, 20, 0.36)
    off("violas_pizz", 12, 20, 0.36)
    feet("basses_pizz", 12, 20, 0.4)
    hold("horn", 12, "bb3 c4 | c4 | bb3 c4 | c4 | bb3 c4 | c4 | c4 | bb3", "ppp", "p")
    p("clarinet", "r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:2 p (bb4:.5 a4 > g4:.5) r:.5", 12, level=0.24)
    s.beat("snare_tap", "o..oo.oo", 12, 7, level=0.12)

    # 20-27: the first of the three
    feet("piano", 20, 28, 0.46)
    off("piano", 20, 28, 0.36)
    feet("basses_pizz", 20, 28, 0.42)
    strings(20, "ab", ("violas", "cellos"))
    strings(24, "b", ("violins",))
    s.beat("snare_tap", "o..oo.oo", 20, 8, level=0.12)
    s.beat("tambourine", "..o...o.", 20, 8, level=0.12)

    # 28-35: all three
    feet("piano", 28, 35, 0.5, "mp")
    off("piano", 28, 35, 0.4, "mp")
    feet("basses_pizz", 28, 35, 0.48, "mp")
    strings(28, "cd", ("violins", "violas", "cellos"), "pp", "mf")
    hold("horn", 28, "bb3 c4 | c4 | bb3 c4 | c4 | bb3 c4 | c4 | c4 | bb3", "pp", "mp")
    hold("trombone", 28, "g2 d3 | c3 | g2 c3 | d3 | g2 d3 | c3 | c3 d3 | g2", "pp", "p", 0.34)
    p("trumpet", "r:3 p d4:.5. d4. | g4:.7. r:3.3", 27, level=0.2)
    p(
        "timpani",
        "p g2:1 r d2 r | c3 r c3 r | g2 r c3 r | d2 r d2:.5 d2 d2:1 | g2:1 r d2 r | c3 r c3 r | c3 r d2 r | g2 r:3",
        28,
        level=0.26,
    )
    p("piano", "mp [g2 d3 g3 bb3]!:3 r:1", 35, level=0.48)
    s.beat("snare_tap", "x..oo.oo", 28, 7, level=0.14)
    s.beat("tambourine", "..o...o.", 28, 7, level=0.14)
    s.beat("crash", "x.......", 28, 1, level=0.11)

    # 36-39: dust again
    s.beat("snare_tap", "o..oo.o.", 36, 3, level=0.08)
    p("timpani", "p g2:1 d2 g2 d2 | g2 d2 g2 d2 | > d2 r d2 r | pp g2 r:3", 36, level=0.18)
    p("bassoon_short", "p g2:1. d3. g2. d3. | g2. d3. g2. d3. | > d3. a2. d3. r | pp g2. r:3", 36, level=0.32)

    s.trim |= {"violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trombone": -4, "trumpet": -5, "bassoon_short": -7, "clarinet": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.15), (11, 1.1), (12, 1), (19, 0.95), (20, 0.8), (27, 0.76), (28, 0.6), (35, 0.6), (36, 1), (39, 1)])  # fmt: skip
