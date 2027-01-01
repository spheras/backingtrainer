"""Wellerman: men who pull a rope. In the verses somebody tells the story and the others beat time with their feet; in the chorus everybody pulls. The third verse is
told almost in the dark, over a drum, so that the last chorus brings the whole ship in.

Who plays, and why. Feet and hands: the song had nothing else. Plucked cellos and double basses: the rope. Guitar: one who knew how. Cellos, bassoon, horn and, the
last time, trombones: the men, always under the tune. Piano: the hull, low octaves in the choruses. Violins and violas: the sea, that is heard only when they sing."""

from bt.band import legato

HALL = 1.9
LOUDNESS = -20.5
ROUND = (52, 4)
WHY = "It is a work song: a verse for each pull, and the whale is not yet on board. The two bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Dm": ("d3", "a2", "[f3 a3 d4]"),
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "A7": ("a2", "a2", "[g3 c#4 e4]"),
    "Bb": ("bb2", "f2", "[f3 bb3 d4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = [x.strip() for x in piece.chords.split("|")]

    def rope(inst, a, b, level, dyn="p"):
        low = (lambda n: {"d3": "d2", "e3": "e2", "c3": "c3"}.get(n, n)) if "basses" in inst else str
        p(
            inst,
            f"{dyn} " + bars(f"{low(V[c][0])}:1. r {low(V[c][1])}:1. r" for c in song[a:b]),
            a,
            level=level,
        )

    def strum(a, b, level, dyn="p"):
        p("guitar", f"{dyn} " + bars("{0}:1 {2}:.5. {2}. {1}:1 {2}:.5. {2}.".format(*V[c]) for c in song[a:b]), a, level=level)  # fmt: skip

    def after(inst, a, b, level, dyn="p"):
        cut = (lambda c: "[" + c.split(" ", 1)[1]) if "violins" in inst else str
        p(inst, f"{dyn} " + bars("r:1 {0}:.5. r r:1 {0}:.5. r".format(cut(V[c][2])) for c in song[a:b]), a, level=level)  # fmt: skip

    def hull(a, b, level, dyn="mp"):
        out = []
        for c in song[a:b]:
            n = V[c][0]
            down = f"{n[:-1]}{int(n[-1]) - 1}"
            out.append(f"[{down} {n}]:1. {V[c][2]}:1. {n}:1. {V[c][2]}:1.")
        p("piano", f"{dyn} " + bars(out), a, level=level)

    def men(at, dyn):
        p(
            "cellos",
            legato(f"pp < bb2:4 | {dyn} c3 | bb2 | > a2 | < bb2 | {dyn} c3 | > c#3 | d3:3.6 r:.4"),
            at,
        )
        p("bassoon", legato(f"pp < f3:4~ | {dyn} f3 | g3 | > f3~ | < f3 | {dyn} a3 | > g3 | f3:3.6 r:.4"), at)

    def sea(at, dyn):
        p(
            "violins",
            legato(f"pp < f4:4~ | {dyn} f4 | g4 | > f4~ | < f4~ | {dyn} f4 | > g4 | f4:3.6 r:.4"),
            at,
        )
        p("violas", legato(f"pp < d4:4 | {dyn} c4 | d4~ | > d4~ | < d4 | {dyn} c4 | > c#4 | d4:3.6 r:.4"), at)

    # 0-3: feet
    s.beat("bass_drum", "x.x.", 0, 12, level=0.3)
    s.beat("clap", ".x.x", 2, 10, level=0.16)
    rope("cellos_pizz", 0, 4, 0.48)

    # 4-11: one tells it
    rope("cellos_pizz", 4, 12, 0.46)
    strum(4, 12, 0.42)
    p("bassoon", "r:4 | r | r | r:3 p a2:.5. a2. | d3:1. r:3", 7, level=0.38)

    # 12-19: and they pull
    hull(12, 20, 0.44, "p")
    rope("basses_pizz", 12, 20, 0.44)
    strum(12, 20, 0.38)
    men(12, "p")
    s.beat("bass_drum", "x.x.", 12, 8, level=0.26)
    s.beat("clap", ".x.x", 12, 8, level=0.16)

    # 20-27: second verse
    strum(20, 28, 0.44)
    rope("basses_pizz", 20, 28, 0.42)
    after("violas_pizz", 20, 28, 0.38)
    p(
        "bassoon",
        legato("pp < d3:4~ | d3 | > g2 | d3:3.6 r:.4 | pp < f3:4 | d3 | > e3:2 c#3 | d3:3.6 r:.4"),
        20,
    )
    s.beat("bass_drum", "x.x.", 20, 8, level=0.24)
    s.beat("tambourine", ".o.o", 20, 8, level=0.16)

    # 28-35: and they pull
    hull(28, 36, 0.48)
    rope("basses_pizz", 28, 36, 0.46, "mp")
    strum(28, 36, 0.42)
    men(28, "p")
    sea(28, "p")
    s.beat("bass_drum", "x.x.", 28, 8, level=0.28)
    s.beat("clap", ".x.x", 28, 8, level=0.18)

    # 36-43: in the dark
    s.beat("frame_drum", "x..xx...", 36, 7, level=0.26)
    p("cellos_tremolo", "ppp < d3:4 | pp d3 | > g2 | d3 | ppp < d3:4 | pp d3 | < a2 | p d3:3.6 r:.4", 36)
    rope("basses_pizz", 36, 44, 0.4)
    p("timpani_roll", "ppp < d2:3.7 r:.3", 43)
    p("violins", "r:2 pp < (a4:.5 b4 c#5 > a4:.4) r:.1", 43)

    # 44-51: the whole ship
    hull(44, 52, 0.54)
    rope("basses_short", 44, 52, 0.48, "mp")
    rope("cellos_short", 44, 52, 0.46, "mp")
    strum(44, 52, 0.44, "mp")
    after("violas_short", 44, 52, 0.42, "mp")
    after("violins_short", 44, 52, 0.38, "mp")
    men(44, "mp")
    sea(44, "mp")
    p("horn", legato("p < bb3:4 | a3 | bb3 | > a3 | < bb3 | c4 | > a3~ | a3:3.6 r:.4"), 44)
    p("trombone", legato("pp < bb2:4 | p f3 | d3~ | > d3 | < bb2 | p f3 | > a2 | d3:3.6 r:.4"), 44)
    p("timpani", "mp " + bars(f"{n}:1 r {n} r" for n in "bb2 f2 g2 d2 bb2 f2 a2 d2".split()), 44, level=0.38)
    s.beat("bass_drum", "x.x.", 44, 8, level=0.28)
    s.beat("clap", ".x.x", 44, 8, level=0.18)
    s.beat("tambourine", "oxox", 44, 8, level=0.2)
    s.beat("crash", "x...", 44, 1, level=0.12)

    # 52-53: made fast
    for inst, one, two in (("piano", "[a1 a2 g3 c#4 e4]", "[d2 d3 f3 a3 d4]"), ("guitar", "[a2 e3 g3 c#4 e4]", "[d3 a3 d4 f4]"), ("violins_short", "[a3 c#4 g4]", "[a3 d4 f4]"), ("violas_short", "[g3 c#4]", "[f3 a3 d4]"), ("cellos_short", "a2", "d3"), ("basses_short", "a1", "d2"), ("bassoon_short", "a2", "d3")):  # fmt: skip
        p(inst, f"mf {two}:1. r {one}:1. {one}:1. | {two}:1. r:3", 52, level=0.54)
    p("timpani", "mf d3:1 r a2 a2 | d3:1 r:3", 52, level=0.44)
    s.beat("bass_drum", "x.xx | x...", 52, 2, level=0.3)
    s.beat("clap", "x.xx | x...", 52, 2, level=0.2)

    s.trim |= {"cellos_tremolo": 3, "violins": -5, "violins_short": -7, "violas": -3, "cellos": -2, "bassoon": -4, "bassoon_short": -9, "horn": -5, "trombone": -2, "timpani": -3, "basses_pizz": -4, "guitar": -9}  # fmt: skip
    s.dynamics([(0, 1.2), (3, 1.2), (4, 0.9), (11, 0.9), (12, 0.66), (19, 0.68), (20, 0.85), (27, 0.85), (28, 0.52), (35.9, 0.5), (36, 1.35), (43.9, 1.35), (44, 0.46), (51, 0.44), (53, 0.5)])  # fmt: skip
