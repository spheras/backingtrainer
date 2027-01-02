"""A gavotte on a stage, with wigs: on tiptoe, then with the whole heel, then two bassoons that laugh, and on tiptoe again.

Who plays, and why: the orchestra of a French opera of 1786. Violins, violas, cellos and basses, plucked: the chords after the beat. With the bow, and short,
where the dance steps harder. Horns: two notes held in the middle, as the horns of that time could. Bassoons: the low line of the trio, which hops from one note
to another; they are the clowns of that orchestra."""

from bt.hands import Hands, line, moved, within

HALL = 1.8


def write(s, p):
    h = Hands(p)
    for a, b in ((0, 24), (40, 44), (48, 52), (56, 72)):
        rh, lh = h("rh", a=a, b=b), h("lh", a=a, b=b)
        s.add("violins_pizz", within(line(rh, -1, -2), 57, 86))
        s.add("violas_pizz", within(line(rh, 0), 50, 74))
        if a not in (40, 48):
            s.add("cellos_pizz", within(line(lh, -1), 36, 64))
            s.add("basses_pizz", within(moved(line(lh, 0), -12), 28, 45))
    for a, b in ((24, 40), (44, 48), (52, 56)):
        rh, lh = h("rh", a=a, b=b), h("lh", a=a, b=b)
        s.add("violins_short", within(line(rh, -1, -2), 57, 84))
        s.add("violas_short", within(line(rh, 0), 50, 74))
        s.add("cellos_short", within(line(lh, -1), 36, 64))
        s.add("basses_short", within(moved(line(lh, 0), -12), 28, 45))
    for a in (40, 48):
        s.add("bassoon_short", within(line(h("lh", a=a, b=a + 4, level=1.2), 0), 36, 64))
    for a in (24, 32):
        s.play("horn", "p < (d4:4 | mp a3:3.6)' r:.4 | < (d4:2 e4:2 | > d4:1 e4:1.6)' r:1.4", a)
    s.trim |= {
        "violins_pizz": 0, "violas_pizz": 0, "cellos_pizz": 1, "basses_pizz": -3, "violins_short": -5, "violas_short": -4, "cellos_short": -4,
        "basses_short": -5, "horn": -8, "bassoon_short": -6,
    }  # fmt: skip
