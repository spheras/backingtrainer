"""Turns the simple LilyPond of Mutopia (a voice in a file) into the ABC of scores/abc, so that copied.py can check it, draw it and play it.
  python -m bt.ly OUT.abc 'T:title' [de|nl] VOICE1.ly [VOICE2.ly]
It is read as text: nothing in it is run. What it does not know stops it."""
import re, sys
from fractions import Fraction as F
from pathlib import Path

TOK = re.compile(r'\s+|(?P<cmd>\\[A-Za-z]+)|(?P<str>"[^"]*")|(?P<note>[a-h](?:isis|eses|is|es|s)?(?![a-z])|[rRs](?![a-z]))(?P<oct>[\',]*)[!?]?(?P<dur>\d+)?(?P<dots>\.*)(?:\*(?P<mul>\d+(?:/\d+)?))?|(?P<sig>\d+/\d+|\d+)|(?P<other>[{}|~()\[\]=.^_-]|#\S+(?:\s\S+)?)', re.S)
STEP = 'cdefgab'; PC = (0, 2, 4, 5, 7, 9, 11)


def body(text):
    """The inside of \\relative x { ... } and x"""
    text = re.sub(r'%\{.*?%\}|%[^\n]*', '', text, flags=re.S); m = re.search(r"\\relative\s+([a-h](?:is|es|s)?[',]*)\s*\{", text); n, i = 1, m.end()
    while n: n += {'{': 1, '}': -1}.get(text[i], 0); i += 1
    return m[1], text[m.end():i - 1], text[:m.start()]


