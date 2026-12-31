"""The tune of Swan Lake: water that trembles, a harp, and horns from the other side of the lake. What the band says of its own is a call of the horn, E up
to A and back by step, E A G E: they are the hunters, and the swans have heard them.

Who plays, and why. They are those of the scene in the ballet, and in its order. Bows that tremble and a harp: that is all there is under the oboe, that has the
tune there; here it is the flute. Horns: they are who takes the tune from it in the ballet, and here they go against it. A clarinet, once, in the only silence.
Low bows and timpani: when the lake grows dark, the second time."""

from bt.band import legato

HALL = 3.0
ROUND = (18, 2)
WHY = "In the ballet it comes back in each scene of the swans. The tune ends on its own note; the four bars after it are for the last time only."
CODA = "ours"


def write(s, _):
    p = s.play
    H = s.harmony

    # 0-1: water
    p("violins_tremolo", "ppp < c5:4 | pp > b4:3.9 r:.1", 0)
    p("violas_tremolo", "ppp < e4:4 | pp > d4:3.9 r:.1", 0)
    s.add("harp", H("Am | E7", 0).arpeggio(45, 82, "0 1 2 3 4 5 6 7 8 7 6 5 4 3 2 1", 0.25), level=0.34)
    p("horn", "pp < (e3:1 a3:2 g3:1 | > e3:2.8) r:1.2", 0)

    # 2-9: one swan
    p(
        "violins_tremolo",
        "pp c5:4 | c5:4 | c5:2 a4 | c5:2 b4:1 g#4 | c5:4 | c5:4 | c5:2 a4 | a4:3.8 r:.2",
        2,
        level=0.5,
    )
    p(
        "violas_tremolo",
        "pp e4:4 | e4:4 | e4:2 f4 | e4:2 f4:1 e4 | e4:4 | e4:4 | e4:2 f4 | e4:3.8 r:.2",
        2,
        level=0.5,
    )
    p(
        "harp",
        """p a2:.5 e3 a3 c4 e4 c4 a3 e3 | g2 e3 a3 c4 e4 c4 a3 e3 | a2 e3 c4 e4 f2 c3 a3 c4 | a2 e3 a3 c4 d3 a3 e3 g#3
 | a2 e3 a3 c4 e4 c4 a3 e3 | g2 e3 a3 c4 e4 c4 a3 e3 | a2 e3 c4 e4 f2 c3 a3 c4 | a2 e3 a3 c4 e4 a4 c5 e5""",
        2,
        level=0.4,
    )
    p(
        "cellos",
        legato("ppp < a2:4 | pp g2:4 | a2:2 f2 | > a2:2 d3:1 e3 | < a2:4 | g2:4 | a2:2 f2 | > a2:3.8 r:.2"),
        2,
    )
    p("clarinet", "r:2 pp < (e4:.5 a4 > c5 b4)", 9)

    # 10-17: it grows dark, and there are others at the shore
    p(
        "violins_tremolo",
        "p < c5:4 | e5:4 | mp c5:2 a4 | > c5:2 b4:1 g#4 | p < c5:4 | mp e5:4 | > c5:2 a4 | pp a4:3.8 r:.2",
        10,
        level=0.56,
    )
    p(
        "violas_tremolo",
        "p < e4:4 | e4:4 | mp e4:2 f4 | > e4:2 f4:1 e4 | p < e4:4 | mp g4:4 | > e4:2 f4 | pp e4:3.8 r:.2",
        10,
        level=0.56,
    )
    p(
        "harp",
        """mp a2:.5 e3 a3 c4 e4 a4 c5 a4 | g2 e3 a3 c4 e4 a4 c5 a4 | a2 e3 c4 e4 f2 c3 a3 c4 | a2 e3 a3 c4 d3 a3 e3 g#3
 | a2 e3 a3 c4 e4 a4 c5 a4 | g2 e3 a3 c4 e4 a4 c5 a4 | a2 e3 c4 e4 f2 c3 a3 c4 | > a2 e3 a3 c4 e4 c4 a3 e3""",
        10,
        level=0.44,
    )
    p(
        "horn",
        """pp < (e3:1 a3:2 g3:1 | p e3:2 a3 | mp c4:3 a3:1 | > c4:2 a3:1 g#3:.8) r:.2
 | pp < (e3:1 a3:3 | mp c4:2 e4 | > c4:3 a3:1 | p a3:3.6) r:.4""",
        10,
    )
    p(
        "cellos",
        legato(
            "pp < a2:4 | p g2:4 | mp a2:2 f2 | > a2:2 d3:1 e3 | < a2:4 | mp g2:4 | > a2:2 f2 | p a2:3.8 r:.2"
        ),
        10,
    )
    p(
        "basses",
        legato(
            "ppp < a1:4 | pp g1:4 | p a1:2 f1 | > a1:2 d2:1 e2 | < a1:4 | p g1:4 | > a1:2 f1 | pp a1:3.8 r:.2"
        ),
        10,
    )
    p("timpani_roll", "ppp < a2:3.9 r:.1 | r:4 | r | r:3 pp e2:.9 r:.1 | pp < a2:3.9 r:.1", 10)

    # 18-21: they have gone, and the water goes on
    p("violins_tremolo", "pp a4:4 | a4:4 | > a4:4 | ppp a4:3 r:1", 18, level=0.45)
    p("violas_tremolo", "pp e4:4 | f4:4 | > e4:4 | ppp e4:3 r:1", 18, level=0.45)
    p("cellos", legato("pp a2:4 | d3:4 | > a2:7 r:1"), 18)
    p("horn", "pp < (e3:1 a3:2 g3:1 | > f3:3.6) r:.4", 18)
    p(
        "harp",
        "p a2:.5 e3 a3 c4 e4 c4 a3 e3 | d3 a3 d4 f4 a4 f4 d4 a3 | pp a2 e3 a3 c4 e4 a4 c5 e5 | [a2 e3 a3 c4 e4]!:4",
        18,
        level=0.36,
    )

    s.trim |= {
        "violins_tremolo": 0,
        "violas_tremolo": 0,
        "harp": -5,
        "horn": -3,
        "cellos": 0,
        "basses": -3,
        "clarinet": -3,
        "timpani_roll": 0,
    }
    s.dynamics([(0, 0.95), (9, 0.95), (10, 0.9), (13, 0.82), (17, 0.9), (21, 0.8)])
