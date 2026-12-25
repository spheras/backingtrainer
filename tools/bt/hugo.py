"""Accompaniment for «Flauta para Hugo», a piece for solo flute by José Amuedo. Chords and texture are given for each written bar; the repeats come from the score."""
from collections import defaultdict
from .arrange import near, low, voicing, tie
from .music import chord

CHORDS = ('G7 | C | C | Am | G7 | G7 | C | C | F | Am | E7 | Am | Am | F | C | Am | Dm | G7 | C | C | Am | G7 | G7 | C | F | A7 | A7 | A7 | Dm | E7 | Am | Am | D7 | G7 |'   # 0
          'Dm | G7 | C | F | Am | D7 | Dm | G7 | A7 | Dm | Am | E7 | E7 | Am | G | D7 | G7 | Fm6 | G7 | F | C | G7 | F | G7 | C | Am | Dm | G7 | C | Dm | G7 |'              # 34
          'G | G | G7 | Dm | G7 | C | D7 | G7 |'                                                                                                                            # 65
          'C | G7 | Am | F | Dm | Am | Dm | G7 | Em | E7 | E7 | Am | F | Fm | G7 | G7 |'                                                                                   # 73
          'C | G7 | Am | F | Dm | Am | Dm | G7 | Em | E7 | E7 | Am | F | Fm | G7 | G7 |'                                                                                   # 89
          'G7 | C | C | Am | G7 | G7 | C | F | A7 | A7 | A7 | Dm | E7 | Am | Am | D7 | G7 | E7 |'                                                                           # 105
          'Am | E7/G# | C7/G | F | Dm | Dm/C# | Dm/C | G7/B | C | E7/G# | Am | C7/Bb | Dm G7 | C | Am | F | C | Fm | C | C')                                                # 123
CHORDS = [b.split() for b in CHORDS.split('|')]
#        from, texture, level
PARTS = [(0, 'harp', 0), (16, 'harp+', 1), (34, 'waltz', 1), (51, 'waltz+', 2), (65, 'held', 2), (73, 'full', 3), (85, 'harp+', 1), (89, 'full', 3), (101, 'harp+', 1), (105, 'harp+', 1),
         (123, 'line', 2), (131, 'line', 4), (136, 'line', 3), (138, 'harp+', 0), (139, 'line', 3), (141, 'harp+', 1), (142, 'end', 1)]
STILL = (88, 104)                                                                  # fermatas


def look(i): return [(t, lv) for a, t, lv in PARTS if a <= i][-1]


def band(bars, order):
    """bars: [[q, dur], ...] as played; order: the written bar each one comes from -> parts, level of each bar"""
    P = defaultdict(list); prev = 66; hand = 69; levels = []; seen = set()
    for (q0, D), i in zip(bars, order):
        tex, lv = look(i); again = i in seen; seen.add(i); cs = CHORDS[i]; d = D / len(cs)
        if tex == 'waltz' and again: tex, lv = 'waltz+', 2                         # the return is never the same as the first time
        levels.append(lv)
        for k, sym in enumerate(cs):
            pcs, bass = chord(sym); q = q0 + k * d; up = [x for x in range(low(bass, 43), 80) if x % 12 in pcs or x == low(bass, 43)]
            if tex == 'end': P['harp'] += [[q + j * .14, d - j * .14, x] for j, x in enumerate(up[:7])]
            elif i in STILL: P['harp'] += [[q + j * .1, d - j * .1, x] for j, x in enumerate(up[:5])]
            elif tex.startswith('harp'):
                shape = [0, 2, 3, 4, 3, 2] if D == 3 else [0, 1, 2, 3, 4, 3, 2, 1]
                P['harp'] += [[q + j * .5, .5, up[min(shape[j % len(shape)], len(up) - 1)]] for j in range(int(d * 2))]
            elif tex in ('waltz', 'waltz+', 'full'):
                v = voicing(hand, pcs, 55, 69); hand = v[-1]; P['piano'] += [[q, 1, low(bass, 36)], *[[q + b, .8, x] for b in (1, 2) for x in v]]
                if tex == 'full': P['piano'].append([q, 1, low(bass, 36) + 12]); P['cb'].append([q, d, low(bass, 28)])
            elif tex == 'line':
                v = voicing(hand, pcs, 55, 69); hand = v[-1]; seq = [v[0], v[1], v[2], v[1]]
                P['piano'] += [[q, d, low(bass, 36)], *[[q + j * .5, .5, seq[j % 4]] for j in range(1, int(d * 2))]]; P['cb'].append([q, d, low(bass, 28)])
            if tex not in ('harp', 'waltz'):                                       # strings under the flute, moving as little as possible
                a = near(prev, pcs, 61, 71); prev = a; b = near(a - 4, [x for x in pcs if x != a % 12], 55, a - 1); c = near(b - 4, [x for x in pcs if x not in (a % 12, b % 12)], 50, b - 1)
                P['vln'].append([q, d, a]); P['vla'] += [[q, d, max(b, 55)], [q, d, c]]; P['vc'].append([q, d, low(bass, 40)])
            elif tex == 'waltz': P['vc'].append([q, d, low(bass, 40)])
    for k in ('vln', 'vla', 'vc', 'cb'): P[k] = tie(P[k])
    return dict(P), levels
