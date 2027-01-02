"""A concerto for strings that Bach took to the keyboard, and that goes back to the strings: everybody in the tune that returns, and in between only the
harpsichord and a cello, while the soloist runs.

Who plays, and why. Harpsichord: the left hand, note by note, is the one that Bach wrote for it. Violins, violas, cellos and basses: the concerto that he had in
front of him was for them; nobody knows today whose it was. They play the chords where his arrangement has full chords, which is where everybody came in, and
elsewhere they hold the harmony, or are silent. A cello doubles the bass, as in any concerto of its time."""

from bt.reband import joined

HALL = 1.9


def write(s, p):
    play = s.play
    s.add("harpsichord", p.notes_of(), 0.5)

    def tutti(k, high, mid, low, dyn="mf"):
        play("violins", f"{dyn} {high}", k)
        play("violas", f"{dyn} {mid}", k)
        play("cellos", f"{dyn} {low}", k)
        play("basses", f"{dyn} {low}", k, shift=-12, level=0.5)

    # The tune that returns: in G, in E minor, in B minor and in G again
    tutti(
        0,
        "b4:.5. c5. d5. c5. b4:1.2' r:.3 g4:.5.",
        "d4:.5. f#4. g4. a4. d4:1.2' r:.3 d4:.5.",
        "g3:.5. a3. b3. a3. g3:1.2' r:.3 b3:.5.",
    )
    tutti(
        1,
        "c5:.5. r d5. r a4:1' a4:.9 r:.1",
        "e4:.5. r g4. r e4:1' d4:.9 r:.1",
        "c3:.5. e3. b2. d3. a2. g3. f#3. d3.",
    )
    tutti(
        2,
        "b4:1.3' r:.2 b4:.5. c#5:1.3' r:.2 c#5:.5.",
        "d4:1.3' r:.2 e4:.5. e4:1.3' r:.2 f#4:.5.",
        "g3:1.3' r:.2 g3:.5. a3:1.3' r:.2 a3:.5.",
    )
    tutti(
        3,
        "d5:1.3' r:.2 d5:.5. e5:1.3' r:.2 e5:.5.",
        "f#4:1.3' r:.2 g4:.5. g4:1.3' r:.2 a4:.5.",
        "b3:1.3' r:.2 b3:.5. c#4:1.3' r:.2 c#4:.5.",
    )
    play(
        "cellos",
        "mp d3:.5. a3. a3. b3. d3. a3. f#3. d3. | g3:1 f#3 e3 e3:.9 r:.1 | d3:1 b2 g2:.5. e3. a2:.9 r:.1",
        4,
    )
    play("violas", "p d4:2 a3:1.8 r:.2 | d4:1 d4 b3 b3:.9 r:.1 | a3:1 b3 b3 a3:.9 r:.1", 4)
    play("violins", "p < f#4:2 > a4:1.8 r:.2", 4)
    tutti(
        9,
        "b4:.5. c5. d5. c5. b4:1.9' r:.1",
        "d4:.5. f#4. g4. a4. d4:1.9' r:.1",
        "g3:.5. a3. b3. a3. g3:1 g3:.5. a3.",
        "mp",
    )
    play("cellos", "mp d3:1 d3:.5. d3. g3:1 a3 | b3:.5. d3. g3. c3. d3. e3. f#3. d3.", 7)
    play("violas", "p a3:1.8 r:.2 d4:1 e4:.9 r:.1 | d4:1 c4 a3 a3:.9 r:.1", 7)
    play("cellos", "mp c3:1 b2 a2:.5. c3. d3. d3. | g3. g2. d3. d3. g3:1 a3 | b3:1 c4 d4 d3:.9 r:.1", 10)
    play("violas", "p e4:1 d4 e4 d4:.9 r:.1 | d4:1.8 r:.2 d4:1 e4:.9 r:.1 | d4:1 e4 a3 a3:.9 r:.1", 10)
    play("violins", "pp < g4:1 g4 f#4:1.8 r:.2", 12)
    tutti(
        13,
        "r:.5 d5. b4:1.8 r:.2 b4:.9 r:.1",
        "r:.5 g4. d4:1.8 r:.2 d4:.9 r:.1",
        "r:.5 g3. g2:1.8 r:.2 b2:.9 r:.1",
    )
    tutti(
        14,
        "r:.5 c5. g4:1.8 r:.2 a4:.9 r:.1",
        "r:.5 g4. e4:1.8 r:.2 c#4:.9 r:.1",
        "r:.5 c4. c3:1.8 r:.2 a2:.9 r:.1",
        "mp",
    )
    tutti(
        15,
        "r:.5 b4. f#4:.9 r:.1 b4:1 a4:.9 r:.1",
        "r:.5 f#4. d#4:.9 r:.1 e4:1 b3:.9 r:.1",
        "r:.5 b3. b2:.9 r:.1 g3:1 d#3:.9 r:.1",
        "mp",
    )
    play("cellos", "mp e3:1 f#3 g3 d#3 | e3 f#3 g3 b2:.9 r:.1", 16)
    play("violas", "p b3:1 b3 b3 b3 | < b3 b3 > b3 b3:.9 r:.1", 16)
    tutti(
        18,
        "g4:.5. a4. b4. c5. b4:1.2' r:.3 g4:.5.",
        "b3:.5. d#4. e4. f#4. b3:1.2' r:.3 b3:.5.",
        "e3:.5. f#3. g3. a3. e3:1 e3:.5. g3.",
    )
    play("cellos", "mp a3:1 g3 f#3:.5. e3. d#3. b2. | e3:1 b2 e3:.9 r:.1 g3:.9 r:.1", 19)
    play("violas", "p c4:1 b3 c4 b3:.9 r:.1 | b3:1.8 r:.2 b3:.9 r:.1 e4:.9 r:.1", 19)
    tutti(
        21,
        "r:.5 e5. c#5:1.8 r:.2 c#5:.9 r:.1",
        "r:.5 a4. e4:1.8 r:.2 f#4:.9 r:.1",
        "r:.5 a3. a2:1 f#2 a2:.9 r:.1",
        "mf",
    )
    tutti(
        22,
        "r:.5 f#5. d5:1.8 r:.2 b4:.9 r:.1",
        "r:.5 b4. f#4:1.8 r:.2 g4:.9 r:.1",
        "r:.5 b3. b2:1 g2 b2:.9 r:.1",
        "mf",
    )
    play(
        "cellos",
        "mf c#3:1.9 r:.1 f#3:.9 r:.1 f#2:.5. d3. | mp e3:1 d3 c#3 b2 | e3:1 f#3 g3 e3:.9 r:.1 | f#3:1.8 r:.2 g3:1 d3 | e3 b2 d3:.5. e3. f#3:.9 r:.1",
        23,
    )
    play(
        "violas",
        "mp g4:1.9 r:.1 f#4:.9 r:.1 c#4:.5. r | p c#4:1 b3 a#3 b3:.9 r:.1 | c4:1 c4 c4 c4:.9 r:.1 | c#4:1.8 r:.2 d4:1 b3 | b3 b3 b3 a#3:.9 r:.1",
        23,
    )
    play("violins", "pp < a#4:1.8 r:.2 b4:1.8 r:.2 | > b4:1 f#4 f#4 f#4:.9 r:.1", 26)
    tutti(
        28,
        "d5:.5. e5. f#5. e5. d5:1.2' r:.3 d5:.5.",
        "f#4:.5. a#4. b4. c#5. f#4:1.2' r:.3 f#4:.5.",
        "b2:.5. c#3. d3. c#3. b2:1 b2:.5. d3.",
    )

    # It goes round the keys, and the strings only say where it is
    play(
        "cellos",
        "mp e3:1 d3 c#3:.5. b2. a#2. f#2. | b2:3.8 r:.2 | b2:1.8 r:.2 e3:1.8 r:.2 | e3:1.8 r:.2 g#2:1 e3 | a2:1.8 r:.2 a2 r",
        29,
    )
    play(
        "violas",
        "pp < e4:1 f#4 e4 c#4 | p d4:1.8 r:.2 d#4:1.8 r:.2 | d#4:1 f#4 e4:1.8 r:.2 | e4:3.8 r:.2 | e4:3.8 r:.2",
        29,
    )
    play(
        "violins",
        "pp f#4:1.8 r:.2 < b4:1.8 r:.2 | p b4:1.8 r:.2 b4:1.8 r:.2 | b4:3.8 r:.2 | c5:1.8 r:.2 c#5:1.8 r:.2",
        30,
    )
    play("cellos", "mp a2:1.8 r:.2 d3:1.8 r:.2 | d3:1.8 r:.2 g2:1.8 r:.2", 34)
    play("violas", "p < e4:1.8 r:.2 d4:1.8 r:.2 | d4:1.8 r:.2 d4:1.8 r:.2", 34)
    play("violins", "p < a4:1.8 r:.2 a4:1.8 r:.2 | a4:1.8 r:.2 b4:1.8 r:.2", 34)
    # The two voices fall together, a third apart: under them, long notes that fall too
    play(
        "cellos",
        "mf g3:1 c3 e3 c3:.9 r:.1 | d3:1 b2 c3 a2:.9 r:.1 | b2:1 g2 a2 f#2:.9 r:.1 | g2:1 e3 c3 d3:.9 r:.1 | g2:1 d3 g3 d3:.9 r:.1",
        36,
    )
    play(
        "basses",
        "mp g2:1 c2 e2 c2:.9 r:.1 | d2:1 b1 c2 a1:.9 r:.1 | b1:1 g1 a1 f#1:.9 r:.1 | g1:1 e2 c2 d2:.9 r:.1 | g1:1 d2 g2 d2:.9 r:.1",
        36,
        level=0.5,
    )
    play(
        "violas",
        "mp d4:1 e4 e4 e4:.9 r:.1 | d4:1 d4 e4 c4:.9 r:.1 | d4:1 d4 c4 c4:.9 r:.1 | d4:1 e4 e4 d4:.9 r:.1 | p d4:1 a3 d4 a3:.9 r:.1",
        36,
    )
    play("cellos", "mp g3:1 f#3 d3 b2:.9 r:.1 | g3:.5. b2. c3. d3. g3. b2. c3. d3.", 41)
    play("violas", "p d4:1 d4 a3 b3:.9 r:.1 | d4:1 c4:.5. a3. d4:1 c4:.5. a3.", 41)

    # Home
    tutti(
        43,
        "b4:.5. c5. d5. c5. b4:1.2' r:.3 g4:.5.",
        "d4:.5. f#4. g4. a4. d4:1.2' r:.3 d4:.5.",
        "g3:.5. a3. b3. a3. g3:1.2' r:.3 b2:.5.",
    )
    tutti(44, "c5:1 b4 a4 a4:.9 r:.1", "e4:1 d4 e4 d4:.9 r:.1", "c3:1 b2 a2 d3:.9 r:.1")
    tutti(
        45,
        "b4:1.3' r:.2 d5:.5. c5:1.3' r:.2 e5:.5.",
        "d4:1.3' r:.2 g4:.5. g4:1.3' r:.2 a4:.5.",
        "g2:1.3' r:.2 g3:.5. c3:1.3' r:.2 a3:.5.",
    )
    play(
        "cellos",
        "mp < d3:1.8 r:.2 e3:1.8 r:.2 | mf f#3:1.8 r:.2 g3:1 d3:.9 r:.1 | g3:1 g2 g2:.5. f#2. d2. g2.",
        46,
    )
    play(
        "violas",
        "mp < a3:1.8 r:.2 b3:1.8 r:.2 | mf c4:1.8 r:.2 d4:1 c4:.9 r:.1 | b3:1.8 r:.2 b3:1 a3:.5. b3.",
        46,
    )
    play(
        "violins",
        "p < d5:1.8 r:.2 b4:1.8 r:.2 | mf d5:1.8 r:.2 g4:1 a4:.9 r:.1 | g4:1.8 r:.2 g4:1 f#4:.5. g4.",
        46,
    )
    play("violins", "mf > b4:3.4 r:.6", 49)
    play("violas", "mf > d4:3.4 r:.6", 49)
    play("cellos", "mf > g2:3.4 r:.6", 49)
    play("basses", "mp > g1:3.4 r:.6", 49)

    joined(s)
    s.trim |= {"harpsichord": 0, "violins": -2, "violas": -1, "cellos": 0, "basses": -6}
