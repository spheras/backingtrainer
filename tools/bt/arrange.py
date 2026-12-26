"""Turns chords into parts for a small band. Every style is a function(piece) -> {instrument: [[q, dur, midi], ...]}"""

from collections import defaultdict


def near(prev, pcs, lo, hi):
    c = [x for x in range(lo, hi + 1) if x % 12 in pcs]
    return min(c, key=lambda x: (abs(x - prev), x))


def low(pc, floor):
    return floor + (pc - floor) % 12


class Pad:
    """Three upper string voices that move as little as possible, over a cello and a bass"""

    def __init__(s):
        s.v = [76, 71, 65]

    def add(s, P, q, d, pcs, bass, full=True, deep=False):
        a = near(s.v[0], pcs, 69, 81)
        b = near(s.v[1], [x for x in pcs if x != a % 12] or pcs, 62, a - 2)
        c = near(s.v[2], [x for x in pcs if x not in (a % 12, b % 12)] or pcs, 53, b - 1)
        s.v = [a, b, c]
        if full:
            P["vln"] += [[q, d, a], [q, d, b]]
        P["vla"].append([q, d, c])
        P["vc"].append([q, d, low(bass, 41)])
        if deep:
            P["cb"].append([q, d, low(bass, 28)])


def voicing(prev, pcs, lo=58, hi=72, n=3):
    lo -= 6
    top = near(prev, pcs, hi - 9, hi)
    out = [top]
    x = top - 1
    while len(out) < n and x >= lo:
        if x % 12 in pcs and x % 12 not in [o % 12 for o in out]:
            out.append(x)
        x -= 1
    return out[::-1]


def ends(p, i, spans):
    return i + 1 == len(spans) or (spans[i + 1][4] != spans[i][4])


def ballad(p):
    P = defaultdict(list)
    pad = Pad()
    prev = 69
    S = p.spans()
    last = p.bars - 1
    for i, (q, d, pcs, bass, s) in enumerate(S):
        lv = p.sections[s].level
        v = voicing(prev, pcs)
        prev = v[-1]
        b = low(bass, 36)
        if q >= last * p.bar - 1e-6:
            if q % p.bar < 1e-6:
                P["piano"] += [[q, p.bar, x] for x in [b, b + 12] + v]
                pad.add(P, q, p.bar, pcs, bass, True, True)
            continue
        step = 0.5
        seq = [b + 12] + v + v[-2:-1] if lv < 3 else [b + 12] + v + [v[-1] + 0] + v[-2:-1]
        P["piano"].append([q, d, b])
        k = 0
        while k * step < d - 1e-6:
            if k or lv >= 3:
                P["piano"].append([q + k * step, step, seq[k % len(seq)] if k else b + 12])
            k += 1
        if lv >= 2:
            pad.add(P, q, d, pcs, bass, lv >= 3 or lv == 2 and s % 2 == 1, lv >= 3)
        if lv in (0, 1, 4) and p.bar >= 3:
            up = [x for x in range(low(bass, 48), 84) if x % 12 in pcs]
            if lv != 1:
                for k in range(int(d / 0.5)):
                    P["harp"].append([q + k * 0.5, 0.5, up[min(k + 1, len(up) - 1)]])
    return P


def lullaby(p):
    P = defaultdict(list)
    pad = Pad()
    S = p.spans()
    last = p.bars - 1
    for i, (q, d, pcs, bass, s) in enumerate(S):
        lv = p.sections[s].level
        up = [x for x in range(low(bass, 45), 86) if x % 12 in pcs]
        if q >= last * p.bar - 1e-6:
            if q % p.bar < 1e-6:
                P["harp"] += [[q + k * 0.12, p.bar - k * 0.12, x] for k, x in enumerate(up[:7])]
                pad.add(P, q, p.bar, pcs, bass, True, True)
                P["glock"].append([q + 1, 1, near(84, pcs, 79, 91)])
            continue
        n = int(d / 0.5)
        shape = [0, 2, 3, 4, 3, 2, 1, 2]
        for k in range(n):
            P["harp"].append([q + k * 0.5, 0.5, up[min(shape[k % 8], len(up) - 1)]])
        if lv >= 1:
            pad.add(P, q, d, pcs, bass, lv >= 2, lv >= 3)
        if lv >= 2 and (i % 2 == 1):
            P["glock"].append([q + d - 1, 1, near(86, pcs, 79, 93)])
        if lv == 0:
            P["glock"].append([q, 1, near(86, pcs, 79, 93)])
    return P


