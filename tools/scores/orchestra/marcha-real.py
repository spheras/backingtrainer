"""Royal March: it is a march for grenadiers, of a book of 1761, and it is played here at the step at which one walks with a tall hat. First only the drums and two
bassoons, as in a courtyard early in the morning; then the strings of a chapel; and at the repeat the whole guard, without any hurry and without any shouting.

Who plays, and why. Side drum: the book was for drums and fifes, and the fife is whoever plays the tune. Bassoons: with oboes and horns they were the band of a
regiment then. Oboe: the one that answers. Plucked and short strings: the steps. Violins and violas: the chapel of the palace. Horns, trombones and timpani: the guard, at the
repeat. Piano: the ground under all of them."""

from bt.band import legato

HALL = 2.1
LOUDNESS = -21
ROUND = (34, 2)
WHY = "It is a march, and lasts as long as whoever arrives needs. The two bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "D": ("d3", "a2", "[f#3 a3 c4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "E": ("e3", "b2", "[g3 b3 e4]"),
    "B": ("b2", "d3", "[g3 b3 d4]"),
}
# A chord for each beat
TUNE = "GGGG DDGG GDGB DDDD GGGG DDGG GDGB DDDD GGDD GGDD GDGG GDGG GGDD EEDD GDGB CDGG".split()


