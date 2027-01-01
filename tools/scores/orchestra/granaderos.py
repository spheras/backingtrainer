"""The British Grenadiers: the tallest of the regiment, with a tall hat as well, who marched in front. Fife and drum are enough for it; but it is also what the band plays on the lawn on Sundays, and there everybody has come.

Who plays, and why. Snare and bass drum: the drums that go with every fife. Short bassoon: the smallest grenadier, who takes two steps for each one. Plucked strings: the ladies on the lawn. Tuba: the biggest hat.
Horns, trombones and trumpet: the Sunday band. Piano, violins, violas and cellos: the lawn. Clarinet: a boy who marches beside them. Cymbal: once."""

from bt.patterns import patterns

HALL = 1.7
LOUDNESS = -19.5
ROUND = (36, 4)
WHY = "It is a march, and it is played for as long as the road is. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": ("g2 d3 | g2 d3 | g2 d3 | g2", "b3 a3 | b3 a3 | b3 a3 | g3", "d4 c4 | d4 c4 | d4 c4 | b3"),
        "b": ("g2 | b2 | c3 g2 | g2 d3", "b3 | d4 | e4 d4 | b3 a3", "g4 | g4 | g4 | d4 c4"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: the drums
    s.beat("snare_tap", "o...o...o.ooo...", 0, 2, level=0.13)
    s.beat("bass_drum", "o...o...", 0, 12, level=0.15)
    p("bassoon_short", "r:4 | r:4 | p g2:1. d3. g2. d3. | > d3. a2. d3. r", 0, level=0.4)

    # 4-11: fife and drum
    s.beat("snare_tap", "o.ooo.oo", 4, 8, level=0.12)
    feet("bassoon_short", 4, 12, 0.38)
    off("violas_pizz", 8, 12, 0.36)

    # 12-19: the ladies on the lawn
    feet("cellos_pizz", 12, 20, 0.44)
    off("violas_pizz", 12, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.36)
    p("clarinet", "r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:3 p (b4:.5 > d5:.4) r:.1", 12, level=0.24)
    strings(12, "ba", ("violins",))

    # 20-27: the Sunday band
    feet("tuba", 20, 28, 0.36)
    off("violas_pizz", 20, 28, 0.38)
    hold("horn", 20, "b3 a3 | b3 a3 | b3 a3 | b3 | b3 a3 | b3 a3 | b3 a3 | b3", "ppp", "p", 0.4)
    hold("trombone", 20, "g3 f#3 | g3 f#3 | g3 f#3 | g3 | g3 f#3 | g3 f#3 | g3 f#3 | g3", level=0.3)
    s.beat("snare_tap", "o.ooo.oo", 20, 8, level=0.12)
    s.beat("bass_drum", "o...o...", 20, 8, level=0.15)

    # 28-35: and all together
    feet("piano", 28, 35, 0.5, "mp")
    off("piano", 28, 35, 0.4, "mp")
    feet("basses_pizz", 28, 35, 0.48, "mp")
    strings(28, "ba", ("violins", "violas", "cellos"), "pp", "mf")
    hold("horn", 28, "b3 | b3 | c4 b3 | b3 a3 | b3 a3 | b3 a3 | b3 a3 | b3", "pp", "mp")
    p("trumpet", "r:3 p g4:.5. b4. | d5:.7. r:3.3", 27, level=0.2)
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 35, level=0.46)
    s.beat("snare_tap", "x.ooo.oo", 28, 7, level=0.15)
    s.beat("bass_drum", "x...o...", 28, 7, level=0.17)
    s.beat("crash", "x.......", 28, 1, level=0.11)

    # 36-39: behind the trees
    s.beat("snare_tap", "o.ooo.oo", 36, 2, level=0.07)
    s.beat("bass_drum", "o...o...", 36, 3, level=0.1)
    p("bassoon_short", "p c3:1. g2. c3. g2. | g2. d3. g2. d3. | > d3. a2. d3. r | pp g2. r:3", 36, level=0.34)
    p("clarinet", "r:4 | r:1 p (b4:.5 d5 > g4:1.4) r:.6 | r:4 | r:4", 36, level=0.24)

    s.trim |= {"violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trombone": -4, "trumpet": -5, "tuba": -4, "bassoon_short": -7, "clarinet": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.25), (11, 1.2), (12, 1), (19, 1), (20, 0.98), (27, 0.95), (28, 0.6), (35, 0.6), (36, 1.1), (39, 1.1)])  # fmt: skip