def waltz(p):
    P = defaultdict(list)
    pad = Pad()
    prev = 69
    S = p.spans()
    last = p.bars - 1
    done = set()
    for i, (q, d, pcs, bass, s) in enumerate(S):
        lv = p.sections[s].level
        v = voicing(prev, pcs)
        prev = v[-1]
        b = low(bass, 36)
        if q >= last * p.bar - 1e-6:
            if q % p.bar < 1e-6:
                P["piano"] += [[q, p.bar, x] for x in [b, b + 12] + v]
                pad.add(P, q, p.bar, pcs, bass, True, True)
            continue
        k = 0.0
        while k < d - 1e-6:
            pos = (q + k) % p.bar
            if pos < 1e-6:
                P["piano"].append([q, 1, b + (12 if lv < 2 else 0)])
                P["pcb"].append([q, 1, low(bass, 31)])
            else:
                P["piano"] += [[q + k, 0.5 if p.kids else 0.8, x] for x in v]
                if lv >= 3:
                    P["pvla"] += [[q + k, 0.4, x] for x in v[:2]]
            k += 1
        if lv >= 2:
            pad.add(P, q, d, pcs, bass, lv >= 3)
        if p.kids and lv >= 2 and q % (4 * p.bar) >= 3 * p.bar:
            P["glock"] += [
                [q + j * 0.5, 0.5, near(84 + 3 * (j % 3), pcs, 79, 96)] for j in range(2, int(d / 0.5))
            ]
        if p.kids and lv >= 1 and q % p.bar < 1e-6:
            P["perc"] += [[q, 0.5, 81]] + ([[q + 1, 0.5, 54], [q + 2, 0.5, 54]] if lv >= 3 else [])
    return P


def kidsband(p):
    P = defaultdict(list)
    pad = Pad()
    prev = 72
    S = p.spans()
    last = p.bars - 1
    for i, (q, d, pcs, bass, s) in enumerate(S):
        lv = p.sections[s].level
        v = voicing(prev, pcs, 60, 76)
        prev = v[-1]
        root = low(bass, 31)
        fifth = near(root + 5, [pcs[2]], 28, 43)
        if q >= last * p.bar - 1e-6:
            if q % p.bar < 1e-6:
                P["pcb"] += [[q, 1, root], [q + p.bar - 2, 1, low(bass, 31)]]
                P["marimba"] += [[q, 1, x] for x in v] + [[q + p.bar - 2, 1, x] for x in v]
                P["glock"] += [[q, 1, near(88, pcs, 79, 96)], [q + p.bar - 2, 1, near(96, pcs, 84, 100)]]
                P["perc"] += [[q, 1, 36], [q + p.bar - 2, 1, 36], [q + p.bar - 2, 1, 81]]
                pad.add(P, q, p.bar - 1, pcs, bass)
            continue
        k = 0.0
        while k < d - 1e-6:
            pos = (q + k) % p.bar
            strong = pos % 2 < 1e-6
            if strong:
                P["pcb"].append([q + k, 0.9, root if pos < 1e-6 or d < 4 and k == 0 else fifth])
            else:
                P["marimba"] += [[q + k, 0.4, x] for x in v]
            if lv >= 2:
                P["marimba"] += [[q + k + 0.5, 0.3, v[-1]]]
            if lv >= 1:
                P["perc"].append([q + k + 0.5, 0.25, 53])
                if strong:
                    P["perc"].append([q + k, 0.5, 36])
                elif lv >= 2:
                    P["perc"].append([q + k, 0.5, 76 if lv < 3 else 54])
            if lv >= 3:
                P["pvln"] += [[q + k + 0.5, 0.3, v[1] + 12]]
            k += 1
        if q % (4 * p.bar) >= 3 * p.bar - 1e-6 and ends(p, i, S) is False and lv >= 1 and d >= 2:
            g = [x for x in range(79, 97) if x % 12 in pcs]
            P["glock"] += [[q + d - 1.5 + j * 0.5, 0.5, g[(j * 2) % len(g)]] for j in range(3)]
        if lv >= 3:
            pad.add(P, q, d, pcs, bass, True, False)
        if lv == 0:
            P["glock"] += [[q + j, 1, near(88 - 3 * (j % 2), pcs, 79, 96)] for j in range(int(d))]
    return P


