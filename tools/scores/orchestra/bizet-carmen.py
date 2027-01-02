"""Night in the mountains. A harp, a flute, and nobody else for a while; then somebody answers from another rock, and little by little the whole valley.

The notes are those of Bizet, as he reduced them himself for the piano; which instrument has each line is ours, as near as can be to his orchestra.

Who plays, and why. Harp: it is the accompaniment that Bizet wrote, and the piano was only in its place. Clarinet: in the opera it is who takes the tune while
the flute goes on weaving. Cellos and bassoon: the tune goes down to the tenor in the middle, and there it is sung by those who live there. Violas, violins,
basses and a horn: the chords that swell under it, and the last light."""

from bt.band import legato

HALL = 2.8
LOUDNESS = -20


def write(s, p):
    play = s.play
    # The left hand of the print, whole: it is the harp
    eb = "eb2:.5 bb2 g3 bb3 [eb4 g4] bb3 g3 bb2"
    cm = "c2:.5 c3 g3 bb3 [eb4 g4] bb3 g3 c3"
    a8 = f"{eb} | {eb} | {eb} | {eb} | {eb} | eb2 bb2 ab3 bb3 [d4 ab4] bb3 ab3 bb2 | {eb} | {eb}"
    play("harp", "p " + a8, 0, level=0.42)
    play(
        "harp",
        f"p eb2:.5 c3 g3 bb3 [c4 g4] bb3 g3 c3 | f2 eb3 [a3 eb4] eb3 g2 d3 [b3 d4] d3 | {cm} | f2 f3 [a3 c4 eb4] f3 bb2 f3 [ab3 d4] bb2",
        8,
        level=0.42,
    )
    play("harp", f"p {eb} | {eb} | {eb} | eb2 bb2 [bb2 ab3]:1 r:2", 12, level=0.42)
    play(
        "harp",
        f"p {eb} | {eb} | eb2 c3 g3 bb3 [c4 g4] bb3 g3 c3 | f2 eb3 [a3 eb4] eb3 g2 d3 [b3 d4] d3 | {cm} | f2 eb3 [a3 eb4] eb3 bb2 f3 [ab3 d4] bb2 | eb2:4",
        16,
        level=0.42,
    )
    play(
        "harp",
        "mp eb3:.5 g3 bb3 g3 d3 [eb3 g3] bb3 [eb3 g3] | c3 [eb3 g3] bb3 [eb3 g3] bb2 [d3 ab3] bb3 [d3 ab3] | eb3 g3 bb3 g3 d3 [eb3 g3] bb3 [eb3 g3] | c3 [eb3 g3] bb3 [eb3 g3] bb2 [d3 ab3] bb3 [d3 ab3]",
        32,
        level=0.42,
    )
    half = "eb2:.5 bb2 g3 bb3 [eb4 g4]:2"
    play(
        "harp",
        f"p {eb} | {eb} | {eb} | {eb} | pp {half} | {half} | [eb2 eb3]:1 [g5 bb5 eb6]:3",
        36,
        level=0.38,
    )

    # 12-21: another voice, from another rock
    play(
        "clarinet",
        "p < (eb4:1.5 f4:.5 ab4 g4 f4 eb4 | mp bb4:1 c5:1/3 g4 c5 bb4:1)' r:.5 (bb4:.5 | c5 d5 > eb5:1) (eb5:.5 d5 c5 g4 | g4 bb4 f4:.75 eb4:.25 > f4:1 bb3:1)'",
        12,
    )
    play(
        "clarinet",
        "p < (eb4:1.5 f4:.5 ab4 g4 f4 eb4 | mp bb4:1 c5:1/3 g4 c5 bb4:1)' r:.5 (bb4:.5 | < c5 d5 eb5:1) (eb5:.5 g5 f5 eb5 | mf d5 c5 c5 d5 c5 bb4 c5 d5 | eb5:1)' (f5:.5 g5 bb5 g5 f5 eb5 | > d5 f5 c5 d5 c5 bb4 f4 g4 | p eb4:1)' r:3",
        16,
    )
    play(
        "violas",
        legato(
            "ppp < [eb4 g3]:4 | pp [eb4 g3]:4 | [eb4 g3]:4 | [eb4 a3]:2 [d4 b3] | > [eb4 g3]:4 | [eb4 a3]:2 [d4 ab3]:1.9 r:.1"
        ),
        16,
        level=0.45,
    )
    play(
        "cellos",
        legato("ppp < eb3:4 | pp eb3:4 | c3:4 | f2:2 g2 | c3:4 | > f2:2 bb2:1.9 r:.1"),
        16,
        level=0.45,
    )

    # 22-31: the tune goes down to the tenor, and the valley answers
    tenor = "eb3:1.5 f3:.5 ab3 g3 f3 eb3 | bb2:1 c3:1/3 eb3 c3 bb2:2"
    play(
        "cellos",
        legato(
            f"pp < {tenor} | mp ab2:1.5 bb2:.5 db3 c3 bb2 ab2 | eb3:1 f3:1/3 ab3 f3 eb3:2 | c3:1.5 d3:.5 f3 eb3 d3 c3 | < a2:1 bb2:1/3 c3 bb2 a2:2 | mf {tenor} | < f2:1 g2:1/3 c3 g2 f2:2 | f > bb2:1 c3:1/3 f3 c3 bb2:1' r:1"
        ),
        22,
    )
    play("bassoon", legato(f"p < c3:1.5 d3:.5 f3 eb3 d3 c3 | mp a2:1 bb2:1/3 c3 bb2 a2:2 | < {tenor}"), 26)
    play("bassoon", "mf < (f2:1 g2:1/3 c3 g2 f2:1.5)' r:.5 | f (bb2:1 c3:1/3 f3 c3 bb2:1)' r:1", 30)
    play(
        "basses",
        legato(
            "r:4 | r:3 pp eb2:1 | p ab1:4 | ab1:4 | f2:4 | f2:4 | mp bb1:4 | bb1:4 | bb1:4 | mf bb1:3 r:1"
        ),
        22,
    )
    play(
        "violas",
        legato(
            "pp [bb3 g3]:2 p < [db4 eb4]:2 | [db4 eb4]:3.8 r:.2 | p [c4 gb4]:2 [ab3 gb4] | > [c4 gb4]:3.8 r:.2 | mp [f4 a3]:2 < [e4 a3] | mp [f4 c4]:3.8 r:.2 | mf [eb4 g4]:3.8 r:.2 | [eb4 g4]:3.8 r:.2 | < [eb4 ab3]:3.8 r:.2 | f [ab3 f4]:2.8 r:.2 p ab3:1"
        ),
        22,
    )
    play(
        "violins",
        legato(
            "r:4 | r | r | r | p < c5:2' a4 | mp eb5:2 c5:1.8 r:.2 | mf < [bb4 eb5]:2 [eb5 g5] | > [eb5 bb5]:2 [bb4 g5]:1.8 r:.2 | < [ab4 eb5]:3.8 r:.2 | f > [ab4 d5]:2.8 r:1.2"
        ),
        22,
    )
    play(
        "horn",
        "r:4 | r | pp < (eb4:4 | > eb4:3.8) r:.2 | r:4 | r | mp < (bb3:4 | > bb3:3.8) r:.2 | mp < c4:3.8 r:.2 | mf > bb3:2.8 r:1.2",
        22,
    )

    # 32-42: it grows dark
    play("violas", "p g3:.8 r:3.2", 32)
    play(
        "clarinet",
        "r:4 | r | p < (eb4:1.5 f4:.5 ab4 g4 f4 eb4 | mp > bb4:1)' r:3 | pp < (g4:1.5 f4:.5 ab4 g4 f4 eb4 | > bb4:1.5 c5:.5 eb5 d5 c5 bb4)'",
        32,
    )
    play(
        "violins",
        legato(
            "r:4 | pp bb4:1' r:1 [d5 ab4]:1' r:1 | < eb5:4 | pp [bb4 bb5]:1' r:1 > [d5 ab5]:1' r:1 | pp eb5:3.8 r:.2 | r:4 | ppp < bb5:2 eb5 | > f5:2 g5:2 | ppp g5:4 | g5:4 | g5:1 r:3"
        ),
        32,
        level=0.5,
    )
    play(
        "cellos",
        legato(
            "p eb3:2 d3 | c3 bb2 | eb3 d3 | c3 bb2:1.9 r:.1 | pp eb3:4 | eb3:4 | eb3 | > bb2:3.8 r:.2 | ppp eb3:4 | eb3 | eb3:1 r:3"
        ),
        32,
    )
    play("violas", legato("pp g3:4 | g3 | g3 | < bb3:2 > ab3:1.8 r:.2 | ppp bb3:4 | bb3 | bb3:3 r:1"), 36)
    play("horn", "r:4 | r | r | r | r | r | pp < (eb4:4 | > bb3:3)' r:1", 32)

    s.trim |= {
        "harp": 0,
        "clarinet": -1,
        "violins": 0,
        "violas": 0,
        "cellos": -1,
        "bassoon": -5,
        "basses": -5,
        "horn": -4,
    }
