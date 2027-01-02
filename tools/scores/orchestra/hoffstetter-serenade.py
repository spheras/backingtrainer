"""A serenade under a window: one sings, and the other three pluck, as if they had left their bows at home.

Who plays, and why: the three others of the quartet, and nobody else. Violins and violas: the quavers of the second violin and the viola, plucked, as the
quartet asks. Cellos: their own line, plucked too. A double bass joins them very softly in the loud bars, as when a serenade is played by a whole string orchestra."""

from bt.hands import Hands, line, moved, within

HALL = 1.9
LOUDNESS = -20.5


def write(s, p):
    h = Hands(p)
    rh, lh = h("rh"), h("lh")
    s.add("violins_pizz", within(line(rh, -1), 57, 86))
    s.add("violas_pizz", within(line([n for n in rh if n[2] < 67], 0), 50, 74))
    s.add("cellos_pizz", within(lh, 36, 64))
    for a, b in ((10, 21), (30, 37), (56, 72)):
        s.add("basses_pizz", within(moved(line(h("lh", a=a, b=b, level=0.7), 0), -12), 28, 45))
    s.trim |= {"violins_pizz": 0, "violas_pizz": 0, "cellos_pizz": 1, "basses_pizz": -4}
