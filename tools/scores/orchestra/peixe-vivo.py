"""Peixe vivo: how can the fish live out of the cold water? A guitar on a step in Minas Gerais, with the street still warm. First one sings, then the neighbours bring
what they have; the second time somebody is sad in the middle, without stopping, as those songs do; and the last one is danced, but softly, for there are children asleep.

Who plays, and why. Guitar: the violão, with which the song goes everywhere in Brazil. Plucked double basses: its seventh string, that walks below. Shaker and, later, a
tambourine: the ganzá and the pandeiro, played with the fingertips. Marimba with few notes: drops of water. Clarinet: it is the other voice of the choro. Cellos,
violas and violins: the serenades of Diamantina, sung from the balconies to the street. Piano: the last time, for dancing."""

from bt.band import legato

HALL = 1.7
LOUDNESS = -20.5
ROUND = (40, 4)
WHY = "It is a round song of question and answer, sung again and again. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Gm": ("g2", "d3", "[f3 bb3 d4]"),
    "F/A": ("a2", "c3", "[f3 a3 c4]"),
    "C7": ("c3", "g2", "[e3 bb3 c4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "Dm": ("d3", "a2", "[f3 a3 c4]"),
    "Bb": ("bb2", "f2", "[f3 bb3 d4]"),
    "C9": ("g2", "c3", "[e3 bb3 d4]"),
}
LINE = "Gm F/A C7 F Gm Dm C7 F Bb F/A C9 F".split()


def write(s, _):
    p = s.play
    bars = " | ".join

    def guitar(at, what, level, dyn="p"):
        cut = lambda c: V[c][2].replace("f3 ", "", 1) if c == "F" else V[c][2]  # noqa: E731
        low = {"f2": "f3", "g2": "g2"}
        p("guitar", f"{dyn} " + bars("{0}:.5 {2}:.25 {2}:.5 {2}:.25 {1}:.5".format(low.get(V[c][0], V[c][0]), low.get(V[c][1], V[c][1]), cut(c)) for c in what), at, level=level)  # fmt: skip

    def seventh(at, what, level, dyn="p"):
        d = {"d3": "d2", "c3": "c3"}
        p("basses_pizz", f"{dyn} " + bars("{}:1.5 {}:.5".format(*[d.get(x, x) for x in V[c][:2]]) for c in what), at, level=level)  # fmt: skip

    # 0-3: a step, and a warm street
    guitar(0, ["F", "Bb", "F"], 0.5)
    p("guitar", "p c3:.5 [e3 bb3 c4]:.25 [e3 bb3 c4]:.25 c3:1", 3, level=0.5)
    p("marimba", "r:1.5 p c5:.25 a4 | r:2 | r:1 p f4:.25 a4 c5:.5 | r:2", 0, level=0.3)

    # 4-15: one sings
    guitar(4, LINE, 0.5)
    p("marimba", "r:2 | r | r | r | r | r | r | r | r | r | r | r:1 p c5:.25 a4 f4:.5", 4, level=0.28)
    p(
        "cellos",
        legato("ppp < d3:2 | c3 | > bb2 | a2:1.7 r:.3 | ppp < bb2:2 | pp c3 | > bb2:1 e3 | f3:1.5 r:.5"),
        8,
    )
    s.beat("shaker", "x.xx x.xx", 8, 8, level=0.3)

    # 16-27: the neighbours
    guitar(16, LINE, 0.46)
    seventh(16, LINE, 0.44)
    p("violas", legato("ppp < bb3:2 | c4 | > bb3 | a3:1.7 r:.3 | ppp < d4:2 | c4 | > bb3 | a3:1.7 r:.3 | ppp < f3:2~ | f3 | > e3 | f3:1.7 r:.3"), 16)  # fmt: skip
    p("cellos", legato("ppp < g3:2 | f3 | > e3 | f3:1.7 r:.3 | ppp < bb2:2 | a2 | > g2 | a2:1.7 r:.3 | ppp < d3:2 | c3 | > bb2 | a2:1.7 r:.3"), 16)  # fmt: skip
    p("clarinet", "r:2 | r | r | r:1 pp < (f4:.5 a4 | > bb4:1.6) r:.4 | r:2 | r | r:1 pp < (c5:.5 a4 | > d5:1.6) r:.4 | r:2 | r | r", 16)  # fmt: skip
    s.beat("shaker", "x.xx x.xx", 16, 12, level=0.3)

    # 28-39: danced, but softly
    guitar(28, LINE, 0.44, "mp")
    seventh(28, LINE, 0.46, "mp")
    p(
        "piano",
        "mp "
        + bars(
            "r:.25 {0}:.25. r:.25 {0}:.25. r:.5 {0}:.25. r:.25".format(
                V[c][2].replace("[e3 ", "[").replace("[f3 ", "[")
            )
            for c in LINE
        ),
        28,
        level=0.4,
    )
    p("violins", legato("pp < f4:2~ | f4 | p > e4 | c4:1.7 r:.3 | pp < d4:2 | p f4 | > g4 | a4:1.7 r:.3 | pp < bb4:2 | p a4 | > g4 | f4:1.7 r:.3"), 28)  # fmt: skip
    p("violas", legato("pp < bb3:2 | c4~ | p > c4 | a3:1.7 r:.3 | pp < bb3:2 | p a3 | > bb3 | c4:1.7 r:.3 | pp < d4:2 | p c4 | > bb3 | a3:1.7 r:.3"), 28)  # fmt: skip
    p("cellos", legato("pp < d3:2 | c3 | p > g3 | f3:1.7 r:.3 | pp < g3:2 | p f3 | > e3 | f3:1.7 r:.3 | pp < f3:2~ | p f3 | > e3 | f3:1.7 r:.3"), 28)  # fmt: skip
    p("marimba", "r:2 | r | r | r:1 p c5:.25 a4 f4:.5 | r:2 | r | r | r:1 p f4:.25 a4 c5:.5 | r:2 | r | r | r", 28, level=0.3)  # fmt: skip
    s.beat("shaker", "x.xx x.xx", 28, 12, level=0.34)
    s.beat("tambourine", "...o ..o.", 28, 12, level=0.18)

    # 40-43: the lights go out
    guitar(40, ["Bb", "F/A"], 0.46)
    p("guitar", "p > c3:.5 [e3 bb3 d4]:.5 c3:1 | pp [f3 a3 c4]!:2", 42, level=0.44)
    p("basses_pizz", "p bb2:2 | a2:2 | c3:2 | f2:2", 40, level=0.4)
    p("cellos", legato("ppp < f3:2~ | f3 | > e3 | f3:1.5 r:.5"), 40)
    p("marimba", "r:1 p f4:.25 bb4 d5:.5 | r:2 | r | r:.5 pp c5:.25 a4 f4:1", 40, level=0.3)

    s.trim |= {"violins": -5, "violas": 1, "cellos": 2, "clarinet": -4, "basses_pizz": -4, "guitar": -8, "marimba": -2, "piano": -3}  # fmt: skip
    s.dynamics([(0, 1), (4, 0.9), (15, 0.9), (16, 0.76), (27, 0.74), (28, 0.6), (39, 0.58), (40, 0.9), (43, 0.95)])  # fmt: skip
