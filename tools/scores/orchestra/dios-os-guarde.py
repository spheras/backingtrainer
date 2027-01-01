"""God Rest Ye Merry, Gentlemen: it is what a boy begins to sing at the keyhole of Mr Scrooge, who picks up a ruler to chase him away. London, fog, gas lamps. The boy comes back next year.

Who plays, and why. Plucked cellos and basses: steps in the fog. Bassoon: Mr Scrooge. Harpsichord: his office, with its dust. Clarinet: the boy, at the keyhole. Trombones: the men who sing at the corner.
Violins and violas: the fog, when it lifts. Horns and piano: “tidings of comfort and joy”. Bells: the clock that strikes at night."""

from bt.patterns import patterns

HALL = 2
LOUDNESS = -20
ROUND = (44, 4)
WHY = "It is a carol of many verses, and nobody sings just two. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "B7": ("b2", "f#3", "[f#3 a3 b3]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "A": ("a2", "e3", "[e3 a3 c#4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": ("e3 | e3 | e3 | b2", "g3 | g3 | g3 | a3", "b3 | b3 | b3 | b3"),
        "b": ("d3 | g2 b2 | e3 a2 | d3", "a3 | b3 a3 | b3 g3 | a3", "f#4 | g4 d#4 | e4 | d4"),
        "c": ("g2 c3 | d3 b2 | e3 a2 | d3", "b3 c4 | a3 | b3 g3 | a3", "g4 | f#4 d#4 | e4 | d4"),
        "d": ("g2:3 e3:1 | a2 b2 | e3 | e3", "b3 | c#4 a3 | g3 | g3", "g4 | e4 d#4 | b3 | b3"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: fog
    p("bells", "p e4:4 | r:4 | r:4 | r:4", 0, level=0.13)
    p("cellos_pizz", "p e3:1. r b2. r | a2. r e3. r | e3. r b2. r | > b2. r b2. r", 0, level=0.44)

    # 4-11: at the keyhole
    feet("cellos_pizz", 4, 12, 0.44)
    off("violas_pizz", 4, 12, 0.38)
    hold("bassoon", 8, "e3 | e3 | e3 | b2", level=0.34)

    # 12-22: the office
    feet("harpsichord", 12, 23, 0.42)
    off("harpsichord", 12, 23, 0.34)
    feet("basses_pizz", 12, 23, 0.38)
    strings(12, "bcd", ("cellos",))
    p("clarinet", "r:4 | r:1 p (b4:.5 g4 > e4:1.4) r:.6", 22, level=0.22)
    p("harpsichord", "p [e3 g3 b3 e4]!:3 r:1", 23, level=0.38)

    # 24-31: the men at the corner
    hold("trombone", 24, "b3 | b3 | g3 | a3 | b3 | b3 | g3 | a3", level=0.36)
    hold("tuba", 24, "e3 | e3 | e3 | b2 | e3 | e3 | e3 | b2", level=0.3)
    feet("cellos_pizz", 24, 32, 0.42)
    off("violas_pizz", 28, 32, 0.34)

    # 32-43: comfort and joy
    feet("piano", 32, 42, 0.48, "mp")
    off("piano", 32, 42, 0.38, "mp")
    feet("basses_pizz", 32, 42, 0.46, "mp")
    strings(32, "bcd", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 36, "b3 c4 | a3 | b3 a3 | a3 | b3 | a3 | b3 | b3", "pp", "p")
    p("piano", "mp [e3 g3 b3 e4]!:3 r:1 | r:4", 42, level=0.46)
    s.beat("triangle", "..o...o.", 32, 10, level=0.11)

    # 44-47: until next year
    p("cellos_pizz", "p a2:1. r e3. r | e3. r b2. r | > b2. r b2. r | pp e3. r:3", 44, level=0.42)
    p("clarinet", "r:4 | r:1 p (b4:.5 g4 > e4:1.4) r:.6 | r:4 | r:4", 44, level=0.22)
    p("bells", "r:4 | r:4 | r:4 | pp e4:4", 44, level=0.12)

    s.trim |= {"harpsichord": -8, "bells": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trombone": -3, "tuba": -4, "bassoon": -5, "clarinet": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.15), (11, 1.1), (12, 0.92), (23, 0.9), (24, 1.4), (27, 1.4), (28, 1.15), (31, 1.1), (32, 0.64), (43, 0.64), (44, 1.1), (47, 1.1)])  # fmt: skip
