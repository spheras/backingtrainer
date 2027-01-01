"""La Marseillaise: it was written in one night, and begins as it was written: softly, so as not to wake the house. A company comes in along the street. In the minor
bars, where the words are afraid, the march stops and only a tremor is left; out of it comes the call to arms, and the whole orchestra, for ten bars and no more.

Who plays, and why. Plucked strings and a far snare drum: the company, still at the end of the street. Violins, violas and cellos with the bow: the song itself, as it is
sung today. Bassoon: the bass that walks. Tremolo and a roll of timpani: fear. Horns, trumpets, trombones, timpani and cymbal: the call, for which they were made, and
kept under the flute."""

from bt.band import legato

HALL = 2.0
LOUDNESS = -21
ROUND = (30, 2)
WHY = "It has seven verses, each of them with its refrain. The two bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "G7": ("g2", "f2", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = [x.split() for x in piece.chords.split("|")]
    song = [[c for c in x for _ in range(4 // len(x))] for x in song]  # a chord for each beat

    def march(inst, a, b, level, dyn="p"):
        """Four steps: low, other foot"""
        deep = {"d3": "d2", "e3": "e2"} if "basses" in inst else {}
        out = []
        for w in song[a:b]:
            n = [V[c][0] if k % 2 == 0 or c != w[k - 1] else V[c][1] for k, c in enumerate(w)]
            out.append(" ".join(f"{deep.get(x, x)}:1." for x in n))
        p(inst, f"{dyn} " + bars(out), a, level=level)

    def after(inst, a, b, level, dyn="p"):
        cut = (lambda c: "[" + c.split(" ", 1)[1]) if "violins" in inst else str
        fix = lambda c: cut(V[c][2]) if c != "Am" or "violins" not in inst else "[c4 e4]"  # noqa: E731
        p(
            inst,
            f"{dyn} " + bars(" ".join(f"r:.5 {fix(c)}:.5." for c in w) for w in song[a:b]),
            a,
            level=level,
        )

    # 0-1: the end of the street
    s.beat("snare_tap", "o.oo o.o. o.oo oooo", 0, 2, level=0.2)
    p("cellos_pizz", "p g2:1. d3. g2. d3. | d3:1. a2. d3. r", 0, level=0.42)
    p("horn", "r:2 ppp < (d4:1 g3 | > d4:1.8) r:2.2", 0)

    # 2-9: in a low voice
    march("cellos_pizz", 2, 10, 0.44)
    march("basses_pizz", 2, 10, 0.38)
    after("violas_pizz", 2, 10, 0.34)
    p("violins", legato("ppp < d4:2 f#4 | pp g4:4~ | > g4:3 f#4:1 | d4:3.6 r:.4 | ppp < g4:4~ | pp g4:1 f#4:3~ | > f#4:4 | g4:3.6 r:.4"), 2)  # fmt: skip
    p("cellos", legato("ppp < g2:2 d3 | pp g2:4 | > c3:3 d3:1 | g2:3.6 r:.4 | ppp < b2:4 | pp g2:1 d3:3 | > f#2:4 | g2:3.6 r:.4"), 2)  # fmt: skip
    s.beat("snare_tap", "o.oo o.o.", 2, 8, level=0.14)

    # 10-15: they come closer
    march("bassoon", 10, 16, 0.42)
    march("basses_pizz", 10, 16, 0.42)
    after("violas_pizz", 10, 16, 0.38)
    p("violins", legato("pp < b4:4 | g4 | > f#4~ | f#4:1 g4 d4:1.7 r:.3 | pp < e4:4 | p > f#4:3.6 r:.4"), 10)
    p("violas", legato("pp < d4:4 | b3 | > c4~ | c4:1 b3~ b3:1.7 r:.3 | pp < c4:4 | p > a3:3.6 r:.4"), 10)
    p("cellos", legato("pp < g3:4 | d3 | > a2 | d3:1 g2 f2:1.7 r:.3 | pp < e3:4 | p > d3:3.6 r:.4"), 10)
    p("horn", legato("ppp < d4:4 | pp > b3:3.6 r:.4"), 10)
    s.beat("snare_tap", "o.oo o.oo", 10, 6, level=0.18)

    # 16-19: fear
    p("violas_tremolo", "ppp < [bb3 d4]:4 | pp [a3 d4]:4 | < [bb3 d4]:4 | p [bb3 d4]:1 [a3 d4]:2.7 r:.3", 16)
    p("cellos_tremolo", "ppp < g2:4 | pp f#2:4 | < g2:4 | p g2:1 d3:2.7 r:.3", 16)
    p("basses_pizz", "p g2:1 r:3 | f#2:1 r:3 | g2:1 r:3 | g2:1 d2 r:2", 16, level=0.4)
    p("timpani_roll", "ppp < d2:3.9 r:.1", 19)
    p("bassoon", legato("ppp < bb2:4 | pp > a2:3.6 r:.4 | ppp < bb2:4~ | pp > bb2:1 a2:2.6 r:.4"), 16)

    # 20-29: to arms
    march("cellos_short", 20, 30, 0.5, "mp")
    march("basses_short", 20, 30, 0.46, "mp")
    march("bassoon_short", 20, 30, 0.44, "mp")
    after("violas_short", 20, 30, 0.44, "mp")
    march("piano", 20, 30, 0.44, "mp")
    after("piano", 20, 30, 0.38, "mp")
    p("violins", legato("p < b4:4 | mp c5 | b4 | > f#4:3.6 r:.4 | p < b4:4 | mp d5:3.6 r:.4 | p < g4:4 | mp c5 | > b4:3 f#4:1 | b4:3.6 r:.4"), 20)  # fmt: skip
    p("violas", legato("p < d4:4 | mp f#4 | d4~ | > d4:3.6 r:.4 | p < d4:4 | mp g4:3.6 r:.4 | p < e4:4~ | mp e4 | > d4:3 c4:1 | d4:3.6 r:.4"), 20)  # fmt: skip
    p("horn", legato("p < d4:4 | c4 | b3 | > a3:3.6 r:.4 | p < b3:4 | d4:3.6 r:.4 | p < c4:4~ | c4 | > d4:3 c4:1 | b3:3.6 r:.4"), 20)  # fmt: skip
    p("trombone", legato("pp < g3:4 | p f#3 | g3 | > d3:3.6 r:.4 | pp < g3:4~ | p g3:3.6 r:.4 | pp < e3:4 | p a3 | > g3:3 f#3:1 | g3:3.6 r:.4"), 20)  # fmt: skip
    p("trumpet", "r:1 p d4:.75. d4:.25. g4:1. r | r:1 p d4:.75. d4:.25. b4:1. r", 24, level=0.4)
    p("timpani", "mp " + bars(["g2:1 r d2 r", "d2:1 r d2 r", "g2:1 r d2 r", "d2:1 r d2 d2", "g2:1 r g2 r", "g2:1 r g2 r", "c3:1 r g2 r", "a2:1 r a2 r", "d2:1 r d2 d2", "g2:1 r:3"]), 20, level=0.4)  # fmt: skip
    s.beat("snare", "x.oo x.oo", 20, 9, level=0.4)
    s.beat("crash", "x...", 20, 1, level=0.14)
    s.beat("crash", "x...", 26, 1, level=0.12)

    # 30-31: and the door of the house opens
    for inst, one, two in (("piano", "[d2 d3 f#3 a3 c4]", "[g1 g2 g3 b3 d4]"), ("violins_short", "[a3 c4 f#4]", "[b3 d4 g4]"), ("violas_short", "[f#3 c4]", "[g3 b3 d4]"), ("cellos_short", "d3", "g2"), ("basses_short", "d2", "g1"), ("bassoon_short", "d3", "g2"), ("trumpet", "f#4", "g4"), ("trombone_short", "[a2 f#3]", "[g2 d3]")):  # fmt: skip
        p(inst, f"mf {two}:.75. {two}:.25. {two}:1. {one}:1. {one}:1. | {two}:1. r:3", 30, level=0.5)
    p("timpani", "mf g2:1 g2 d2 d2 | g2:1 r:3", 30, level=0.46)
    s.beat("snare", "x.oo x.x. | x... ....", 30, 2, level=0.4)
    s.beat("crash", ".... | x...", 30, 2, level=0.14)

    s.trim |= {"violas_pizz": -1, "cellos_pizz": -5, "trumpet_short": -16, "violins": -5, "violins_short": -7, "violas": -3, "cellos": -2, "bassoon": -5, "bassoon_short": -9, "horn": -5, "trumpet": -12, "trombone": -3, "trombone_short": -12, "timpani": -3, "basses_pizz": -8, "snare": 6}  # fmt: skip
    s.dynamics(
        [(0, 0.95), (9, 0.95), (10, 1), (15.9, 1), (16, 1.6), (19.9, 1.6), (20, 0.52), (29, 0.5), (31, 0.46)]
    )
