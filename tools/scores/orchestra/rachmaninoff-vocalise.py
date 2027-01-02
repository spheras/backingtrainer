"""A song with no words, on one vowel. He did not say what it was about, and nobody has needed it since.

Who plays, and why. Rachmaninoff orchestrated it himself: violins on the tune, and the rest for a small orchestra. Violins: here they have the second voice, the one
that in the song is the right hand of the piano and talks with the tune; when it comes back at the end, they have the tune and the flute flies over them.
Violas and cellos: the chords, held, that change a note at a time. Basses: the steps that go down. Clarinet: the inner voice of the left hand. Oboe: it goes in with the violins where everything presses
forward. Horn: the middle of the chord in the loud places."""

from bt.hands import Hands, besides, gathered, gently, line, steady, within
from bt.reband import joined

HALL = 2.8
LOUDNESS = -22


def write(s, p):
    h = Hands(p)
    rh, lh = h("rh"), h("lh")
    s.add("violins", within(besides(p, line(rh, -1)), 57, 82))
    s.add("violas", steady(within(line(rh, 0), 53, 74)))
    s.add("clarinet", steady(within(line(h("lh", level=0.6), -1), 53, 65)))
    s.add("cellos", steady(within(line(lh, 0), 36, 60)))
    s.add("basses", within([n for n in line(h("lh", level=0.8), 0) if n[2] < 48], 28, 43))
    for a, b in ((33, 41), (46, 54), (59, 66)):
        s.add("oboe", steady(within(besides(p, line(h("rh", a=a, b=b, level=0.8), -1)), 62, 82)))
        s.add("horn", within(line(gathered(h("lh", a=a, b=b, level=0.8), 2, h.end), -1), 53, 67))
    joined(s, "violins", "violas", "cellos", "basses", "clarinet", "oboe", "horn", most=8)
    gently(s, "violins", "violas", "cellos", "basses", "clarinet", "oboe", "horn")
    s.trim |= {"violins": -2, "violas": -2, "cellos": 0, "basses": -4, "clarinet": -6, "oboe": -9, "horn": -8}
