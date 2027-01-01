"""Sakura: somebody looks up, and a petal falls. There is almost nobody here, because in this music what is not played counts as much. What the band says of its own is the
petal: a few notes that come down while the flute holds its own.

Who plays, and why. Harp: the song was first printed for those who learnt the koto, of which there is no free sound that is good enough; the harp, plucked and left to
ring, does its work. Piano, very low and very high: a bell of a temple far away, and the cold air. Cellos, violas and violins with fourths and fifths: the sky, that
does not move; no chord has a note out of the five of the tune. No drums, and no winds: the flute is alone, as a shakuhachi is."""

from bt.band import legato

HALL = 2.6
LOUDNESS = -22
ROUND = (30, 2)
WHY = "It is a song of a few lines, that is sung while one walks under the trees. The two bars after the last note are for the last time only."
CODA = "ours"

# The koto, by half bars
K = {"D": "d3:.5 a3 d4 a3", "A": "a2:.5 e3 a3 d4", "E": "a2:.5 e3 a3 e4", "B": "bb2:.5 f3 bb3 d4"}


def write(s, _):
    p = s.play
    bars = " | ".join

    def koto(at, halves, level=0.46, dyn="p"):
        h = [K[x] for x in halves]
        p("harp", f"{dyn} " + bars(f"{a} {b}" for a, b in zip(h[::2], h[1::2], strict=True)), at, level=level)

    def petal(at, *notes):
        """Two beats after the bar, while the flute waits"""
        for k, n in enumerate(notes):
            if n:
                p("harp", f"r:2.5 pp > {n}", at + k, level=0.36)

    FALL, LOW = "a5:.25 f5 e5 d5 bb4:.5", "e5:.25 d5 bb4 a4 e4:.5"
    WALK = "DD DB DD DE".replace(" ", "")

    # 0-1: a petal
    p("harp", "p [d3 a3 d4]!:2 r:.5 a5:.25 f5 e5 d5 bb4:.5 | a4:1 [a2 e3 a3]!:3", 0, level=0.46)
    p("piano", "pp d2:4 | r:4", 0, level=0.4)

    # 2-9: one looks up
    koto(2, "DADA")
    koto(4, WALK)
    petal(5, FALL, None, LOW)
    koto(8, WALK[:4])
    petal(9, FALL)
    p("cellos", legato("ppp < d3:4 | d3:2 bb2 | > d3:4 | d3:2 a2:1.6 r:.4"), 4)

    # 10-15: and the whole street is white
    koto(10, WALK[4:])
    petal(11, LOW)
    koto(12, "DADABBDD")
    p(
        "cellos",
        legato("ppp < d3:4 | > d3:2 a2:1.7 r:.3 | ppp < d3:2 a2 | d3 a2 | pp bb2:4 | > d3:3.6 r:.4"),
        10,
    )
    p(
        "violas",
        legato("ppp < a3:4 | > a3:2 e3:1.7 r:.3 | ppp < a3:2 d4 | a3 d4 | pp d4:4 | > a3:3.6 r:.4"),
        10,
    )
    p("piano", "pp d2:4 | r:4 | r:4 | r:4 | bb1:4 | r:2 pp [d5 a5]:2", 10, level=0.38)

    # 16-25: wind
    koto(16, "DADA" + WALK + WALK[:4], 0.5, "mp")
    koto(24, WALK[4:], 0.5, "mp")
    petal(19, FALL, None, LOW, None, FALL, None, LOW)
    p("cellos", legato("ppp < d3:2 a2 | d3 a2 | pp d3:4 | > d3:2 bb2:1.7 r:.3 | ppp < d3:4 | pp d3:2 a2 | < d3:4 | p > d3:2 bb2:1.7 r:.3 | pp < d3:4 | > d3:2 a2:1.7 r:.3"), 16)  # fmt: skip
    p("violas", legato("ppp < a3:2 d4 | a3 d4 | pp a3:4 | > a3:2 f3:1.7 r:.3 | ppp < a3:4 | pp a3:2 e3 | < a3:4 | p > a3:2 f3:1.7 r:.3 | pp < a3:4 | > a3:2 e3:1.7 r:.3"), 16)  # fmt: skip
    p("violins", legato("ppp < d4:4 | pp > d4:3.7 r:.3 | ppp < d4:4 | > d4:2 e4:1.7 r:.3 | ppp < a4:4 | p > a4:2 f4:1.7 r:.3 | pp < d4:4 | > d4:2 e4:1.7 r:.3"), 18)  # fmt: skip
    p(
        "piano",
        "pp d2:4 | r:2 [f5 bb5]:2 | r:4 | r:2 [a4 e5]:2 | d2:4 | r:2 [f5 bb5]:2 | r:4 | r:2 [a4 e5]:2",
        18,
        level=0.38,
    )

    # 26-29: it stops, and they go on falling
    koto(26, "DADABBDD")
    p("cellos", legato("ppp < d3:2 a2 | d3 a2 | pp bb2:4 | > d3:3.8 r:.2"), 26)
    p("violas", legato("ppp < a3:2 d4 | a3 d4 | pp d4:4 | > a3:3.8 r:.2"), 26)
    p("violins", legato("ppp < d4:2 e4 | pp d4 e4 | d4:4 | > d4:3.8 r:.2"), 26)
    p("piano", "r:4 | r:4 | bb1:4 | r:2 pp [d5 a5]:2", 26, level=0.38)

    # 30-31: the last one
    p("harp", "pp r:.5 a5:.25 f5 e5 d5 bb4:.5 a4 f4 e4:1 | [d3 a3 d4]!:4", 30, level=0.42)
    p("piano", "r:4 | pp d2:4", 30, level=0.4)
    p("cellos", legato("ppp d3:4 | > d3:3.7 r:.3"), 30)
    p("violas", legato("ppp a3:4 | > a3:3.7 r:.3"), 30)

    s.trim |= {"violins": -5, "violas": -3, "cellos": -2}
    s.dynamics([(0, 1), (15, 1), (16, 0.78), (18, 0.7), (25, 0.75), (26, 0.95), (31, 1)])  # fmt: skip