def swing(p):
    P = defaultdict(list)
    prev = 67
    S = p.spans()
    last = p.bars - 1
    walk = 40
    for i, (q, d, pcs, bass, s) in enumerate(S):
        lv = p.sections[s].level
        v = voicing(prev, pcs, 55, 72)
        prev = v[-1]
        if q >= last * p.bar - 1e-6:
            if q % p.bar < 1e-6:
                P["pcb"].append([q, 3, low(bass, 31)])
                P["piano"] += [[q, 3, x] for x in [low(bass, 43)] + v]
                P["perc"] += [[q, 1, 36], [q, 1, 54]]
                P["clar"].append([q, 3, near(74, pcs, 67, 79)])
            continue
        nxt = S[i + 1][3] if i + 1 < len(S) else bass
        walk = near(walk, [bass], 31, 48)
        target = near(walk, [nxt], 31, 48)
        for k in range(int(d)):
            n = (
                walk
                if k == 0
                else (
                    target + (1 if target < walk else -1)
                    if k == int(d) - 1 and nxt != bass
                    else near(walk + (4 if k % 2 else 7) * (1 if walk < 40 else -1), pcs, 31, 50)
                )
            )
            P["pcb"].append([q + k, 0.95, n])
            if lv >= 1:
                P["perc"] += [[q + k + 0.5, 0.2, 53]] + (
                    [[q + k, 0.4, 76 if lv < 3 else 38]] if k % 2 else [[q + k, 0.4, 36]]
                )
        walk = near(target, [bass], 31, 48)
        for at in (1.0, 2.5) if i % 2 == 0 else (0.5, 3.0):
            if at < d:
                P["piano"] += [[q + at, 0.45, x] for x in v]
        if lv >= 3:
            c = near(74, pcs, 67, 81)
            P["clar"] += [[q, d * 0.6, c], [q + d - 1.5, 0.7, near(c - 3, pcs, 62, 81)]]
            P["horn"].append([q, d, near(60, pcs, 55, 66)])
    return P


def hymn(p):
    P = defaultdict(list)
    pad = Pad()
    prev = 69
    S = p.spans()
    last = p.bars - 1
    h = 60
    for i, (q, d, pcs, bass, s) in enumerate(S):
        lv = p.sections[s].level
        v = voicing(prev, pcs)
        prev = v[-1]
        if q >= last * p.bar - 1e-6:
            if q % p.bar < 1e-6:
                pad.add(P, q, p.bar, pcs, bass, True, True)
                P["horn"].append([q, p.bar, near(h, pcs, 53, 67)])
                P["harp"] += [
                    [q + k * 0.1, p.bar - k * 0.1, x]
                    for k, x in enumerate([x for x in range(low(bass, 45), 86) if x % 12 in pcs][:7])
                ]
            continue
        pad.add(P, q, d, pcs, bass, lv >= 1, lv >= 2)
        if lv >= 2:
            h = near(h, pcs, 53, 67)
            P["horn"].append([q, d, h])
        if lv >= 3:
            P["ob"].append([q, d, near(74, pcs, 70, 81)])
            P["fag"].append([q, d, low(bass, 41)])
        if lv != 2:
            P["harp"] += [
                [q + k * 0.5, 0.5, ([low(bass, 48)] + v + v[-2:0:-1])[k % (2 * len(v) - 1)]]
                for k in range(int(d / 0.5))
            ]
    return P


def troll(p):
    """In the hall of the mountain king: creeping pizzicato that grows into the full band"""
    P = defaultdict(list)
    S = p.spans()
    last = p.bars - 1
    prev = 64
    pad = Pad()
    for i, (q, d, pcs, bass, s) in enumerate(S):
        lv = p.sections[s].level
        v = voicing(prev, pcs, 55, 70)
        prev = v[-1]
        b = low(bass, 35)
        if q >= last * p.bar - 1e-6:
            if q % p.bar < 1e-6:
                for at in (0, 2):
                    pad.add(P, q + at, 0.6, pcs, bass, True, True)
                    P["horn"].append([q + at, 0.6, near(59, pcs, 53, 67)])
                    P["perc"] += [[q + at, 0.5, 36], [q + at, 0.5, 38]]
                    P["piano"] += [[q + at, 0.7, x] for x in (b - 12, b)]
            continue
        for k in range(int(d)):
            fifth = near(b + 5, [pcs[2]], 30, 47)
            P["pcb"].append([q + k, 0.5, b if k % 2 == 0 else fifth])
            P["fag" if lv < 2 else "pvc"].append([q + k, 0.4, (b if k % 2 == 0 else fifth) + 12])
            if lv >= 1:
                P["pvla"] += [[q + k + 0.5, 0.3, x] for x in v[:2]]
            if lv >= 2:
                P["pvln"] += [[q + k + 0.5, 0.3, v[-1] + 12]]
                P["perc"].append([q + k + 0.5, 0.3, 54])
            if lv >= 3:
                P["piano"] += [[q + k, 0.4, b - 12]] + [[q + k + 0.5, 0.4, x] for x in v]
                P["perc"].append([q + k, 0.4, 36 if k % 2 == 0 else 38])
        if lv >= 3:
            pad.add(P, q, d, pcs, bass, True, True)
            P["horn"].append([q, d, near(59, pcs, 53, 67)])
    return P


