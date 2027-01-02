"""Fum, fum, fum is a knock on a drum. The first time it is a guitar by the fire; the second, the people of the square; the third, the whole village at the door.

What the band says of its own: three knocks, low, where the words say fum, fum, fum, and an answer of the oboe that comes down by step, E D C B.

Who plays, and why. Guitar: it is sung at home with one. Plucked low bows and a frame drum: the three knocks. Oboe and bassoon: the reeds of the cobla, the
band of the squares of Catalonia, that is led by two big shawms. Tambourine: it is a Christmas carol. Strings and a horn: to fill the last verse, when all sing.

One bar of each verse is longer than the others, and so here the bars are counted quarter by quarter (METER)."""

from bt.reband import joined

METER = (1, 4)
HALL = 1.9
ROUND = (113, 8)
WHY = "The third verse ends at the third beat of the bar on its own note; the three knocks after it are for the last time only, and the next round begins with the introduction."
CODA = "ours"

# Quarter by quarter, one verse: 35
VERSE = "Am Am E E Am E Am Am  Am Am E E Am E Am Am  C G C C C G C E  Dm Dm E E Am C  E Am E  Am Am".split()
V = {
    "Am": ("a2", "[c4 e4]", "[a3 c4 e4]"), "E": ("e2", "[b3 e4]", "[g#3 b3 e4]"), "C": ("c3", "[c4 e4]", "[g3 c4 e4]"),
    "G": ("g2", "[b3 d4]", "[g3 b3 d4]"), "Dm": ("d3", "[a3 d4]", "[a3 d4 f4]"),
}  # fmt: skip
KNOCKS = (4, 5, 6, 12, 13, 14, 31, 32, 33)  # fum, fum, fum
REST = (7, 15, 34)


