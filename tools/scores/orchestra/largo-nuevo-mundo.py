"""Largo from the New World, its tune: a plain at nightfall, and somebody who sings to a home that is far. The low chords of the beginning of the
movement open the door (its last two), and close it again when the tune is over.

Who plays, and why: only who plays it in the symphony, that has neither harp nor cymbals. Trombones, tuba, bassoon, clarinet and horn: the chorale of the
seven chords, that is theirs, low and very soft. Strings: the bed of the tune, that Dvořák wrote for them with mutes. Bassoon and clarinet: in the work
they answer the singer from below. Oboe: it goes with the middle of the tune, that is where it has it there. Horn: the echo of the first notes, far away,
that is how the movement says goodbye. Plucked basses: the steps that go under the middle part. Timpani: one roll, to come home."""

HALL = 3.0
ROUND = (27, 3)
WHY = "The tune ends on its own note, and the chords that come before it lead there as well as from the silence."
CODA = "ours"


def chorale(p, at, top, reed, tenor, low, deep):
    """The chords of the brass, one line for each"""
    p("horn", top, at)
    p("clarinet", reed, at)
    p("trombone", tenor, at, level=0.5)
    p("bassoon", low, at)
    p("tuba", deep, at)


def write(s, _):
    p = s.play

    # 0-1: the door
    chorale(
        p, 0,
        "pp < bb3:4 | p > c4:3.8 r:.2",
        "pp < g3:4 | p > g3:3.8 r:.2",
        "pp < [eb3 g3]:4 | p > [eb3 g3]:3.8 r:.2",
        "pp < bb2:4 | p > g2:3.8 r:.2",
        "pp < eb2:4 | p > c2:3.8 r:.2",
    )  # fmt: skip

    # 2-9: the strings, as if they breathed
    p("violins", "pp < d4:4 | (d4:2 e4) | p (e4:2 d4) | > (g4:2 f#4:1.8) r:.2", 2, level=0.5)
    p("violas", "pp < g3:4 | (g3:2 b3) | p (c4:2 b3) | > c4:3.8 r:.2", 2)
    p("cellos", "pp < g2:4 | (g2:2 e3) | p (a2:2 b2) | > d3:3.8 r:.2", 2)
    p("basses", "pp < g1:4 | (g1:2 e2) | p (a1:2 b1) | > d2:3.8 r:.2", 2)
    p("bassoon", "r:1 pp (d3:1 c3 a2:.8) r:.2", 5)
    p("violins", "pp < d4:4 | p e4:4 | > (e4:2 f#4) | pp d4:3.8 r:.2", 6, level=0.5)
    p("violas", "pp < b3:4 | p (b3:2 c4) | > c4:4 | pp b3:3.8 r:.2", 6)
    p("cellos", "pp < (g3:2 f#3) | p (e3:2 c3) | > (a2:2 d3) | pp g2:3.8 r:.2", 6)
    p("basses", "ppp < (g2:2 f#2) | p (e2:2 c2) | > (a1:2 d2) | pp g1:3.8 r:.2", 6)
    p("clarinet", "pp < (d4:1 e4 d4 b3:.9) r:.1", 9)

    # 10-17: she remembers. The second time a cello sings under it, an oboe goes with it and the basses walk
    p("violins", "p < g4:4 | mp (f#4:2 g4) | > (g4:2 a4) | p g4:3.8 r:.2", 10, level=0.5)
    p("violas", "p < c4:4 | mp (d4:2 b3) | > (c4:2 d4) | p b3:3.8 r:.2", 10)
    p("cellos", "p < c3:4 | mp (d3:2 e3) | > (c3:2 d3) | p e3:3.8 r:.2", 10)
    p("basses", "p < c2:4 | mp (d2:2 e2) | > (c2:2 d2) | p e2:3.8 r:.2", 10)
    p("bassoon", "r:1 p (g3:1 e3 b2:.8) r:.2", 13)
    p("violins", "p < (g4:2 b4) | mf (a4:2 g4) | > (g4:2 a4) | p (b4:2 a4:1.8) r:.2", 14, level=0.55)
    p("violas", "p < (e4:4 | mf f#4:2 b3) | > (e4:2 d4) | p (e4:2 c4:1.8) r:.2", 14)
    p(
        "cellos",
        "p < (c3:1 e3 g3 a3) | mf (f#3:2 e3) | > (e3:1 g3 f#3 d3) | p (g3:2 f#3:1.8) r:.2",
        14,
        level=0.65,
    )
    p("basses_pizz", "p c2:1 b1 a1 g1 | mp d2 d2 e2 d2 | c2 e2 d2 a1 | p e2 b1 d2 d2", 14, level=0.42)
    p("oboe", "pp < (c5:2 d5) | mp (a4:2 b4) | > (c5:2 a4) | p b4:1.8 r:2.2", 14)
    p("horn", "pp < c4:4 | mp (d4:2 b3) | > (c4:2 a3) | p (b3:2 c4:1.8) r:.2", 14)
    p("timpani_roll", "r:2 pp < d3:1.8 p r:.2", 17, level=0.4)

    # 18-26: home, with less than at the beginning: no basses until the phrase looks for them
    p("violas", "p > (b3:4 | pp b3:4) | (c4:2 d4) | > c4:3.8 r:.2", 18)
    p("cellos", "p > (g3:4 | pp g3:2 e3) | (a3:2 g3) | > f#3:3.8 r:.2", 18)
    p("clarinet", "r:1 pp (a3:1 d4 a3:.8) r:.2", 21)
    p("violins", "pp < d4:4 | p e4:4 | > (e4:2 f#4) | pp d4:4~ | > d4:3.8 r:.2", 22, level=0.5)
    p("violas", "pp < b3:4 | p (b3:2 c4) | > c4:4 | pp b3:4~ | > b3:3.8 r:.2", 22)
    p("cellos", "pp < (g3:2 f#3) | p (e3:2 c3) | > (a2:2 d3) | pp g2:4~ | > g2:3.8 r:.2", 22)
    p("basses", "ppp < (g2:2 f#2) | p (e2:2 c2) | > (a1:2 d2) | pp g1:4~ | > g1:3.8 r:.2", 22)
    p("horn", "r:2 pp (b3:1.5 d4:.5 | > d4:3.6) r:.4", 25)

    # 27-30: and the door is closed
    chorale(
        p, 27,
        "pp < bb3:4 | p b3:4 | > (bb3:2 c4) | pp > d4:4",
        "pp < f3:4 | p g#3:4 | > g3:4 | pp > b3:4",
        "pp < [d3 f3]:4 | p [b2 e3]:4 | > [eb3 g3]:4 | pp > [d3 g3]:4",
        "pp < f2:4 | p e2:4 | > (bb2:2 g2) | pp > d2:4",
        "pp < bb1:4 | p g#1:4 | > (eb2:2 c2) | pp > g2:4",
    )  # fmt: skip
    p("cellos", "ppp < g2:4", 30)
    p("violas", "ppp < b3:4", 30)

    s.trim |= {"horn": -4, "trombone": -5, "tuba": -7, "bassoon": -6, "clarinet": -4, "oboe": -5, "timpani_roll": -5, "basses": -4, "violins": -4, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 0.95), (10, 0.95), (14, 0.93), (18, 0.92), (30, 0.9)])
