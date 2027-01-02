"""A bassoon and a harp, at night: so begins the most famous aria of the opera, and the directors of the theatre thought it was madness to put it in a comedy.

Who plays, and why: what Donizetti wrote. Bassoon: the tune of the introduction, before the voice. Harp: the left hand of the reduction, whole. Violins, violas,
cellos and basses, plucked: the chords that only mark the beat. Clarinet: the short sighs between one phrase and another, and the sixths when it turns to major.
An oboe in the second verse, where the reduction asks for two octaves. The violas hold very softly under the major."""

from bt.hands import Hands, alone, brief, gathered, gently, line, within
from bt.reband import joined

HALL = 2.3
LOUDNESS = -21


def write(s, p):
    h = Hands(p)
    s.add("harp", within(h("lh"), 33, 88), 0.5)
    s.add("bassoon", line(h("rh", a=0, b=5, level=1.3), 0))
    rest = h("rh", a=5, b=25) + h("rh", a=30, b=40) + h("rh", a=41)
    s.add("clarinet", within(alone(rest), 55, 84))
    chords = alone(rest, False)
    s.add("violins_pizz", brief(within(line(chords, -1), 57, 84)))
    s.add("violas_pizz", brief(within(line(chords, 0, 1), 50, 74)))
    s.add("oboe", within(line(h("rh", a=25, b=30) + h("rh", a=40, b=41), 0), 62, 84))
    bass = [n for n in line(h("lh", a=13), 0) if n[0] % 1.5 < 0.01]
    s.add("cellos_pizz", brief(within(bass, 36, 55), 1))
    for a, b in ((20, 24), (37, 44)):
        pad = gathered(h("lh", a=a, b=b, level=0.7), 1.5)
        s.add("violas", within(line(pad, 1), 52, 64))
    joined(s, "violas")
    gently(s, "violas")
    s.trim |= {"harp": 0, "bassoon": -1, "clarinet": -3, "oboe": -4, "violins_pizz": -2, "violas_pizz": -2, "cellos_pizz": -1, "violas": -4}
