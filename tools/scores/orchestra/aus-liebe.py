"""Everything stops. No strings, no organ, no ground under the feet: a flute, a voice, and two low oboes that count the steps.

Who plays, and why. Bach took the bass away from this aria on purpose, and it is not given back to it here. Two clarinets: the steps of his two *oboi da caccia*,
short and even; those instruments are not among our sounds, and the clarinet is who comes nearest to their darkness. Oboe: the line of the soprano, that
begins at the fourteenth bar: nobody among our sounds sings, and the oboe is the voice that Bach puts beside hers in so many arias."""

from bt.hands import gently, moments
from bt.reband import joined

HALL = 2.8
LOUDNESS = -22


def write(s, p):
    steps, voice = [], []
    for v in moments(p.notes_of()):
        bar, q = int(v[0][0] // 3), round(v[0][0] % 3, 3)
        sung = (bar, q) >= (13, 0) and (bar, q) < (34, 0) or (34, 1) <= (bar, q) < (61, 0)
        if sung and len(v) != 2:
            voice.append(v[-1])
            v = v[:-1]
        steps += v
    s.add("clarinet", [[n[0], min(n[1], 0.72), n[2] if n[2] >= 52 else n[2] + 12, ""] for n in steps], 0.34)
    s.add("oboe", [[n[0], n[1], n[2] if n[2] >= 60 else n[2] + 12, ""] for n in voice], 0.42)
    joined(s, "oboe", most=6)
    gently(s, "oboe", rest=0.4)
    s.trim |= {"clarinet": 0, "oboe": -2}
