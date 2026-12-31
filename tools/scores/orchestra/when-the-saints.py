"""When the Saints: a band that comes down the street, lets one of its people play alone, and goes into the church with everybody singing. What the band
says of its own is an answer of four notes that come down, B G E D: the clarinet gives it each time that the flute holds its note.

Who plays, and why. They are the ones of a parade in New Orleans, and each one does what it does there. Tuba: the bass that can be carried in the street,
on one and three. Trombone: below the tune, from one chord to the next. Clarinet: above, and in its silences. Bass drum, snare and tambourine: the
march. A strumstick, strummed as the banjo of those bands, that is not among these sounds. There is no trumpet, because it is the one that has the tune:
here that is the flute. Choir: before being jazz it was a song of the church, and the last time it is sung again."""

HALL = 1.6
ROUND = (52, 4)
WHY = "It is a song for walking: the band goes round until it arrives. The last note, for everybody, is for the last time only."
CODA = "ours"
GUESTS = {
    "choir": dict(
        at=36,
        under=4,
        swell=[(36, 0.55), (40, 0.7), (46, 0.95), (51, 1)],
        lines=[
            (
                -0.35,
                "b4:4 | b4:3 r:1 | b4:4 | b4:3 r:1 | b4:4 | b4:3 r:1 | c5:4 | c5:3 r:1 | b4:4 | b4:3.6 r:.4 | e5:4 | eb5:3.6 r:.4 | d5:4 | d5:2 c5 | b4:3 r:1 | r:4 | b4:1 r:3",
            ),
            (
                0.35,
                "g4:4 | g4:3 r:1 | g4:4 | g4:3 r:1 | g4:4 | g4:3 r:1 | e4:4 | f#4:3 r:1 | g4:4 | f4:3.6 r:.4 | g4:4 | g4:3.6 r:.4 | g4:4 | g4:2 f#4 | g4:3 r:1 | r:4 | g4:1 r:3",
            ),
            (
                -0.15,
                "d4:4 | d4:3 r:1 | e4:4 | d4:3 r:1 | d4:4 | e4:3 r:1 | a3:4 | a3:3 r:1 | d4:4 | d4:3.6 r:.4 | c4:4 | c4:3.6 r:.4 | b3:4 | b3:2 a3 | d4:3 r:1 | r:4 | d4:1 r:3",
            ),
            (
                0.15,
                "g3:4 | g3:3 r:1 | e3:4 | g3:3 r:1 | g3:4 | e3:3 r:1 | a2:4 | d3:3 r:1 | g3:4 | g3:3.6 r:.4 | e3:4 | eb3:3.6 r:.4 | d3:4 | d3:4 | g2:3 r:1 | r:4 | g2:1 r:3",
            ),
        ],
    )
}

CHORDS = {
    "G": "[d4 g4 b4]",
    "Em": "[e4 g4 b4]",
    "Am": "[e4 a4 c5]",
    "D7": "[d4 f#4 c5]",
    "G7": "[d4 f4 b4]",
    "C": "[e4 g4 c5]",
    "Cm": "[eb4 g4 c5]",
}
VERSE = "G G G G G Em Am D7 G G7 C Cm G D7 G D7".split()
TUBA = """g2:1. r d2:1. r | g2:1. r d2:1. r | g2:1. r d2:1. r | g2:1. r f#2:1. r | g2:1. r d2:1. r | e2:1. r b1:1. r | a1:1. r e2:1. r | d2:1. r a1:1. c2:1.
 | b1:1. r g2:1. r | g2:1. r f2:1. r | e2:1. r c2:1. r | eb2:1. r c2:1. r | d2:1. r b1:1. r | d2:1. r d2:1. r | g2:1. r d2:1. r | d2:1. e2:1. f#2:1. r"""


