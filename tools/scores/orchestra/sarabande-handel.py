"""Sarabande: four notes and a silence, and with that he builds a cathedral. It had begun in the Indies as a dance so shameless that it was forbidden; by the time it came to Handel it wore black and walked slowly, with the weight on the second step.

Who plays, and why. Harpsichord: it is his instrument, and the whole chord falls where the foot falls. Cellos and violas: the black cloth. Bassoon: the walls. Organ: the height. Timpani: the second step, when there is a whole court behind it.
Violins and horns: the windows. Trombones and double basses: the stone."""

from bt.patterns import patterns

HALL = 2.5
LOUDNESS = -20
ROUND = (18, 2)
WHY = "Handel himself goes round it: the tune comes three times, with something new below each time. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Dm": ("d3", "a2", "[f3 a3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "A": ("a2", "e3", "[e3 a3 c#4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "Bb": ("bb2", "f3", "[f3 bb3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "d3 | a2 | f2 | c3 | g2 | f2 | bb2 | a2 | d3 | a2 | f2 | c3 | g2 | d3:4 a2:2 | d3:4 a2:2 | d3",
        "violas": "a3 | g3 | a3 | g3 | bb3 | a3 | f3 | e3 | a3 | g3 | a3 | g3 | bb3 | a3:4 g3:2 | a3:4 g3:2 | f3",
        "violins": "d4 | c#4 | c4 | e4 | d4 | c4 | d4 | c#4 | d4 | c#4 | c4 | e4 | d4 | d4:4 c#4:2 | d4:4 c#4:2 | d4",
    }

    def part(inst, a, b):
        return " | ".join(lines[inst].split(" | ")[a:b])

    def chords(inst, a, b, level, dyn="p"):
        """One step, and the one that weighs"""

        def bar(h):
            x, y = V[h[0]], V[h[2]]
            return f"[{x[0]} {x[2][1:-1]}]!:1.6 r:.4 [{y[0]} {y[2][1:-1]}]!:{3 if h[4] == h[2] else 1.7} r:{1 if h[4] == h[2] else 2.3}"

        p(inst, f"{dyn} " + bars(bar(h) for h in song[a:b]), a, level=level)

    # 0-1: a door
    p(
        "harpsichord",
        "p [d3 a3 d4 f4]!:1.6 r:.4 [d3 a3 d4 f4]!:3 r:1 | > [a2 e3 a3 c#4]!:1.6 r:.4 [a2 e3 g3 c#4]!:2.5 r:1.5",
        0,
        level=0.42,
    )
    hold("cellos", 0, "d3 | a2")

    # 2-5: four notes and a silence
    chords("harpsichord", 2, 6, 0.42)

    # 6-9: the black cloth
    chords("harpsichord", 6, 10, 0.38)
    hold("cellos", 6, part("cellos", 4, 8))
    hold("violas", 6, part("violas", 4, 8))
    feet("basses_pizz", 6, 10, 0.36)

    # 10-17: a court behind it
    chords("harpsichord", 10, 17, 0.34, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 10, part(inst, 8, 16), "pp", "mp")
    hold("bassoon", 10, part("cellos", 8, 16), "pp", "p", 0.3)
    hold("trombone", 14, part("violas", 12, 16), "pp", "p", 0.32)
    hold("horn", 10, part("violas", 8, 12), "pp", "p")
    hold("organ", 14, part("violas", 12, 16), "ppp", "p", 0.28)
    feet("basses_pizz", 10, 17, 0.42, "mp")
    p(
        "timpani",
        "p r:2 d3:1 r:3 | r:2 a2:1 r:3 | r:2 f2:1 r:3 | r:2 c3:1 r:3 | r:2 g2:1 r:3 | r:2 d3:1 r a2 r | r:2 d3:1 r a2 a2 | d3:1 r:5",
        10,
        level=0.26,
    )
    p("harpsichord", "mp [d3 a3 d4 f4]!:4.5 r:1.5", 17, level=0.38)

    # 18-21: the door again
    p(
        "harpsichord",
        "p [g2 d3 g3 bb3]!:1.6 r:.4 [g2 d3 g3 bb3]!:3 r:1 | [d3 a3 d4 f4]!:1.6 r:.4 [d3 a3 d4 f4]!:3 r:1 | > [a2 e3 a3 c#4]!:1.6 r:.4 [a2 e3 g3 c#4]!:2.5 r:1.5 | pp [d3 a3 d4 f4]!:5 r:1",
        18,
        level=0.38,
    )
    hold("cellos", 18, "g2 | d3 | a2 | d3")

    s.trim |= {"harpsichord": -8, "bassoon": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trombone": -4, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (2, 1.05), (5, 1.05), (6, 0.9), (9, 0.9), (10, 0.68), (17, 0.66), (18, 1), (21, 1)])  # fmt: skip
