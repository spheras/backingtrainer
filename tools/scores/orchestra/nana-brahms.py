"""Cradle song: a piano that rocks, a clarinet that sings to the one who sings, and a music box when the child is already asleep. What the band says of
its own are two notes that rock, B D B, and it is the music box that has them.

Who plays, and why. Piano: Brahms wrote it for a voice and a piano, and the song rocks between its two hands: the left one on the beat, the right one
always a little after. Clarinet: in that piano he hid another tune, a love song that the mother of the child used to sing to him; here the other voice is
the clarinet, the wind he loved most. Strings, and never loud: they are the arms, and they come in when the song is sung again. A glockenspiel, very little:
it is in music boxes where most of us heard it first."""

from bt.band import legato

HALL = 2.6
ROUND = (36, 4)
WHY = "It is a song of two verses, sung until somebody sleeps. The four bars after the second one are for the last time only."
CODA = "ours"


def write(s, _):
    p = s.play

    def rock(rows):
        """The right hand, always after the beat: open, closed, open"""
        return " | ".join(f"r:.5 {a}:1 {b} {a}:.5" for a, b in rows)

    G, GB = ("[b3 d4]", "[g3 b3]"), ("[d4 g4]", "[b3 d4]")
    C, D7, D = ("[c4 e4]", "[g3 c4]"), ("[a3 c4]", "[f#3 c4]"), ("[c4 f#4]", "[a3 c4]")

    # 0-3: the cradle, and a music box in the room
    p("piano", "g2:3 | g2:3 | g2:3 | d2:3", 0, level=0.4)
    p("piano", "pp " + rock([G, C, G, D7]), 0, level=0.4)
    p("glockenspiel", "pp b5:1.5 d6:.5 b5:1 | g5:3 | b5:1.5 d6:.5 b5:1 | a5:2 r:1", 0, level=0.3)

    # 4-11: the first verse, for one voice and one piano
    p("piano", "p g2:3 | d2:3 | b2:3 | d3:3 | a2:3 | d3:3 | d2:3 | g2:3", 4, level=0.42)
    p("piano", "pp " + rock([G, G, GB, D7, D7, D7, D, G]), 4, level=0.42)

    # 12-19: the right hand opens, and a cello holds it from below
    p("piano", "p c3:3 | b2:3 | a2:3 | b2:3 | c3:3 | b2:3 | d3:3 | g2:3", 12, level=0.4)
    p(
        "piano",
        """pp r:.5 g3 c4 e4 c4 g3 | r:.5 d3 g3 b3 g3 d3 | r:.5 e3 a3 c4 a3 e3 | r:.5 d3 g3 b3 g3 d3
 | r:.5 g3 c4 e4 c4 g3 | r:.5 d3 g3 b3 g3 d3 | r:.5 f#3 a3 c4 a3 f#3 | r:.5 d3 g3 b3 g3:1""",
        12,
        level=0.38,
    )
    p(
        "cellos",
        legato("ppp < c3:3 | pp b2:3 | a2:3 | b2:3 | < c3:3 | p b2:3 | > a2:1 d3:2 | pp g2:2.8 r:.2"),
        12,
    )

    # 20-27: the second verse in the arms of the strings, and the clarinet goes with it from below
    p(
        "violas",
        legato(
            "pp < b3:2 d4:1 | b3:3 | g3:2 b3:1 | p a3:2 c4:1 | c4:2 a3:1 | f#3:2 a3:1 | c4:2 a3:1 | > b3:2.8 r:.2"
        ),
        20,
    )
    p("cellos", legato("pp < g2:3 | d3:3 | b2:3 | p d3:3 | a2:3 | d3:2 c3:1 | a2:2 d3:1 | > g2:2.8 r:.2"), 20)
    p("basses_pizz", "mf g1:3 | r | g1:3 | r | a1:3 | r | d2:3 | g1:3", 20, level=0.24)
    p(
        "clarinet",
        "pp < (g4:3 | p b3:2 d4:1 | d4:3 | c4:2 f#4:1 | > f#4:2 d4:1) | pp < (d4:1 e4 f#4 | p a4:2 c5:1 | > b4:2.7) r:.3",
        20,
    )

    # 28-35: both of them, the piano and the strings, and then less and less
    p("piano", "p c3:3 | b2:3 | a2:3 | d3:3 | c3:3 | b2:3 | d3:3 | g2:3", 28, level=0.4)
    p("piano", "pp " + rock([C, G, ("[c4 e4]", "[a3 c4]"), GB, C, G, D7, G]), 28, level=0.36)
    p(
        "violins",
        legato("ppp < e5:3 | pp g5:3 | > e5:2 c5:1 | b4:3 | < c5:3 | p d5:3 | > c5:1 b4 a4 | pp b4:2.8 r:.2"),
        28,
        level=0.5,
    )
    p(
        "violas",
        legato(
            "pp < g3:2 c4:1 | p b3:2 g3:1 | c4:3 | b3:2 d4:1 | < c4:2 g3:1 | b3:3 | > c4:2 a3:1 | pp g3:2.8 r:.2"
        ),
        28,
    )
    p("cellos", legato("pp < c3:3 | p b2:3 | a2:3 | d3:3 | < c3:3 | b2:3 | > a2:1 d3:2 | pp g2:2.8 r:.2"), 28)
    p(
        "clarinet",
        "pp < (e4:2 g4:1 | p d4:3 | e4:1 f#4 a4 | > b4:2.7) r:.3 | pp < (e4:2 g4:1 | p g4:1 d4:2 | > f#4:2 c4:1 | pp b3:2.8) r:.2",
        28,
    )

    # 36-39: asleep. The cradle rocks by itself, and stops
    p("piano", "pp g2:3 | g2:3 | g2:3 | [g2 d3 b3]!:3", 36, level=0.34)
    p("piano", "pp " + rock([G, C, G]), 36, level=0.32)
    p("glockenspiel", "pp b5:1.5 d6:.5 b5:1 | g5:3 | b5:1.5 d6:.5 b5:1 | g5:3", 36, level=0.26)
    p("cellos", legato("ppp g2:3 | c3:3 | > g2:5.6 r:.4"), 36)

    s.trim |= {"violins": -7, "violas": -3, "cellos": 2, "clarinet": -3, "glockenspiel": -2}
    s.dynamics([(0, 0.95), (20, 0.95), (28, 0.9), (35, 0.9), (39, 0.75)])