def write(s, _):
    p = s.play

    def strum(names, at, level, four=False):
        """The banjo: on two and four, or on all of them"""
        bar = "{0}!:.5 r {1}!:.6 r:.4 {0}!:.5 r {1}!:.6 r:.4" if four else "r:1 {1}!:.6 r:1.4 {1}!:.6 r:.4"
        p("strumstick", "p " + " | ".join(bar.format(CHORDS[n], CHORDS[n]) for n in names), at, level=level)

    # 0-3: they come round the corner
    s.beat("kick", "x...x... | x...x.x.", 0, 3, level=0.4)
    s.beat("snare_tap", "..o...oo | ..o.o.oo", 0, 3, level=0.4)
    p("tuba", "mp g2:1. r d2:1. r | e2:1. r b1:1. r | a1:1. r e2:1. r | d2:1. r:3", 0)
    p("clarinet", "pp < r:1 (b4 g4 e4 | > d4:.8) r:3.2 | p r:1 (c5 a4 g4 | > f#4:.8) r:3.2", 0)
    p("trombone", "r:4 | pp < (g3:2 e3) | p (c3:2 e3) | f#3:1 r:3", 0)
    strum(["Am"], 2, 0.34)

    # 4-19: the tune, on foot. The clarinet answers the long notes
    p("tuba", "mp " + TUBA, 4)
    strum(VERSE, 4, 0.36)
    s.beat("kick", "x...x... | x...x.x.", 4, 16, level=0.36)
    s.beat("snare_tap", "..o...o.", 4, 8, level=0.34)
    s.beat("snare_tap", "..o...oo | ..o.o.oo", 12, 8, level=0.36)
    p(
        "clarinet",
        """p r:1 (b4 g4 e4 | > d4:.8) r:3.2 | r:1 (e4 g4 b4 | > g4:.8) r:3.2 | r:4 | r | r:1 (c5 a4 e4 | > d4:.8) r:3.2
 | r:4 | r | mp r:1 (g4 a4 g4 | > eb4:.8) r:3.2 | r:4 | r | p r:1 (b4 g4 e4 | > d4:.8) r:3.2""",
        4,
    )
    p(
        "trombone",
        "pp < (d3:2 b2 | p b2:2 d3 | e3:3 g3:1 | > eb3:3 c3:1 | d3:2 g3 | d3:2 c3 | b2:2.8) r:1.2",
        12,
    )

    # 20-35: one alone. The band only says where the bar begins; then it cannot keep quiet
    p(
        "tuba",
        "mp g2:1. r:3 | g2:1. r:3 | g2:1. r:3 | g2:1. r:1 f#2:1. r | " + " | ".join(TUBA.split(" | ")[4:]),
        20,
    )
    p("strumstick", " | ".join(["mp [d4 g4 b4]!:.7 r:3.3"] * 4), 20, level=0.42)
    s.beat("kick", "x.......", 20, 4, level=0.42)
    s.beat("snare_tap", "......oo", 23, 1, level=0.32)
    strum(VERSE[4:12], 24, 0.34)
    s.beat("hihat", "..x...x.", 24, 8, level=0.4)
    s.beat("kick", "x...x...", 24, 8, level=0.3)
    p("trombone", "pp < (b2:4 | p d3 | e3 | > eb3:3.7) r:.3", 28)
    p("strumstick", "mp [d4 g4 b4]!:.7 r:3.3 | [d4 f#4 c5]!:.7 r:3.3", 32, level=0.42)
    s.beat("kick", "x.......", 32, 2, level=0.42)
    p("clarinet", "r:2 pp < (d4:1 e4 | mp g4 b4 d5:1.8) r:.2", 33)
    s.beat("snare_roll", "x.......", 35, 1, level=0.3)
    s.beat("kick", "x...x...", 34, 2, level=0.38)

    # 36-51: everybody, and the church
    p("tuba", "mf " + TUBA, 36)
    strum(VERSE, 36, 0.4, four=True)
    s.beat("kick", "x...x... | x...x.x.", 36, 15, level=0.42)
    s.beat("snare", "..o...o. | ..o...oo", 36, 15, level=0.26)
    s.beat("tambourine", "..o...o.", 36, 15, level=0.32)
    p(
        "clarinet",
        """p < (r:1 g5 b5 g5 | e5:1.8) r:2.2 | (r:1 b5 g5 e5 | d5:1.8) r:2.2 | (b5:2 g5 | e5:2 g5) | mp (e5:1 a5 g5 e5 | f#5:1.8) r:2.2
 | (r:1 d5 g5 b5 | g5:2 f5) | (e5:1 g5 c6 g5 | eb5:1.8) r:2.2 | (b5:2 g5 | g5:2 f#5) | (g5:1 b5 d6 b5 | a5 f#5 d5:.8) r:1.2 | g5:.8 r:3.2""".replace(
            "(r:1 ", "r:1 ("
        ),
        36,
    )
    p(
        "trombone",
        """mp < r:2 (b2:1 c3 | d3:2.8) r:1.2 | r:2 (g3:1 f#3 | e3:2.8) r:1.2 | (d3:2 g3 | e3:2 b2 | c3:2 e3 | f#3:2 d3:1.8) r:.2
 | mf (b2:2 d3 | f3:2 d3 | e3:3 g3:1 | > eb3:3 c3:1 | mp d3:2 g3 | d3:2 f#3 | g3:2.8) r:1.2 | (f#3:1 e3 d3:.8) r:1.2 | mf g3:.8 r:3.2""",
        36,
    )

    # 52: here
    p("tuba", "mf g1:.8 r:3.2", 52)
    p("strumstick", "mf [d4 g4 b4]!:.9 r:3.1", 52, level=0.5)
    s.beat("kick", "x...", 52, 1, level=0.5)
    s.beat("crash", "x...", 52, 1, level=0.2)

    s.trim |= {"clarinet": -4, "trombone": -5, "tuba": -3, "strumstick": -3, "kick": -4}
    s.dynamics([(0, 0.95), (20, 0.95), (35, 0.9), (36, 0.66), (52, 0.8)])
