"""She spins at the door of a hut and waits. She sings that he will come back; then she hums, and for a moment it is a dance; and she goes on waiting.

Who plays, and why: the small orchestra that Grieg asks for. Violins and violas: the chord after each beat. Cellos and basses: the long notes of the north.
Harp: the dance in major, and the high chords that close each verse. Clarinet and horn: the line that goes down by semitones in the middle of the verse. At the
beginning, and at the end, she is alone."""

from bt.hands import Hands, gently, line, marked, moved, within
from bt.reband import joined

HALL = 2.5
LOUDNESS = -21


def write(s, p):
    h = Hands(p)
    for a, b in ((7, 20), (36, 53)):  # each verse
        up = h("rh", a=a, b=b)
        high = {round(n[0], 2) for n in up if n[2] > 79}
        s.add("harp", marked([n for n in up if round(n[0], 2) in high], "!"))
        up = [n for n in up if round(n[0], 2) not in high]
        s.add("violins", within(line(up, -1), 57, 76))
        s.add("violas", within(line(up, 0), 53, 72))
    for a in (14, 47):
        s.add("clarinet", [[*n[:3], n[3], n[4] * 0.8, n[5] * 0.8] for n in within(line(h("rh", 0, a, a + 2), -1), 60, 76)])
        s.add("horn", [[*n[:3], n[3], n[4] * 0.8, n[5] * 0.8] for n in within(line(h("lh", a=a, b=a + 4), -1), 50, 67)])
    for a, b in ((21, 36), (55, 70)):  # the dance
        s.add("harp", marked(h("rh", a=a, b=b, level=1.1), "!"))
        s.add("violas", within(line(h("rh", a=a, b=b, level=0.6), 0), 55, 72))
    for a, b in ((4, 7), (20, 21), (54, 55)):
        s.add("harp", marked(h("rh", a=a, b=b), "!"))
    s.add("harp", marked(h("rh", a=70), "!"))
    low = h("lh")
    s.add("cellos", within(line(low, -1), 40, 62))
    s.add("basses", within(moved([n for n in line(low, 0) if n[1] >= 1.9 and n[2] <= 50], -12), 28, 45))
    joined(s, "cellos", "basses", "horn", "violins", "violas", most=8)
    gently(s, "cellos", "basses", "horn", "clarinet", "violins", "violas")
    s.trim |= {"harp": -1, "violins": -3, "violas": -2, "cellos": 0, "basses": -5, "clarinet": -7, "horn": -7}