def events(path, de=True):
    """[(kind, value)]: ('note', (step 0-6, alter, octave, quarters, marks...)), ('rest', quarters), ('bar', '||'), ('key', sharps), ('time', (n, d)), ('partial', quarters)"""
    first, s, before = body(Path(path).read_text(encoding='utf-8')); out = []; i = 0; dur = F(1); scale = [F(1)]; want = None

    def name(t):
        if de and t[0] == 'h': return 6, len(re.findall('is', t[1:])) - len(re.findall('es', t[1:]))
        if de and t == 'b': return 6, -1
        return STEP.index(t[0]), len(re.findall('is', t[1:])) - len(re.findall('es|s$', re.sub('is', '', t[1:])))
    p, _ = name(re.match('[a-z]+', first)[0]); last = 7 * (3 + first.count("'") - first.count(',')) + p
    if m := re.search(r'\\time\s+(\d+)/(\d+)', before): out.append(('time', (int(m[1]), int(m[2]))))
    major = {'c': 0, 'g': 1, 'd': 2, 'a': 3, 'e': 4, 'f': -1, 'b' if de else 'bes': -2, 'es': -3, 'as': -4}
    keyed = lambda t, mode: major[t] if mode == 'major' else major[t] - 3 if t in major else {'fis': 3, 'cis': 4, 'h' if de else 'b': 2}[t]
    if m := re.search(r'\\key\s+([a-h]\w*)\s*\\(\w+)', before): out.append(('key', keyed(m[1], m[2])))
    while i < len(s):
        m = TOK.match(s, i); assert m, f'{path}: what is this? {s[i:i + 40]!r}'; i = m.end()
        if m['cmd']:
            c = m['cmd'][1:]
            if c in ('trill', 'prall', 'mordent', 'fermata', 'turn'): out.append(('mark', c))
            elif c == 'clef': i = re.compile(r'\s*("[^"]*"|\w+)').match(s, i).end()
            elif c == 'bar': b = re.compile(r'\s*"([^"]*)"').match(s, i); i = b.end(); out.append(('bar', b[1]))
            elif c == 'partial': b = re.compile(r'\s*(\d+)(\.*)').match(s, i); i = b.end(); out.append(('partial', F(4, int(b[1])) * (2 - F(1, 2 ** len(b[2])))))
            elif c == 'time': b = re.compile(r'\s*(\d+)/(\d+)').match(s, i); i = b.end(); out.append(('time', (int(b[1]), int(b[2]))))
            elif c == 'key': b = re.compile(r'\s*([a-h]\w*)\s*\\(\w+)').match(s, i); i = b.end(); out.append(('key', keyed(b[1], b[2])))
            elif c == 'times': b = re.compile(r'\s*(\d+)/(\d+)\s*\{').match(s, i); i = b.end(); scale.append(F(int(b[1]), int(b[2])))
            else: raise AssertionError(f'{path}: \\{c} at {s[i:i + 30]!r}')
        elif m['note']:
            if m['dur']: dur = F(4, int(m['dur'])) * (2 - F(1, 2 ** len(m['dots']))) * F(m['mul'] or 1)
            d = dur * scale[-1]
            if m['note'] in 'rRs': out.append(('rest', d)); continue
            n, a = name(m['note']); k = last - last % 7 + n; k += 7 * (k - last < -3) - 7 * (k - last > 3); k += 7 * (m['oct'].count("'") - m['oct'].count(',')); last = k; out.append(('note', [n, a, k // 7, d, len(scale) > 1]))
        elif m['other'] in ('~', '(', ')'): out.append((m['other'], None))
        elif m['other'] == '}': scale.pop(); assert scale
        elif m['other'] in ('|', '[', ']') or not m[0].strip(): pass
        else: raise AssertionError(f'{path}: {m[0]!r} at {s[i:i + 30]!r}')
    return out


def size(d, unit): x = d / unit; return '' if x == 1 else str(x) if x.denominator == 1 else f'{x.numerator if x.numerator > 1 else ""}/{x.denominator}'


def abc(ev, unit=F(1, 4)):
    """-> the voice in ABC, with its bar lines where they fall, and its head"""
    key = next((v for k, v in ev if k == 'key'), 0); sig = next((v for k, v in ev if k == 'time'), (4, 4)); full = F(sig[0] * 4, sig[1]); at = F(0); out = []; seen = {}; fresh = lambda: {n: (1 if key > 0 else -1) for n in ([3, 0, 4, 1, 5, 2, 6] if key > 0 else [6, 2, 5, 1, 4, 0, 3])[:abs(key)]}
    base = fresh(); beat = full if sig[1] == 8 and sig[0] == 3 else F(3, 2) if sig[1] == 8 else F(2) if sig[1] == 2 else F(1); slur = 0; trip = F(0); bars = 0; head = (key, sig)
    for j, (k, v) in enumerate(ev):
        if k in ('key', 'time') and not any(x[0] in ('note', 'rest') for x in ev[:j]): continue
        if k == 'partial': at = full - v
        elif k in ('note', 'rest'):
            marks = [x[0] if x[0] in '~()' else x[1] for x in ev[j + 1:next((i for i in range(j + 1, len(ev)) if ev[i][0] in ('note', 'rest', 'bar', 'partial')), len(ev))]]; d = v[3] if k == 'note' else v
            if out and out[-1] != ' ' and (at % beat == 0 or d >= 1): out.append(' ')
            if k == 'rest':
                while d > 0: x = min(d, full - at); out.append(f'z{size(x, unit)}'); at += x; d -= x; at, bars = line(out, at, full, bars, seen)
                continue
            n, a, o, d, three = v; tail = ''
            if three and trip == 0: out.append('(3'); trip = d * 3
            real = d * F(3, 2) if three else d; trip -= d if three else 0
            for x in marks: tail += {'~': '-', ')': ')'}.get(x, '')
            pre = ''.join({'trill': 'T', 'prall': 'T', 'fermata': 'H'}[x] for x in marks if x in ('trill', 'prall', 'fermata')); pre = '(' * marks.count('(') + pre
            acc = '' if seen.get((n, o), base.get(n, 0)) == a else {0: '=', 1: '^', 2: '^^', -1: '_', -2: '__'}[a]; seen[(n, o)] = a
            assert at + d <= full, f'bar {bars}: a note over the bar line'; low = o <= 4; out.append(pre + acc + (STEP[n].upper() if low else STEP[n]) + (',' * (4 - o) if low else "'" * (o - 5)) + size(real, unit) + tail); at += d
            at, bars = line(out, at, full, bars, seen)
        elif k == 'bar':
            if out and out[-1].strip() == '|': out[-1] = ''
            out.append({':|:': ' :|: ', ':|': ' :| ', '||': ' || ', '|.': ' |] ', '|:': ' |: '}[v]); seen.clear()
        elif k in ('key', 'time'): raise AssertionError(f'{k} changes')
    return ''.join(out), head


def line(out, at, full, bars, seen):
    if at < full: return at, bars
    out.append(' | ' if (bars + 1) % 6 else ' |\n'); seen.clear(); return F(0), bars + 1


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); dst, title, tongue, *src = sys.argv[1:]; V = [events(f, tongue == 'de') for f in src]
    for v in V[1:]:
        if not any(k == 'time' for k, _ in v): v.insert(0, next(x for x in V[0] if x[0] == 'time'))
    R = [abc(v) for v in V]; key, sig = R[0][1]; assert all(r[1] == R[0][1] for r in R), [r[1] for r in R]
    Path(dst).write_text(f"X:1\nT:{title}\nM:{sig[0]}/{sig[1]}\nL:1/16\nK:{'Ab Eb Bb F C G D A E'.split()[key + 4]}\n" + ''.join(f'V:{i + 1}\n{r[0].strip()}\n' for i, r in enumerate(R)), encoding='utf-8', newline='\n')
