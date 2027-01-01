"""Hava Nagila: a ring that forms little by little. Somebody hums, two hold hands, and by the third line the whole room turns. The pulse never moves: what hurries is the
band, that gives one chord for each half bar, then one for each beat, then two. Before the wild part everybody stops and stamps, as in the dance.

Who plays, and why. Clarinet: it is the voice of the bands of these weddings; it opens the song and answers when the tune waits. Piano and guitar: bass and chord, in
place of the accordion and the cimbalom, of which there is no free sound good enough. Plucked strings and double basses: the feet. Violins with the bow: the other voice
of those bands, kept for the second turn. Bassoon: the low line, with humour. Tambourine, drum and timpani: only when there is dancing."""

from bt.band import legato

HALL = 1.6
LOUDNESS = -20.5
ROUND = (53, 4)
WHY = "It is danced in a ring, and a ring has no end. The two bars after the last note are for the last time only."
CODA = "ours"

V = {  # low, its other foot, chord
    "Am": ("a2", "e2", "[a3 c4 e4]"),
    "Dm": ("d3", "a2", "[a3 d4 f4]"),
    "E": ("e2", "b2", "[g#3 b3 e4]"),
    "E7": ("e2", "b2", "[g#3 b3 d4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = [x.split() for x in piece.chords.split("|")]
    halves = [(x[0], x[-1]) for x in song]

    def high(c):
        """The violins have nothing below A"""
        return c.replace("[g#3 ", "[")

    def feet(inst, a, b, level, dyn="p"):
        low = "basses" in inst
        fix = (lambda n: n.replace("d3", "d2")) if low else (lambda n: n)
        p(inst, f"{dyn} " + bars(f"{fix(V[x][0])}:1. {'r' if x == y and low else 'r'} {fix(V[y][0] if x != y else V[x][1])}:1. r" for x, y in halves[a:b]), a, level=level)  # fmt: skip

    def chords(inst, a, b, level, quick, dyn="p"):
        beat = {1: "r:1 {0}:.5. r", 2: "r:.5 {0}. r {0}."}[quick]
        f = high if inst.startswith("violins") else str
        p(inst, f"{dyn} " + bars(" ".join(beat.format(f(V[c][2])) for c in h) for h in halves[a:b]), a, level=level)  # fmt: skip

    # 0-3: somebody hums
    p("clarinet", "p < (e4:1 a4 c5:2 | > d5:1 c5 a4:2 | < c5:1 b4 a4:2 | > g#4:1 f4 e4:1.6) r:.4", 0)  # fmt: skip
    p("piano", "p " + bars(f"[{V[x][0]} {V[x][2][1:-1]}]!:4" for x, _ in halves[:4]), 0, level=0.42)

    # 4-11: two hold hands
    p("piano", "p " + bars(f"{V[x][0]}:1 r {V[x][2]}:1 r" for x, _ in halves[4:12]), 4, level=0.46)
    feet("basses_pizz", 4, 12, 0.36)
    p(
        "cellos",
        legato("ppp < e3:4~ | pp e3~ | > e3~ | e3:3.6 r:.4 | ppp < e3:4~ | pp e3~ | > e3~ | e3:3.6 r:.4"),
        4,
    )

    # 12-19: four
    feet("piano", 12, 20, 0.48)
    chords("piano", 12, 20, 0.4, 1)
    feet("basses_pizz", 12, 20, 0.42)
    chords("violas_pizz", 12, 20, 0.38, 1)
    p("bassoon", "p < e3:1. r b2:.5. c3. d3. r | d3:1. r a2:.5. b2. c3. r | d3:1. r f3:.5. e3. d3. r | e3:1. r b2:.5. g#2. e2. r | e3:1. r b2:.5. c3. d3. r | d3:1. r a2:.5. b2. c3. r | d3:1. r f3:.5. e3. d3. r | > e3:1. r e2:1. r", 12, level=0.44)  # fmt: skip

    # 20-27: the room wakes up
    p("violas_tremolo", "ppp < [a3 e4]:4 | p [a3 e4]:3.5 r:.5", 20)
    p("cellos_pizz", "p a2:1 r:3 | mp a2:1 r a2 r", 20, level=0.44)
    for a, b, c in ((22, 24, "p"), (24, 28, "mp")):
        feet("piano", a, b, 0.48, c)
        chords("piano", a, b, 0.36, 2, c)
        chords("violas_pizz", a, b, 0.38, 2, c)
    feet("basses_pizz", 22, 28, 0.44)
    feet("cellos_pizz", 22, 28, 0.42)
    s.beat("tambourine", "..o.", 22, 5, level=0.2)
    p("clarinet", "r:2 p > (e5:1 c5:.9) r:.1", 27)

    # 28-35: the ring turns
    feet("piano", 28, 36, 0.5)
    chords("guitar", 28, 36, 0.44, 2)
    feet("basses_pizz", 28, 36, 0.44)
    chords("violas_pizz", 28, 36, 0.38, 1)
    p(
        "violins",
        legato("pp b4:4~ | pp b4 | > c5 | b4:4 | pp b4:4 | pp e5~ | > e5 | b4:3.6 r:.4"),
        28,
    )
    p("cellos", legato("pp g#3:4~ | pp g#3 | > a3 | g#3:4 | pp g#3:4~ | pp g#3 | > a3 | g#3:3.6 r:.4"), 28)  # fmt: skip
    s.beat("tambourine", "..o.", 28, 16, level=0.2)

    # 36-43: and somebody sings along, lower
    feet("piano", 36, 44, 0.5)
    chords("guitar", 36, 44, 0.44, 2)
    chords("violas_pizz", 36, 44, 0.38, 2)
    feet("basses_pizz", 36, 44, 0.46)
    p("bassoon", legato("pp < b2:2 g#2 | a2:2 f2 | > d3:2 a2 | b2:4 | pp < b2:2 g#2 | a2:2 f2 | > d3:2 a2 | b2:3.6 r:.4"), 36)  # fmt: skip
    p("violins", legato("pp b4:4 | pp a4~ | > a4 | b4:4 | pp b4:4 | pp a4 | < d5 | p > b4:3.6 r:.4"), 36)  # fmt: skip
    p("violas", legato("pp e4:4 | pp d4~ | > d4 | e4:4 | pp e4:4 | pp d4~ | < d4 | p > e4:3.6 r:.4"), 36)  # fmt: skip

    # 44-45: everybody stops, and stamps
    for inst, n in (("cellos_pizz", "a2"), ("basses_pizz", "a1"), ("piano", "[a1 a2]"), ("timpani", "a2")):
        p(inst, f"mp {n}:1. r:3 | {n}:1. {n}:1. {n}:1. {n}:1.", 44, level=0.46)
    p("violas_tremolo", "ppp < [a3 e4]:4 | mp [a3 e4]:3.5 r:.5", 44)
    s.beat("bass_drum", "x... | xxxx", 44, 2, level=0.2)

    # 46-52: the wild part
    feet("piano", 46, 51, 0.52, "mp")
    chords("guitar", 46, 51, 0.46, 2, "mp")
    chords("violins_short", 46, 51, 0.42, 2, "mp")
    chords("violas_short", 46, 51, 0.44, 2, "mp")
    feet("cellos_short", 46, 51, 0.48, "mp")
    feet("basses_short", 46, 51, 0.46, "mp")
    feet("bassoon_short", 46, 51, 0.44, "mp")
    p("horn", legato("pp < e4:4~ | > e4 | p < d4~ | > d4 | < e4:3.6 r:.4"), 46)
    s.beat("tambourine", "oxox", 46, 5, level=0.26)
    s.beat("bass_drum", "x.x.", 46, 5, level=0.2)
    s.beat("crash", "x...", 46, 1, level=0.12)
    for inst, e, a in (("piano", "[e2 b2]", "[a1 a2]"), ("cellos_short", "e2", "a2"), ("basses_short", "e2", "a1"), ("violas_short", "[g#3 d4]", "[a3 c4 e4]"), ("violins_short", "[b3 d4]", "[c4 e4]")):  # fmt: skip
        p(inst, f"mf {e}:.5. r {e}. r {a}:.5. r {a}. r", 51, level=0.5)
    feet("piano", 52, 53, 0.48)
    chords("guitar", 52, 53, 0.44, 2)
    chords("violas_short", 52, 53, 0.4, 2)
    feet("basses_pizz", 52, 53, 0.44)
    p("violins", "pp < (a4:.5 b4 c5 b4 a4 c5 b4 a4:.4) r:.1", 52)

    # 53-54: hey!
    p("violins", "r:2 mf < (e5:.25 f5 g#5 a5 b5 a5 g#5 b5 | a5:.9) r:3.1", 53, level=0.5)
    for inst, e, a in (("violas_short", "[g#3 d4]", "[a3 c4 e4]"), ("violins_short", "[b3 d4]", "[c4 e4 a4]"), ("cellos_short", "e2", "a2"), ("basses_short", "e2", "a1"), ("bassoon_short", "e3", "a2"), ("guitar", "[e3 g#3 b3 d4]", "[a2 e3 a3 c4 e4]"), ("piano", "[e2 g#3 b3 d4]", "[a1 a2 a3 c4 e4]")):  # fmt: skip
        p(inst, f"mf {e}:1. {e}:1. r:2 | {a}:1. r:3", 53, level=0.54)
    p("timpani", "mf e2:1 e2:1 r:2 | a2:1 r:3", 53, level=0.46)
    s.beat("crash", ".... | x...", 53, 2, level=0.14)
    s.beat("tambourine", "xx.. | x...", 53, 2, level=0.28)

    s.trim |= {"violins": -6, "violins_short": -6, "violas": -1, "cellos": -1, "bassoon": -4, "bassoon_short": -10, "clarinet": -5, "horn": -5, "timpani": -3, "basses_pizz": -4, "guitar": -10, "violas_tremolo": -3}  # fmt: skip
    s.dynamics(
        [
            (0, 1.1),
            (19, 1.1),
            (20, 1),
            (23, 0.95),
            (24, 0.65),
            (27, 0.65),
            (28, 0.85),
            (44, 0.8),
            (45, 0.7),
            (46, 0.55),
            (54, 0.55),
        ]
    )