def elise(p):
    """Beethoven's own left hand: three rising sixteenths, then silence"""
    P = defaultdict(list)
    pad = Pad()
    last = p.bars - 1
    for i, (q, d, pcs, bass, s) in enumerate(p.spans()):
        lv = p.sections[s].level
        b = low(bass, 40)
        if q >= last * p.bar - 1e-6:
            P["piano"] += [[q, p.bar, b - 12], [q, p.bar, b]]
            pad.add(P, q, p.bar, pcs, bass, False)
            continue
        if s == 0 or (int(round(q / p.bar)) in p.extra.get("silent", ())):
            continue
        for k, x in enumerate((b, near(b + 7, [pcs[2]], b + 1, b + 11), b + 12)):
            P["piano"].append([q + k * 0.25, 0.25 if k < 2 else 0.75, x])
        if lv >= 2:
            pad.add(P, q, d, pcs, bass, lv >= 3)
    return P


def second(p, inst, least=3):
    """A second voice under the melody, in thirds and sixths, once the band is warm. -> [[q, dur, midi], ...]"""
    from music21 import key as mkey

    scale = {x.pitchClass for x in mkey.Key(p.key).pitches}
    S = p.spans()
    out = []
    lo = 58
    last = None
    for q, d, m in p.notes():
        s = next((x for x in reversed(S) if x[0] <= q + 1e-6), S[0])
        if p.sections[s[4]].level < least:
            continue
        chord = set(s[2])
        strong = abs(q % 1) < 1e-6 or d >= 1
        c = [
            x
            for x in range(m - 9, m - 2)
            if x % 12 in (chord if strong else chord | scale) and (m - x) in (3, 4, 5, 7, 8, 9) and x >= lo
        ]
        if not c:
            continue
        x = min(c, key=lambda x: (abs(x - (m - 4)) + (0 if last is None else 0.35 * abs(x - last)), x))
        out.append([q, d, x])
        last = x
    return out


def jig(p):
    """Three quavers to the beat: bass on the beat, chords on the way to the next"""
    P = defaultdict(list)
    pad = Pad()
    prev = 67
    S = p.spans()
    last = p.bars - 1
    for i, (q, d, pcs, bass, s) in enumerate(S):
        lv = p.sections[s].level
        v = voicing(prev, pcs, 57, 72)
        prev = v[-1]
        root = low(bass, 31)
        fifth = near(root + 5, [pcs[2]], 28, 43)
        if q >= last * p.bar - 1e-6:
            if q % p.bar < 1e-6:
                P["harp"] += [
                    [q + k * 0.09, p.bar - k * 0.09, x]
                    for k, x in enumerate([low(bass, 43)] + v + [v[0] + 12])
                ]
                P["pcb"].append([q, p.bar, root])
                pad.add(P, q, p.bar, pcs, bass, True)
                lv >= 2 and P["perc"].append([q, 0.5, 36])
            continue
        up = [low(bass, 45)] + v
        for k in range(int(round(d / 1.5))):
            at = q + 1.5 * k
            P["pcb"].append([at, 1.2, root if k % 2 == 0 else fifth])
            if lv <= 2:
                P["harp"] += [[at + j * 0.5, 0.5, up[(j + (k % 2)) % len(up)]] for j in range(3)]
            else:
                P["harp"] += [[at + j * 0.5, 0.45, x] for j in (1, 2) for x in v[: 2 if j == 1 else 3]]
            if lv >= 2:
                P["perc"] += [[at, 0.5, 36], [at + 1, 0.4, 54]]
            if lv >= 3:
                P["perc"].append([at + 0.5, 0.3, 53])
                P["pvla"] += [[at + 1, 0.3, x] for x in v[:2]]
            if lv >= 4:
                P["pvln"].append([at + 1, 0.3, v[-1] + 12])
        if lv >= 2:
            pad.add(P, q, d, pcs, bass, lv >= 3)
    P["svn"] += second(p, "svn")
    return P


