"""Ten bars of night between two dances: the harpsichord rolls a chord, and the strings keep what it cannot hold.

Who plays, and why. Harpsichord: the rolled chords are the ones that Bach wrote for it, in their place. Violas, cellos, basses and, where the music presses,
violins: the concerto was for strings, and in a slow movement they hold, all together and low, while the soloist speaks. They stop when the solo is left alone."""

from bt.band import legato

HALL = 2.4


def write(s, p):
    play = s.play
    s.add("harpsichord", p.notes_of(), 0.45)
    play(
        "cellos",
        legato(
            "pp < e3:2' r:1 c3:1 | > b2:2.6' r:1.4 | r:1 pp b2:1 > e3:1.8 r:.2 | r:1 p e3:1 d3 b2:.9 r:.1"
        ),
        0,
    )
    play(
        "violas",
        legato(
            "pp < b3:2' r:1 e4:1 | > d#4:2.6' r:1.4 | r:1 pp d#4:1 > b3:1.8 r:.2 | r:1 p g4:1 f#4 d4:.9 r:.1"
        ),
        0,
    )
    play(
        "cellos",
        legato(
            "p c3:1.9' r:.1 c3:1.8 r:.2 | b2:1.9' r:.1 mp e2:1.8 r:.2 | r:3 p e3:.9 r:.1 | a2:1 b2 e3 a#2:.9 r:.1"
        ),
        4,
    )
    play(
        "violas",
        legato(
            "p e4:1.9' r:.1 d4:1.8 r:.2 | d4:1.9' r:.1 mp d4:1.8 r:.2 | r:3 p b3:.9 r:.1 | c4:1 b3 b3 e4:.9 r:.1"
        ),
        4,
    )
    play(
        "violins",
        legato(
            "r:2 pp < a4:1.8 r:.2 | p < a4:1.9' r:.1 mp b4:1.8 r:.2 | r:3 p g#4:.9 r:.1 | a4:1 f#4 g4 c#5:.9 r:.1"
        ),
        4,
    )
    play("cellos", legato("mp > a2:1.4 b2:.6 p g2:.5 a2:.5 b2:.9 r:.1 | pp > e2:3.4 r:.6"), 8)
    play("violas", legato("mp > c4:1.4 d#4:.6 p b3:.5 c4:.5 b3:.9 r:.1 | pp > b3:3.4 r:.6"), 8)
    play("violins", legato("r:4 | ppp > g4:3.4 r:.6"), 8)
    play("basses", legato("r:4 | r:2 pp e2:1.8 r:.2"), 4)
    play("basses", legato("p > a1:1.4 b1:.6 pp g1:.5 a1:.5 b1:.9 r:.1 | ppp > e2:3.4 r:.6"), 8)
    s.trim |= {"harpsichord": 0, "violas": 0, "cellos": 0, "violins": -4, "basses": -5}
