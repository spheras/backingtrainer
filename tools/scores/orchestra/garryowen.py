"""Garryowen: in Limerick, the sons of the rich go out at night to break the lamps and sing this. Years later a regiment of horses learnt it and crossed half America with it, and by then the horses were the only ones who did not know where it came from.

Who plays, and why. Guitar: the tavern. Plucked cellos and violas: the boys, on tiptoe. Snare drum, with its edge: the lamps. Short bassoon: the night watchman, who is always late.
Violins: the street that wakes up. Trumpet, with its short notes, and timpani: the regiment. Horns, piano and plucked basses: the horses."""

from bt.patterns import patterns

HALL = 1.5
LOUDNESS = -20
ROUND = (68, 4)
WHY = "Its last bar hangs in the air, because it was made to begin again. The last note, where it comes to rest, and the four bars after it are of this arrangement and for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    a = {
        "cellos": "g2 | g2 d3 | g2 | a2 d3 | g2 | g2 | c3 g2 | a2 d3",
        "violas": "b3 | b3 a3 | b3 | c4 a3 | b3 | b3 | g3 b3 | c4 a3",
        "violins": "d4 | d4 c4 | d4 | e4 f#4 | d4 | d4 | e4 d4 | e4 f#4",
    }
    b = {
        "cellos": "g2 | g3 | c3 | c3 | g2 | g3 | c3 g2 | a2 d3",
        "violas": "b3 | b3 | g3 | g3 | b3 | b3 | g3 b3 | c4 a3",
        "violins": "g4 | g4 | e4 | e4 | g4 | g4 | e4 d4 | e4 f#4",
    }

    def strings(at, x, who, soft="ppp", loud="pp"):
        for inst in who:
            hold(inst, at, x[inst], soft, loud)

    # 0-3: the tavern
    feet("guitar", 0, 3, 0.44)
    off("guitar", 0, 3, 0.38)
    p("guitar", "> [d3 a3 c4 f#4]!:1.5 r:1.5", 3, level=0.44)

    # 4-19: on tiptoe
    feet("cellos_pizz", 4, 20, 0.44)
    off("violas_pizz", 4, 20, 0.38)
    feet("bassoon_short", 12, 20, 0.34)
    s.beat("snare_tap", "..x..x", 12, 8, level=0.14)

    # 20-35: the lamps
    feet("guitar", 20, 36, 0.42)
    off("guitar", 20, 36, 0.36)
    feet("basses_pizz", 20, 36, 0.4)
    strings(20, b, ("violins",))
    strings(28, b, ("violins", "violas"))
    s.beat("snare_tap", "x..x.x", 20, 16, level=0.16)

    # 36-51: the street that wakes up
    feet("cellos_pizz", 36, 52, 0.42)
    off("violas_pizz", 36, 52, 0.34)
    feet("basses_pizz", 36, 52, 0.38)
    strings(36, a, ("violins",))
    strings(44, a, ("violins", "violas", "cellos"))
    s.beat("tambourine", "..o..o", 44, 8, level=0.12)

    # 52-68: the regiment
    feet("piano", 52, 68, 0.48, "mp")
    off("piano", 52, 68, 0.38, "mp")
    feet("basses_pizz", 52, 68, 0.46, "mp")
    strings(52, b, ("violins", "violas", "cellos"), "pp", "mp")
    strings(60, b, ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 52, b["violas"], "pp", "p")
    hold("horn", 60, b["violas"], "pp", "p")
    call = "mp g4:.5. g4. g4. d5:1. r:.5"
    p("trumpet_short", f"{call} | r:3 | r:3 | r:3 | {call} | r:3 | r:3 | r:3", 60, level=0.24)
    p("timpani", "r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:1.5 mp d3:.5 d3 d3", 60, level=0.3)
    s.beat("snare_tap", "x.xx.x", 52, 16, level=0.18)
    p("piano", "mf [g2 d3 g3 b3]!:1.5 r:1.5", 68, level=0.5)
    p("timpani", "mp g2:1.5 r", 68, level=0.34)
    p("violins", "mp [b3 d4]:1. r:2", 68)

    # 69-72: only the horses know the way
    p("guitar", "p g2:1. r:.5 d3:1. r:.5 | g2:1. r:.5 d3:1. r:.5 | > d3:1. r:.5 a2:1. r:.5 | pp [g2 d3 g3 b3]!:2.5 r:.5", 69, level=0.42)  # fmt: skip
    s.beat("snare_tap", "x..x..", 69, 3, level=0.12)

    s.trim |= {"guitar": -10, "bassoon_short": -7, "trumpet_short": -8, "timpani": -4, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.15), (11, 1.1), (12, 1.05), (19, 1), (20, 0.86), (35, 0.85), (36, 0.9), (51, 0.82), (52, 0.64), (67, 0.62), (68, 0.54), (69, 1.1), (72, 1.1)])  # fmt: skip