def write(s, _):
    p = s.play
    bars = " | ".join

    def step(inst, a, b, level, dyn="p"):
        deep = {"d3": "d2", "e3": "e2"} if "basses" in inst else {}
        out = []
        for w in TUNE[a - 2 : b - 2]:
            n = [V[c][1] if k % 2 and c == w[k - 1] else V[c][0] for k, c in enumerate(w)]
            out.append(" ".join(f"{deep.get(x, x)}:1." for x in n))
        p(inst, f"{dyn} " + bars(out), a, level=level)

    def after(inst, a, b, level, dyn="p"):
        cut = (lambda c: "[" + c.split(" ", 1)[1]) if "violins" in inst else str
        p(inst, f"{dyn} " + bars(" ".join(f"r:.5 {cut(V[c][2])}:.5." for c in w) for w in TUNE[a - 2 : b - 2]), a, level=level)  # fmt: skip

    # 0-1: a courtyard
    s.beat("snare_tap", "o.o.o.o.o.ooo.o. o.o.o.o.o.ooooo.", 0, 2, level=0.24)
    p("bassoon", "r:4 | p d3:.5. d3. f#3. a3. d3:1. r", 0, level=0.4)

    # 2-9: the steps
    step("cellos_pizz", 2, 10, 0.46)
    after("violas_pizz", 2, 10, 0.34)
    p("bassoon", legato("ppp < g2:4 | > d3:2 g2:1.7 r:.3 | ppp < g2:2 b2 | > d3:3.6 r:.4 | ppp < g3:4 | > f#3:2 g3:1.7 r:.3 | ppp < g3:2 d3 | > d3:3.6 r:.4"), 2)  # fmt: skip
    s.beat("snare_tap", "o.o.o.o.o.ooo.o.", 2, 8, level=0.16)

    # 10-17: the chapel
    step("cellos_pizz", 10, 18, 0.42)
    step("basses_pizz", 10, 18, 0.4)
    p("violins", legato("ppp < b4:2 a4 | > g4:2 f#4:1.7 r:.3 | ppp < b3:1 c4 d4:2 | > d4:1 c4 b3:1.7 r:.3 | pp < g4:2 f#4~ | > f#4:1 g4 f#4:1.7 r:.3 | pp < d4:1 f#4 g4:2 | > e4:1 f#4 d4:1.7 r:.3"), 10)  # fmt: skip
    p("violas", legato("ppp < d4:2 f#3 | > b3:2 a3:1.7 r:.3 | ppp < g3:1 a3 b3:2 | > b3:1 a3 g3:1.7 r:.3 | pp < d4:2 c4 | > b3:2 a3:1.7 r:.3 | pp < b3:1 a3 b3:2 | > g3:1 a3 b3:1.7 r:.3"), 10)  # fmt: skip
    p("oboe", legato("r:4 | r:2.5 ppp < a4:.5 > f#4:.8 r:.2 | r:4 | r | r | r | ppp < d4:2 g4 | > c5:1 a4 g4:1.7 r:.3"), 10, level=0.34)  # fmt: skip

    # 18-25: the guard comes out
    step("cellos_short", 18, 26, 0.48)
    step("basses_short", 18, 26, 0.44)
    step("bassoon_short", 18, 26, 0.4)
    after("violas_short", 18, 26, 0.4)
    after("piano", 18, 26, 0.36)
    step("piano", 18, 26, 0.44)
    p("horn", legato("ppp < b3:4 | pp > c4:2 b3:1.7 r:.3 | ppp < b3:1 c4 d4:2 | pp > a3:3.6 r:.4 | pp < d4:4 | p > c4:2 b3:1.7 r:.3 | pp < b3:1 c4 d4:2 | p > c4:3.6 r:.4"), 18)  # fmt: skip
    s.beat("snare", "x.o.x.o.x.ooo.o.", 18, 8, level=0.3)

    # 26-33: all of it
    step("piano", 26, 34, 0.5, "mp")
    after("piano", 26, 34, 0.42, "mp")
    step("cellos_short", 26, 34, 0.48, "mp")
    step("basses_short", 26, 34, 0.48, "mp")
    after("violas_short", 26, 34, 0.42, "mp")
    p("violins", legato("p < b4:2 c5 | mp > b4:2 a4:1.7 r:.3 | p < b4:1 c5 d5:2 | mp > d5:1 c5 b4:1.7 r:.3 | p < g4:2 f#4 | mp > g4:2 a4:1.7 r:.3 | p < b4:1 a4 g4:2 | mp > e4:1 f#4 d4:1.7 r:.3"), 26)  # fmt: skip
    p("violas", legato("p < d4:2 f#4 | mp > d4:2 f#4:1.7 r:.3 | p < g4:1 f#4 g4:2 | mp > d4:3.6 r:.4 | p < d4:2 c4 | mp > b3:2 d4:1.7 r:.3 | p < d4:1 c4 b3:2 | mp > g3:1 a3 b3:1.7 r:.3"), 26)  # fmt: skip
    p("horn", legato("pp < d4:2 a3 | p > b3:2 d4:1.7 r:.3 | pp < d4:4~ | p > d4:3.6 r:.4 | pp < b3:2 a3 | p > b3:2 a3:1.7 r:.3 | pp < d4:1 c4 b3:2 | p > c4:2 b3:1.7 r:.3"), 26)  # fmt: skip
    p("trombone", legato("pp < g3:2 d3 | p > g3:2 d3:1.7 r:.3 | pp < g3:1 a3 g3:2 | p > g3:1 f#3 g3:1.7 r:.3 | pp < g3:2 d3 | p > e3:2 f#3:1.7 r:.3 | pp < g3:1 f#3 g3:2 | p > e3:1 d3 g3:1.7 r:.3"), 26)  # fmt: skip
    p(
        "timpani",
        "mp " + bars(["g2:1 r d2 r", "g2:1 r d2 r", "g2:1 r g2 r", "g2:1 d2 g2 r"] * 2),
        26,
        level=0.36,
    )
    s.beat("snare", "x.o.x.o.x.ooo.o.", 26, 7, level=0.34)
    s.beat("crash", "x...", 26, 1, level=0.14)

    # 34-35: and stands still
    for inst, one, two in (("piano", "[g1 g2 g3 b3 d4]", "[d2 d3 f#3 a3 c4]"), ("violins_short", "[b3 d4 g4]", "[a3 c4 f#4]"), ("violas_short", "[g3 b3 d4]", "[f#3 c4]"), ("cellos_short", "g2", "d3"), ("basses_short", "g1", "d2"), ("bassoon_short", "g2", "d3"), ("trombone_short", "[g2 d3]", "[d3 f#3]")):  # fmt: skip
        p(inst, f"mp {one}:1. {one}:.5. {one}. {two}:1. {two}. | {one}:1. r:3", 34, level=0.5)
    p("timpani", "mp g2:1 g2 d2 d2 | g2:1 r:3", 34, level=0.4)
    s.beat("snare", "x.o.x.o.x.o.x.o. | x...............", 34, 2, level=0.3)

    s.trim |= {"violas_pizz": -1, "cellos_pizz": -3, "basses_pizz": -5, "oboe": -7, "violins": -4, "violins_short": -7, "violas": -1, "bassoon": -3, "bassoon_short": -9, "horn": -2, "trombone": -1, "trombone_short": -12, "timpani": -4, "snare": 4}  # fmt: skip
    s.dynamics([(0, 1), (9, 1), (10, 0.9), (17, 0.9), (18, 1.5), (23, 1.5), (25, 0.95), (26, 0.75), (31, 0.72), (33, 0.5), (34, 0.5), (35, 0.5)])  # fmt: skip
