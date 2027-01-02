"""Four dancers hold hands crossed, and none of them may move her head. Under them a bassoon walks on tiptoe and does not let them breathe.

Who plays, and why: what Tchaikovsky wrote. Bassoon: the quavers that do not stop, in its low register, which is half of the joke. Clarinets: the second voice, a
sixth under the tune, where he has the oboes in pairs. Strings, plucked: the points between one step and another."""


from bt.hands import brief, line, moments, moved, within

HALL = 1.6


def write(s, p):
    walk, pair = [], []
    for v in moments(p.notes_of()):
        k, q = int((v[0][0] + 1e-6) // 4), round(v[0][0] % 4, 3)
        if k < 9 or 25 <= k < 33:  # the bass goes G D G D, and A where the phrase holds
            want = None
            if q in (2.75, 2.875):
                pass
            elif q % 1 == 0:
                want = next((n for m in (67, 69) for n in v if n[2] == m and n[1] < 1), None)
            else:
                want = next((n for n in v if n[2] == 74), v[0] if len(v) == 1 else None)
            if want is None and len(v) == 1 and q not in (2.75, 2.875):
                want = v[0]
            rest = list(v)
            if want is not None:
                walk.append(want)
                rest.remove(want)
            pair += rest
        elif len(v) == 1:
            walk += v
        else:
            pair += v
    s.add("bassoon_short", brief(within(moved(walk, -24), 40, 62)), 0.5)
    s.add("cellos_pizz", brief(within(moved([n for n in walk if n[0] % 1 < 0.01], -24), 38, 60)), 0.45)
    s.add("basses_pizz", brief(within(moved([n for n in walk if n[0] % 2 < 0.01], -36), 28, 45)), 0.35)
    low = [[n[0], n[1] if n[1] > 1 else min(n[1], 0.4), n[2], "" if n[1] > 1 else "."] for n in pair]
    s.add("clarinet", within(low, 58, 82), 0.38)
    points = [n for n in pair if 36 <= n[0] < 100 or n[0] >= 132]
    s.add("violins_pizz", brief(within(line(points, -1), 60, 84)), 0.42)
    s.add("violas_pizz", brief(within(line(points, 0), 55, 76)), 0.4)
    s.play("violins_pizz", "f r:1 [g4 d5]:.5 r:2.5", 37)
    s.trim |= {"bassoon_short": 0, "cellos_pizz": 0, "basses_pizz": -4, "clarinet": -4, "violins_pizz": -1, "violas_pizz": -2}
