"""In the Hall of the Mountain King, whole: somebody on tiptoe, and more and more of them behind. Nobody sings: the band only walks, answers and runs
after the flute. The tune goes round three times, as Grieg wrote it (four bars twice in B minor, twice in F sharp, twice in B minor again), and each
time there are more feet, closer and nearer to the ear, until all of them shout and the hall falls down.

Who plays, and why: the orchestra of Grieg. Horn: the note held at the beginning, that opens the door of the hall. Plucked cellos and basses: they are the
tiptoe, as he wrote it. Bassoon: the first troll that shows itself, as in the work. Plucked violins and violas, clarinet and oboe: those that wake up in
the second half of the first round. Bows that bounce and tremble: the chase, with the bass that comes down by step below the tune, that is also his.
Trumpets, trombones and tuba: the size of the king, and only in the third round. Timpani, bass drum and cymbals: his steps, and what falls at the end."""

HALL = 1.8
LOUDNESS = -24  # from tiptoe to the whole orchestra: the blows of the end need the room

A = "Bm | C# C | Bm | D"
B = "F# | F#aug F# | F# | F#aug F#"
END = "Bm | C# C | Bm | Bm"
FIRST, SECOND, THIRD, CODA = 2, 26, 50, 74


def write(s, _):
    p, H = s.play, s.harmony

    def feet(low, deep, at, text, level, walk="x.x.x.x.", slow="x...x..."):
        s.add(low, H(text, at).bass(36, walk, fifth=True), level=level)
        s.add(deep, H(text, at).bass(28, slow), level=level * 0.85)

    # 0-1: a door that opens
    p("horn", "ppp < f#3:4~ | p > f#3:3.5 r:.5", 0)
    p("cellos_pizz", "r:4 | pp b2:1 f#2 b2 f#2", 0, level=0.34)

    # 2-25, on tiptoe. First only the feet; in F sharp a bassoon looks out where the flute holds; and coming back, off-beats that are plucked
    feet("cellos_pizz", "basses_pizz", FIRST, A + "|" + A, 0.4)
    feet("cellos_pizz", "basses_pizz", FIRST + 8, B + "|" + B, 0.42)
    feet("cellos_pizz", "basses_pizz", FIRST + 16, A + "|" + END, 0.45, slow="x.x.x.x.")
    p("bassoon", "r:2 pp d3:.5. c#3. b2. a2.", FIRST + 7)
    p("bassoon", "r:3 pp c#3:.5. r | r:4 | r:3 c#3:.5. r | r:2 f#3:.5. c#3. a#2. c#3.", FIRST + 8)
    p("bassoon", "r:3 p c#3:.5. r | r:4 | r:3 c#3:.5. r | r:2 f#3:.5. c#3. a#2. c#3.", FIRST + 12)
    s.add("violas_pizz", H(B, FIRST + 12).strum(54, 69, 2, ".x.x.x.x"), level=0.26)
    s.add("violas_pizz", H(A + "|" + END, FIRST + 16).strum(54, 69, 2, ".x.x.x.x"), level=0.32)
    p("clarinet", "r:2 p (a4:.5 f#4. d4. f#4.)", FIRST + 19)
    p("bassoon", "r:2 p b2:.5. a2. g2. f#2.", FIRST + 23)

    # 26-49, they run. The same feet with bows that bounce, and an octave between them; the woods chirp on the high F sharp
    feet("cellos_short", "basses_short", SECOND, A + "|" + A, 0.42)
    s.add("violas_short", H(A + "|" + A, SECOND).strum(54, 69, 2, ".x.x.x.x"), level=0.34)
    s.add("violins_pizz", H(A + "|" + A, SECOND).strum(66, 78, 2, ".x.x.x.x"), level=0.3)
    chirp = "r:1 f#5:.5. f#5. r:1 f#5:.5. f#5."
    p("oboe", f"p {chirp} | r:4 | {chirp} | r:2 (a5:.5 f#5. d5. f#5.)", SECOND + 4)
    feet("cellos_short", "basses_short", SECOND + 8, B + "|" + B, 0.46)
    s.add("violas_short", H(B + "|" + B, SECOND + 8).strum(54, 69, 2, ".x.x.x.x"), level=0.38)
    s.add("violins_pizz", H(B, SECOND + 8).strum(66, 78, 2, ".x.x.x.x"), level=0.32)
    s.add("violins_short", H(B, SECOND + 12).strum(66, 80, 2, ".x.x.x.x"), level=0.32)
    p("horn", "pp f#3:4~ | f#3:3.8 r:.2 | f#3:4~ | < f#3:3.8 p r:.2", SECOND + 8)
    p(
        "clarinet",
        "r:1 p c#5:.5. c#5. r:1 c#5:.5. c#5. | r:4 | r:1 c#5:.5. c#5. r:1 c#5:.5. c#5. | r:4",
        SECOND + 12,
    )
    p("timpani", "pp f#2:1 r f#2 r | r:4 | f#2:1 r f#2 r | r:4", SECOND + 12, level=0.4)
    # …and home again, with the bass that comes down by step
    down = "b2:1 a2 g2 f#2 | b2 a2 g2 f#2 | b2 a2 g2 f#2 | d3 c#3 b2 a2"
    last = "b2:1 a2 g2 f#2 | b2 a2 g2 f#2 | b2 b2 a2 g2 | f#2 e2 d2 c#2"
    p("cellos_short", f"mp {down} | {last}", SECOND + 16, level=0.5)
    p(
        "basses_short",
        f"mp {down.replace('3', '2').replace('b2', 'b1').replace('a2', 'a1')} | {last}",
        SECOND + 16,
    )
    p("bassoon", f"p {down} | {last}", SECOND + 16)
    s.add("violas_short", H(A + "|" + END, SECOND + 16).strum(54, 69, 2, ".x.x.x.x"), level=0.44)
    s.add("violins_short", H(A + "|" + END, SECOND + 16).strum(66, 80, 2, ".x.x.x.x"), level=0.38)
    p(
        "horn",
        "p b3:4~ | b3:3.8 r:.2 | b3:4~ | b3:3.8 r:.2 | b3:4~ | b3:3.8 r:.2 | < b3:4~ | b3:3.8 mf r:.2",
        SECOND + 16,
    )
    p("timpani", "p b2:1 r b2 r | r:4 | b2:1 r b2 r | r:4 | b2:1 r b2 r | r:4", SECOND + 16, level=0.45)
    p("timpani_roll", "pp < b2:4~ | b2:3.8 mf r:.2", SECOND + 22)
    s.beat("cymbal_swell", "....x...", SECOND + 23, 1, level=0.3)

    # 50-73, all of them. Below, eight steps in each bar that come down and begin again; above, gallops on the second and the fourth beat
    run = "b2:.5 a2 g2 f#2 b2 a2 g2 f#2"
    high = "d3:.5 c#3 b2 a2 d3 c#3 b2 a2"
    sharp = "f#2:.5 e2 d2 c#2 f#2 e2 d2 c#2 | d2 c#2 d2 e2 f#2 e2 d2 c#2"
    ground = f"{run} | {run} | {run} | {high} | {run} | {run} | {run} | {high} | " + " | ".join([sharp] * 4)
    ground += f" | {run} | {run} | {run} | {high} | {run} | {run} | {run} | {run}"
    p("cellos_short", ground, THIRD, level=0.6)
    p("basses_short", "b1:1 b1 b1 b1 | " * 23 + "b1:1 b1 b1 b1", THIRD, level=0.5)
    p("bassoon_short", ground, THIRD, level=0.5)

    def gallop(chord, k):
        return f"r:1 {chord}:1/3 {k} {chord} r:1 {chord}:1/3 {k} {chord}"

    a1, a4 = gallop("[d5 f#5]", "f#4"), gallop("[d5 a5]", "a4")
    a2 = "r:1 [c#5 f5]:1/3 f#4 [c#5 f5] r:1 [c5 e5]:1/3 f#4 [c5 e5]"
    b1 = gallop("[a#4 c#5]", "c#4")
    b2 = "r:1 [a#4 d5]:1/3 d4 [a#4 d5] r:1 [a#4 c#5]:1/3 c#4 [a#4 c#5]"
    band = [a1, a2, a1, a4, a1, a2, a1, a4, b1, b2, b1, b2, b1, b2, b1, b2, a1, a2, a1, a4, a1, a2, a1, a1]
    p("violins_short", " | ".join(band), THIRD, level=0.5)
    whole = "|".join([A, A, B, B, A, END])
    s.add("violas_short", H(whole, THIRD).strum(54, 69, 2, ".x.x.x.x"), level=0.5)
    s.add("horn_short", H(whole, THIRD).strum(54, 66, 2, "..x...x."), level=0.42)
    s.add("trombone_short", H(f"{B}|{B}|{A}|{END}", THIRD + 8).strum(46, 62, 2, "x...x..."), level=0.42)
    p("tuba", " | ".join(["mf b1:1. r b1. r"] * 8), THIRD + 16)
    p("trumpet", "r:2 mp f#4:.5. f#4. a#4:1. | r:4 | r:2 f#4:.5. f#4. a#4:1. | r:4", THIRD + 12)
    p("trumpet", "r:2 mf f#4:.5. f#4. d4:1. | r:4 | r:2 f#4:.5. f#4. d4:1. | r:4", THIRD + 16)
    p(
        "trumpet",
        "r:2 mf f#4:.5. f#4. d4:1. | r:4 | r:2 f#4:.5. f#4. d4:1. | r:2 < f#4:1.8 f r:.2",
        THIRD + 20,
    )
    p("violas_tremolo", "mp < b3:4 | b3 | b3 | d4 | b3 | b3 | b3 | f b3:3.8 r:.2", THIRD + 16, level=0.4)
    for at, note in (
        (THIRD, "b2"),
        (THIRD + 4, "b2"),
        (THIRD + 8, "f#2"),
        (THIRD + 12, "f#2"),
        (THIRD + 16, "b2"),
    ):
        p("timpani", f"mf {note}:1 r {note} r | r:4 | {note}:1 r {note} r | r:4", at, level=0.5)
    p("timpani", "f b2:1 r b2 r | r:4 | b2:1 r b2 r", THIRD + 20, level=0.5)
    p("timpani_roll", "p < b2:3.8 f r:.2", THIRD + 23)
    s.beat("bass_drum", "x...x...", THIRD + 16, 8, level=0.2)
    for at, l in ((THIRD, 0.26), (THIRD + 8, 0.22), (THIRD + 16, 0.32)):
        s.beat("crash", "x.......", at, 1, level=l)
    s.beat("cymbal_swell", "....x...", THIRD + 15, 1, level=0.3)
    s.beat("cymbal_swell", "....x...", THIRD + 23, 1, level=0.36)

    # 74-88, the hall falls down: a blow and a shout, twice; the tune, alone, that wants to escape; and again
    def shout(at, beats, chord, level=0.5):
        """The whole orchestra on those beats of a bar"""
        who = {
            "violins_short": {"dim": "[b4 d5 f5 g#5]", "min": "[b4 d5 f#5 b5]"},
            "violas_short": {"dim": "[f4 g#4]", "min": "[d4 f#4]"},
            "cellos_short": {"dim": "[d3 b3]", "min": "[d3 b3]"},
            "bassoon_short": {"dim": "[d3 g#3]", "min": "[d3 f#3]"},
            "horn_short": {"dim": "[b3 d4]", "min": "[b3 d4]"},
            "trumpet_short": {"dim": "[f4 g#4 b4]", "min": "[f#4 b4]"},
            "trombone_short": {"dim": "[f3 b3]", "min": "[f#3 b3]"},
        }
        for k, c in who.items():
            p(
                k,
                "f " + " ".join(f"{c[chord]}:1." if b in beats else "r:1" for b in range(4)),
                at,
                level=level,
            )
        s.beat("bass_drum", "".join("x" if b in beats else "." for b in range(4)), at, 1, level=0.26)

    def blow(at):
        for k, n in (("cellos_short", "b2"), ("basses_short", "b1"), ("tuba_short", "b1"), ("timpani", "b2")):
            p(k, f"f {n}:1. r:3", at, level=0.5)

    for at, chord in ((74, "dim"), (75, "min"), (78, "dim"), (79, "min"), (82, "dim"), (83, "dim")):
        blow(at)
        shout(at, (1,), chord)
        s.beat("crash", ".x..", at, 1, level=0.26)
    for at in (76, 80):
        p("cellos_short", "p g2:1 [d3 g3] f#2 [d3 f#3] | f#2 [c#3 f#3] b2 [d3 f#3]", at, level=0.45)
        p("basses_short", "p g1:1 r f#1 r | f#1 r b1 r", at, level=0.45)
    s.add("violins_short", s_echo(H, 80), level=0.34)
    blow(84)
    shout(84, (1, 2, 3), "dim")
    shout(85, (0, 1, 2, 3), "dim", 0.54)
    p("timpani", "f b2:1 b2 b2 b2", 85, level=0.5)
    s.beat("crash", "x.x.", 85, 1, level=0.3)
    p("timpani_roll", "mf > b2:4~ | mp < b2:3.9 f r:.1", 86)
    p("basses", "mf > b1:4~ | mp < b1:3.9 f r:.1", 86)
    s.beat("cymbal_swell", "....x...", 87, 1, level=0.4)
    blow(88)
    shout(88, (1,), "min", 0.6)
    p("timpani", "r:1 f b2:1 r:2", 88, level=0.6)
    s.beat("crash", ".x..", 88, 1, level=0.4)

    s.trim |= {
        "horn": -4,
        "horn_short": -3,
        "trumpet": -5,
        "trumpet_short": -4,
        "trombone_short": -3,
        "timpani": -4,
        "timpani_roll": -5,
        "oboe": -5,
        "clarinet": -4,
        "bassoon": -8,
        "bassoon_short": -4,
        "basses": -5,
        "basses_pizz": -3,
        "basses_short": -6,
        "cellos_short": -2,
        "tuba_short": -6,
        "tuba": -8,
    }
    s.dynamics(
        [
            (0, 0.95),
            (10, 0.95),
            (26, 0.88),
            (42, 0.82),
            (50, 0.64),
            (66, 0.62),
            (74, 0.6),
            (84, 0.5),
            (88, 0.62),
        ]
    )


def s_echo(H, at):
    """The second time that the tune wants to escape, the violins run on its heels: the same chords, on the off-beats"""
    return H("G Bm | F# Bm", at).strum(62, 74, 2, ".x.x.x..")