def reel(p):
    """Bass and chord in turns, as a dance band does; the unit is half a beat when the tune is written in short notes"""
    P = defaultdict(list)
    pad = Pad()
    prev = 67
    S = p.spans()
    last = p.bars - 1
    u = 1 if p.bar >= 3 and p.bpm >= 120 else 0.5
    for i, (q, d, pcs, bass, s) in enumerate(S):
        lv = p.sections[s].level
        v = voicing(prev, pcs, 57, 72)
        prev = v[-1]
        root = low(bass, 31)
        fifth = near(root + 5, [pcs[2]], 28, 43)
        if q >= last * p.bar - 1e-6:
            if q % p.bar < 1e-6:
                P["piano"] += [[q, p.bar, x] for x in [low(bass, 43)] + v]
                P["pcb"].append([q, p.bar, root])
                pad.add(P, q, p.bar, pcs, bass, True)
                lv >= 2 and P["perc"].append([q, 0.5, 36])
            continue
        for k in range(int(round(d / u))):
            at = q + u * k
            n = int(round((at % p.bar) / u))
            if n % 2 == 0:
                P["pcb"].append([at, 0.9 * u, root if n % 4 == 0 or k == 0 else fifth])
                if lv >= 2:
                    P["perc"].append([at, 0.5 * u, 36])
            else:
                if lv >= 1:
                    P["piano"] += [[at, 0.5 * u, x] for x in v]
                if lv >= 2:
                    P["perc"].append([at, 0.5 * u, 54 if lv < 4 else 38])
            if lv <= 1:
                P["harp"] += [[at + j * u / 2, u / 2, ([low(bass, 48)] + v)[(k * 2 + j) % 4]] for j in (0, 1)]
            if lv >= 3:
                P["perc"].append([at + u / 2, 0.25 * u, 53])
                P["pvla"].append([at + u / 2, 0.3 * u, v[n % 3]])
        if lv >= 2:
            pad.add(P, q, d, pcs, bass, lv >= 3)
    P["svn"] += second(p, "svn")
    return P


def carol(p):
    P = hymn(p)
    S = p.spans()
    for i, (q, d, pcs, bass, s) in enumerate(S):
        lv = p.sections[s].level
        if (lv == 0 or lv >= 3) and q < (p.bars - 1) * p.bar - 1e-6:
            P["glock"] += [[q + k, 1, near(86 - 3 * (k % 2), pcs, 79, 93)] for k in range(int(d))]
    P["clar"] += second(p, "clar")
    return P


def vals(p):
    P = waltz(p)
    P["clar"] += second(p, "clar", 2)
    return P


def air(p):
    P = ballad(p)
    P["clar" if p.extra.get("reed") else "svn"] += second(p, "svn")
    return P


def fixed(p):
    return {k: [n[:] for n in v] for k, v in p.extra["fixed"].items()}


STYLES = dict(
    fixed=fixed,
    ballad=ballad,
    lullaby=lullaby,
    waltz=waltz,
    kidsband=kidsband,
    swing=swing,
    hymn=hymn,
    troll=troll,
    elise=elise,
    jig=jig,
    reel=reel,
    carol=carol,
    air=air,
    vals=vals,
)


def tie(notes):
    """Joins repeated held notes of the same pitch"""
    out = []
    for n in sorted(notes, key=lambda n: (n[2], n[0])):
        if out and out[-1][2] == n[2] and abs(out[-1][0] + out[-1][1] - n[0]) < 1e-6 and out[-1][1] < 4:
            out[-1][1] += n[1]
        else:
            out.append(list(n))
    return sorted(out)


def arrange(p):
    P = {k: v for k, v in STYLES[p.style](p).items() if v}
    from .music import line

    for k, txt in p.extra.items():
        if isinstance(txt, str):
            n, end = line(txt)
            P[k] = P.get(k, []) + [[q, d, m + p.shift] for q, d, m in n]
    for k in ("vln", "vla", "vc", "cb", "horn", "ob", "fag"):
        if k in P and p.style != "fixed":
            P[k] = tie(P[k])
    if p.extra.get("bells"):
        P["perc"] = [[q, d, 82 if m == 53 else m] for q, d, m in P["perc"]]
    return {k: sorted(map(list, {tuple(n) for n in v})) for k, v in P.items()}