def write(s, _):
    play = s.play

    def verse(at, strum, low, drum, big=False):
        for i, c in enumerate(VERSE):
            b, _, full = V[c]
            k = i in KNOCKS
            if i in REST:
                play("guitar", f"mp {full}!:1", at + i, level=strum * 0.7)
                continue
            if k:
                play("guitar", f"mp [{b} {full[1:-1]}]!:1", at + i, level=strum)
                play("basses_pizz", f"mp {b}:1", at + i, level=low)
                play("cellos_pizz", f"mp {b}:1", at + i, level=low)
                s.beat("frame_drum", "X", at + i, 1, level=drum)
            else:
                play("guitar", f"mp {b}:.5 {full}.", at + i, level=strum)
                if i % 2 == 0:
                    play("cellos_pizz", f"mp {b}:.9 r:.1", at + i, level=low * 0.8)
                    if big:
                        play("basses_pizz", f"mp {b}:.9 r:.1", at + i, level=low * 0.8)
                s.beat("frame_drum_small", "x.oo" if big else "..o.", at + i, 1, level=drum * 0.7)
            if big:
                s.beat("tambourine", "x.o." if not k else "X...", at + i, 1, level=drum * 0.6)

    # 0-7: three knocks at the door, and nobody opens yet
    for at, g in ((0, 0.34), (4, 0.42)):
        play("guitar", "mp a2:.5 [c4 e4] [e2 g#3 b3] [e2 b3] | [a2 e3 a3 c4]!:2", at, level=g)
        s.beat("frame_drum", "X", at, 3, level=g * 0.8)
        play("basses_pizz", "mp a2:1 e2 a2", at, level=g)
    play("bassoon", "pp < (e3:.5 d3 c3 b2) | mp a2:1.5' r:.5", 4)

    # 8-42: by the fire
    verse(8, 0.44, 0.4, 0.26)
    play("bassoon", "pp < c3:2 g2 | c3 > c3:1 b2:1", 24)
    play("bassoon", "p (d3:2 e3 | a2:1 c3)' r:1", 32)

    # 43-77: in the square. The reeds answer each line
    verse(43, 0.46, 0.46, 0.34)
    play("oboe", "r:3 pp < (e5:.5 d5) | p > c5:1' r:3", 43 + 4)
    play("bassoon", "p a2:2 e2:2 | r:4", 43)
    play("bassoon", "p a2:2 e2:2 | r:3 pp < (b2:.5 b2)", 43 + 8)
    play("oboe", "p < (g4:3 > e4:.5 d4) | < (e4:2 > g4:1) g#4:.9 r:.1", 43 + 16)
    play("bassoon", "p (c3:1 g2 c3 e3) | (c3 g2 c3 e2)", 43 + 16)
    play("oboe", "p (f4:2 > e4:1.9) r:.1", 43 + 24)
    play("bassoon", "p (d3:1 f3 e3 g#2 | a2 c3)' r:1", 43 + 24)
    play("violas", "pp < [c4 e4]:2 [b3 e4] | [c4 e4]:1 [b3 e4] > [c4 e4]:1.9 r:.1", 43 + 8)
    play(
        "violas",
        "p < [c4 e4]:1 [b3 d4] [c4 e4]:2 | [c4 e4]:1 [b3 d4] [c4 e4] [b3 e4] | > [a3 d4]:2 [b3 e4] | [c4 e4]:2 [b3 e4]:1 [c4 e4] [b3 e4] [c4 e4]:1.8 r:.2",
        43 + 16,
    )

    # 78-112: the whole village
    verse(78, 0.46, 0.52, 0.42, True)
    play("violins", "p < [c5 e4]:2 [b4 e4] | mp [c5 e4]:1 [b4 e4] > [c5 e4]:1.9' r:.1", 78)
    play("violins", "p < [c5 e4]:2 [b4 e4] | mp [c5 e4]:1 [b4 e4] > [c5 e4]:1.9' r:.1", 86)
    play(
        "violins",
        "mp < (e4:1 g4 e4:2 | g4:1 d4 e4 e4) | mf > f4:2 e4 | (e4:1 g4) (g#4 a4 g#4) | > a4:1.8 r:.2",
        94,
    )
    play("violas", "mp < c4:1 b3 c4:2 | c4:1 b3 c4 b3 | mf > a3:2 b3 | a3:1 c4 b3 c4 b3 | > c4:1.8 r:.2", 94)
    play(
        "violas",
        "p < [a3 c4]:2 [g#3 b3] | mp [a3 c4]:1 [g#3 b3] > [a3 c4]:1.9' r:.1 | p < [a3 c4]:2 [g#3 b3] | mp [a3 c4]:1 [g#3 b3] > [a3 c4]:1.9' r:.1",
        78,
    )
    play("horn", "mp < (e3:1 d3 c3:2 | e3:1 g3 e3 g#3) | mf > a3:2 g#3:1.9 r:.1", 94)
    play(
        "bassoon",
        "mp a2:1. a2. e2. g#2. | a2. e2. a2:1.5' r:.5 | a2:1. a2. e2. g#2. | a2. e2. a2:1.5' r:.5 | c3:1. g2. c3. e3. | c3. g2. c3. e2. | d3. f3. e3. g#2. | a2. c3. e3. a2. e2. a2:1.5' r:.5",
        78,
    )
    play("oboe", "r:2 p < (e5:.5 d5 c5 b4) | mp > a4:1' r:3", 78 + 4)

    # 113-116: three knocks more, and the door opens
    play("guitar", "mp [a2 e3 a3 c4]!:1 [e2 b2 e3 g#3 b3]! | > [a2 e3 a3 c4 e4]!:2", 113, level=0.5)
    play("basses_pizz", "mp a2:1 e2 a2:2", 113, level=0.55)
    play("cellos_pizz", "mp a2:1 e2 a2:2", 113, level=0.5)
    s.beat("frame_drum", "X", 113, 3, level=0.45)
    s.beat("tambourine", "X...", 113, 3, level=0.28)

    joined(s, "violins", "violas")
    s.trim |= {
        "guitar": -8,
        "basses_pizz": -4,
        "cellos_pizz": -4,
        "oboe": -2,
        "bassoon": -5,
        "violins": -3,
        "violas": -1,
        "horn": -4,
        "frame_drum": -2,
        "frame_drum_small": -5,
        "tambourine": -7,
    }
