"""Daughter of Zion: Handel wrote it for people who go out to meet somebody who has won, and it begins with a few, then come the young, then everybody, always with the same tune. So does this one, with the instruments that he had at hand.

Who plays, and why. Harpsichord, cellos and bassoon: the bass that in his music never stands still. Horns, which he gave it to: the first who go out. Oboe and plucked strings: the young ones.
Violins, violas and double basses: the whole city. Trumpet and timpani: the one they were waiting for. Snare drum, very soft: his march."""

from bt.band import legato

HALL = 2.1
LOUDNESS = -20
ROUND = (52, 4)
WHY = "Handel himself has it sung three times in a row, each time by more people. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "b2", "[g3 b3 d4]"),
    "C": ("c3", "e3", "[g3 c4 e4]"),
    "D": ("d3", "f#3", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "A7": ("a2", "c#3", "[g3 a3 c#4]"),
    "Em": ("e3", "g3", "[g3 b3 e4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    length = round(piece.bar)
    jig = piece.meter[0] == 6
    size = 6 if jig else length
    song = []
    for x in piece.chords.split("|"):
        x = x.split()
        song.append([x[i * len(x) // size] for i in range(size)])

    def low(n):
        return {"d3": "d2", "e3": "e2", "eb3": "eb2", "f#3": "f#2", "f3": "f2", "g3": "g2"}.get(n, n)

    def feet(inst, a, b, level, dyn="p"):
        """The bass of each bar, and in a bar of four also the other one"""
        f = low if "basses" in inst or "tuba" in inst else str

        def bar(h):
            if jig:
                return f"{f(V[h[0]][0])}:1. r:.5 {f(V[h[3]][0] if h[3] != h[0] else V[h[3]][1])}:1. r:.5"
            if size == 3:
                return f"{f(V[h[0]][0])}:1. r:2"
            if size == 2:
                return f"{f(V[h[0]][0])}:.5. r {f(V[h[1]][0] if h[1] != h[0] else V[h[1]][1])}. r"
            return f"{f(V[h[0]][0])}:1. r {f(V[h[2]][0] if h[2] != h[0] else V[h[2]][1])}:1. r"

        p(inst, f"{dyn} " + bars(bar(h) for h in song[a:b]), a, level=level)

    def off(inst, a, b, level, dyn="p"):
        """The chord, where the bass is not"""

        def c(k):
            x = V[k][2]
            return "[" + " ".join(x[1:-1].split()[1:]) + "]" if "violins" in inst else x

        def bar(h):
            if jig:
                return f"r:1 {c(h[1])}:.5. r:1 {c(h[4])}:.5."
            if size == 3:
                return f"r:1 {c(h[1])}:.5. r {c(h[2])}. r"
            if size == 2:
                return f"r:.5 {c(h[0])}:.5. r {c(h[1])}."
            return f"r:1 {c(h[1])}:.5. r r:1 {c(h[3])}:.5. r"

        p(inst, f"{dyn} " + bars(bar(h) for h in song[a:b]), a, level=level)

    def wave(inst, a, b, level, dyn="p"):
        """The chord, one note after another, up and down, in quavers"""

        def bar(h):
            x = [V[k][2][1:-1].split() for k in h]
            if size in (2, 4):
                half = h[:: max(1, size // 2)]
                return (
                    " ".join(f"{V[k][0]}:.5 " + " ".join(V[k][2][1:-1].split()) for k in half)
                    if size == 4
                    else (f"{V[h[0]][0]}:.5 {x[0][0]} {x[1][1]} {x[1][2]}")
                )
            if jig:
                x = [x[0], x[1], x[2], x[3], x[4]]
                return f"{V[h[0]][0]}:.5 {x[0][0]} {x[1][1]} {x[3][2]} {x[4][1]} {x[4][0]}"
            return f"{V[h[0]][0]}:.5 {x[0][0]} {x[1][1]} {x[1][2]} {x[2][1]} {x[2][0]}"

        p(inst, f"{dyn} " + bars(bar(h) for h in song[a:b]), a, level=level)

    def hold(inst, a, text, soft="ppp", loud="pp", level=None):
        """A long note for each bar; it grows and goes, and breathes every four"""
        notes = [x.strip() for x in text.split("|")]
        out = []
        for i, x in enumerate(notes):
            after = notes[i + 1] if i % 4 < 3 and i + 1 < len(notes) else ""
            last = i % 4 == 3 or i + 1 == len(notes)
            parts = [y.partition(":") for y in x.split()]
            parts = [[y[0], float(y[2] or length / len(x.split()))] for y in parts]
            if last:
                parts[-1][1] -= 0.4
            x = " ".join(f"{name}:{much:g}" for name, much in parts) + (
                "~" if x == after and len(parts) == 1 else ""
            )
            out.append([f"{soft} < ", "", f"{loud} ", "> "][i % 4] + x + (" r:.4" if last else ""))
        p(inst, legato(bars(out)), a, **({"level": level} if level else {}))

    low_a = "g2 | b2 | d3 | d3 | g2 | b2 | a2 d3 | g2"
    mid_a = "b3 | b3 | a3 | a3 | b3 | b3 | c4 a3 | g3"
    top_a = "g4 | g4 | f#4 | f#4 | g4 | d4 | e4 c4 | b3"
    mid_b = "b3 | a3 b3 | g3 a3 | a3 | g3 | c#4 | d4 c#4 | d4"
    top_b = "d4 | f#4 d4 | e4 c4 | d4 | b3 | e4 | f#4 e4 | f#4"

    def bass(a, b, level, dyn="p"):
        """Four notes in each bar, as he would have written it"""

        def bar(h):
            x, y = V[h[0]], V[h[2]]
            return f"{x[0]}:1. {x[1]}. {y[0]}. {y[1]}."

        for inst, more in (("harpsichord", 0.42), ("cellos_short", level), ("bassoon_short", level * 0.8)):
            p(inst, f"{dyn} " + bars(bar(h) for h in song[a:b]), a, level=more)

    # 0-3: they are heard from the walls
    p("horn", legato("pp < [b3 d4]:2 [g3 b3]:1.5 [a3 c4]:.5 | p [b3 d4]:2 > [g3 b3]:1.6") + " r:.4 | " + legato("pp < [b3 d4]:2 [g3 b3]:1.5 [a3 c4]:.5 | p > [a3 d4]:2.6") + " r:1.4", 0, level=0.36)  # fmt: skip
    p("timpani", "r:4 | r:4 | r:4 | r:2 p d2:.5 d2 d2:1", 0, level=0.18)

    # 4-11: the first who go out
    bass(4, 12, 0.36)
    off("harpsichord", 4, 12, 0.34)
    hold("horn", 4, "b3 | b3 | a3 | a3 | b3 | b3 | c4 a3 | b3", level=0.36)

    # 12-19: the young ones
    feet("cellos_pizz", 12, 20, 0.42)
    off("violas_pizz", 12, 20, 0.38)
    hold("violins", 12, top_b)
    p("oboe", "r:4 | r:4 | r:4 | r:1 p (a4:.5 b4 a4 g4 > f#4:.6) r:.4", 12, level=0.22)

    # 20-35: more at each corner
    bass(20, 36, 0.34)
    off("harpsichord", 20, 36, 0.32)
    hold("violas", 20, mid_a)
    hold("violins", 28, top_a)
    hold("violas", 28, mid_a)
    feet("basses_pizz", 28, 36, 0.38)
    s.beat("snare_tap", "o...o.oo", 28, 8, level=0.08)

    # 36-43: the women, from the balconies
    off("violas_pizz", 36, 44, 0.36)
    feet("cellos_pizz", 36, 44, 0.42)
    hold("violins", 36, top_b)
    hold("violas", 36, mid_b)
    feet("basses_pizz", 36, 44, 0.38)

    # 44-51: the whole city
    bass(44, 51, 0.38, "mp")
    off("piano", 44, 51, 0.36, "mp")
    feet("piano", 44, 51, 0.46, "mp")
    feet("basses_pizz", 44, 51, 0.46, "mp")
    hold("violins", 44, top_a, "pp", "mf")
    hold("violas", 44, mid_a, "pp", "mf")
    hold("cellos", 44, low_a, "pp", "mf")
    hold("horn", 44, "b3 | b3 | a3 | a3 | b3 | b3 | c4 a3 | b3", "pp", "mp")
    p("trumpet", "r:4 | r:4 | r:4 | r:1 p a4:.5. a4. d5:1.6 r:.4", 44, level=0.2)
    p(
        "timpani",
        "p g2:1 r:3 | g2:1 r:3 | d2:1 r:3 | d2:1 r d2:.5 d2 d2:1 | g2:1 r:3 | g2:1 r:3 | r:2 d2:1 r | g2:1 r:3",
        44,
        level=0.26,
    )
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 51, level=0.46)
    s.beat("snare_tap", "o...o.oo", 44, 7, level=0.11)

    # 52-55: the gate is shut behind them
    p("horn", legato("pp < [b3 d4]:2 [g3 b3]:1.5 [a3 c4]:.5 | p [b3 d4]:2 > [g3 b3]:1.6") + " r:.4 | r:4 | " + legato("ppp < [g3 b3]:3") + " r:1", 52, level=0.34)  # fmt: skip
    p(
        "harpsichord",
        "p [g2 d3 g3 b3]!:4 | [e3 g3 b3 e4]!:4 | > [d3 a3 c4 f#4]!:3 r:1 | pp [g2 d3 g3 b3]!:3.6 r:.4",
        52,
        level=0.38,
    )
    p("timpani", "r:4 | r:4 | r:4 | pp g2:1 r:3", 52, level=0.18)

    s.trim |= {"harpsichord": -8, "cellos_short": -3, "bassoon_short": -8, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trumpet": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1), (11, 1), (12, 1), (19, 0.95), (20, 0.95), (27, 0.9), (28, 0.84), (35, 0.8), (36, 0.88), (43, 0.82), (44, 0.6), (51, 0.6), (52, 1), (55, 1)])  # fmt: skip
