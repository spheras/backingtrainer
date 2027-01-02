"""A flute and a harp alone in the middle of a whole orchestra that keeps quiet to hear them. In the middle it can bear it no more, and everybody dances; then it
keeps quiet again, and only one answers under the tune.

Who plays, and why. Harp: what Bizet wrote for it, and until the dance nobody
else. The middle, loud and proud: violins, violas, cellos, basses, horn, clarinet, timpani and a tambourine, which is of Provence. Cellos: the second tune, that is
born when the first one returns."""

from bt.hands import Hands, besides, brief, gently, line, within
from bt.reband import joined

HALL = 2.4
LOUDNESS = -20


def write(s, p):
    h = Hands(p)
    a, b = 42, 65
    for x, y in ((0, a), (b, 96)):
        s.add("harp", [n for n in h("rh", a=x, b=y) + h("lh", a=x, b=y) if 33 <= n[2] <= 90], 0.5)
    s.add("cellos", h("vc"))
    # The dance: the chords on each beat, with the bow; what the flute plays is left to the flute
    up, low = besides(p, h("rh", a=a, b=b)), h("lh", a=a, b=b)
    beats = [n for n in up if n[1] >= 0.9]
    s.add("violins_short", brief(within(line(beats, -1, -2), 62, 80), 0.75))
    s.add("clarinet", within(line([n for n in up if n[1] < 0.9 and n[0] % 0.5 < 0.01], -1), 62, 82))
    s.add("violas_short", brief(within(line(low, -1), 52, 72)))
    s.add("cellos_short", brief(within(line(low, 1), 38, 60)))
    s.add("basses_short", brief(within(line(low, 0), 28, 45)))
    s.add("horn_short", brief(within(line(low, -2), 52, 67)))
    for k in range(a, b):
        s.beat("tambourine", "x.xxx." if k % 2 == 0 else "x.x.x.", k, 1, level=0.4)
        if (k - a) % 4 in (0, 1):
            s.play("timpani", "mf ab2:1. r:2", k, level=0.5)
        if (k - a) % 4 == 2:
            s.play("timpani", "mf eb3:1. eb3:1. r:1", k, level=0.5)
    joined(s, "cellos")
    gently(s, "cellos", "clarinet")
    s.trim |= {
        "harp": 0, "cellos": -2, "violins_short": -4, "clarinet": -6, "violas_short": -2, "cellos_short": -2, "basses_short": -4, "horn_short": -6,
        "tambourine": -6, "timpani": -6,
    }  # fmt: skip
