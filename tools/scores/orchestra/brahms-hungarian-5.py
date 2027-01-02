"""A café in Vienna with a band from Hungary: they hurry, they stop in the air, they look at you, and off they go.

Who plays, and why. It was written for four hands, and it has been played by orchestras for a century and a half, in this very key. Violins and violas, short: the
blow after the beat, as the fiddlers of those bands do it. Cellos and basses, plucked: the beat. Clarinet: the other singer of such a band; it has the tune while
the flute rests. Triangle and tambourine: the part in major, which is for dancing."""

from bt.hands import Hands, besides, brief, gently, line, within

HALL = 1.7


def write(s, p):
    h = Hands(p)
    for k in range(len(h.starts)):
        tune, late = h("rh", 0, k, k + 1), h("rh", 1, k, k + 1)
        if late:
            s.add("clarinet", within(line(besides(p, tune), -1), 57, 82))
        chords = late or besides(p, tune)
        s.add("violins_short", brief(within(line(chords, -1), 57, 84)))
        s.add("violas_short", brief(within(line(chords, 0, 1), 50, 74)))
        if 64 <= k < 92 and h.loud(h.at(k)) > 0.45:  # in major, and only where they run
            s.beat("triangle", "x.x.", k, 1, level=0.35)
            s.beat("tambourine", ".x.x", k, 1, level=0.35)
    low = h("lh")
    s.add("cellos_pizz", brief(within(line(low, -1), 36, 60), 1))
    s.add("basses_pizz", brief(within(line(low, 0), 28, 45), 1))
    gently(s, "clarinet")
    s.trim |= {
        "violins_short": -2, "violas_short": -2, "cellos_pizz": 1, "basses_pizz": -2, "clarinet": -4, "triangle": -6, "tambourine": -5,
    }  # fmt: skip
