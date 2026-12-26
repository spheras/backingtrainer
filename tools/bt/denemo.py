"""Reads Denemo (the XML of the program, gzipped or not), where Richard Shann keeps his editions of baroque music, and turns a movement into the ABC of scores/abc and its figured bass into chords.
  python -m bt.denemo FILE [--says]                                      what there is: movements, voices, bars, range, faults and, with --says, the notes of the editor
  python -m bt.denemo FILE OUT 'title' MOVEMENT [voices=1,2] [bars=A-B] [step=1] [grid=step]   writes OUT.abc and, if the bass has figures, a first OUT.chords to be corrected by hand (STEP: quarters between changes; GRID: how finely it is written, so that the keyboard rests with the bass)
Only what is known is read: whatever else changes the music stops it. Double stops keep the outer note, and it is said. What is written is read again and compared with the source, note by note."""

import gzip
import math
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass, field
from fractions import Fraction as F
from pathlib import Path

from . import continuo, copied, ly

NS = "{http://denemo.org/xmlns/Denemo}"
LONG = {
    k: F(8) / 2**i
    for i, k in enumerate(
        "breve whole half quarter eighth sixteenth thirty-second sixty-fourth one-hundred-twenty-eighth".split()
    )
}
ALTER = {"double-flat": -2, "flat": -1, "natural": 0, "sharp": 1, "double-sharp": 2}
FIFTHS = dict(zip("FCGDAEB", range(-1, 6)))
MARK = {"trill": "trill", "prall": "prall", "+": "trill", "fermata": "fermata", "staccato": "staccato"}
MARK |= {"staccatissimo": "staccato", "accent": "accent", "tenuto": "tenuto", "portato": "tenuto"}
LOST = "mordent prallmordent prallprall turn reverseturn upprall downprall upmordent downmordent arpeggio".split()
LOUD = "pp p mp mf f ff sf fz sfz fp".split()
WORD = {"piano": "p", "forte": "f", "pianissimo": "pp", "fortissimo": "ff", "pia": "p", "for": "f"}
PC = (0, 2, 4, 5, 7, 9, 11)
FAST = r"(?i)adag|all[ae]g|alla|alle|arios|\bari|larg|grav|viva|prest|andan|affet|affett|men|min|gig|sicil|sarab|gav|corr|cour|cantab|spirit|temp|dolce|rond|roud|bour|preludi|fuga|poco|bad|pass|tamb|muset|past|chac|ciac|allm|loure|rigau|soave|len|gay|gai|gra[tc]|tendr|vit|mod|capr|folia|air|varia"


@dataclass
class Note:
    d: F  # as it sounds
    pitch: tuple | None  # (step from middle C, alteration)
    tie: bool = False
    tup: F = F(1)
    opens: bool = False
    closes: bool = False
    marks: list = field(default_factory=list)
    words: list = field(default_factory=list)
    grace: list = field(default_factory=list)
    lean: F = F(0)  # the written length of the small notes, if they lean on the beat
    after: list = field(default_factory=list)
    figures: str = ""
    others: tuple = ()  # the rest of a double stop


@dataclass
class Bar:
    notes: list
    meter: tuple
    key: int
    short: F | None = None  # the upbeat that the editor declares
    signs: list = field(default_factory=list)  # (how many notes go before, '|:' ':|' '||' or an ending)
    says: list = field(default_factory=list)

    @property
    def full(s):
        return F(s.meter[0] * 4, s.meter[1])

    @property
    def long(s):
        return sum((n.d for n in s.notes), F(0))


@dataclass
class Voice:
    name: str
    clef: str
    bars: list


def tag(e):
    return e.tag.replace(NS, "")


def load(path):
    b = Path(path).read_bytes()
    while b[:2] == b"\x1f\x8b":  # some are packed twice
        b = gzip.decompress(b)
    return ET.fromstring(b)


def fifths(e):
    k = e if tag(e) == "modal-key-signature" else e.find(f".//{NS}modal-key-signature")
    a = k.find(NS + "accidental")
    return (
        FIFTHS[k.get("note-name")]
        - 3 * (k.get("mode") == "minor")
        + 7 * (ALTER[a.get("name")] if a is not None else 0)
    )


def meter(e):
    s = e.find(f".//{NS}simple-time-signature")
    return int(s.findtext(NS + "numerator")), int(s.findtext(NS + "denominator"))


def orders(e):
    """The LilyPond that an object carries: [(tag, text)]"""
    many = e.findall(f"{NS}directives/{NS}directive") if tag(e) != "lily-directive" else [e]
    return [
        (d.findtext(NS + "tag") or "", " ".join(d.findtext(NS + k) or "" for k in ("prefix", "postfix")))
        for d in many
    ]


def spoken(text):
    """What a text says, without the marks of LilyPond"""
    text = re.sub(r"\\musicglyph\s+#?\"accidentals\.(\w+)\"", r"\1", text)
    text = re.sub(r"\\score\s*\{.*", "(music)", text, flags=re.S)
    text = re.sub(r"\\\w+|#'?\([^)]*\)|#[\d.-]+|[{}\"]|<>|[-_^](?=\s|$)", " ", text)
    return re.sub(r"\s+", " ", text).strip(" -")


def pitch(n):
    a = n.find(NS + "accidental")
    return int(n.findtext(NS + "middle-c-offset")), ALTER[a.get("name")] if a is not None else 0


def midi(p):
    return 60 + 12 * (p[0] // 7) + PC[p[0] % 7] + p[1]


def voice(v, high=True, lost=None):
    """The bars of a `voice` element. `high`: which note of a double stop is kept. `lost`: Counter of what is not carried over"""
    lost = Counter() if lost is None else lost
    first = v.find(NS + "initial-voice-params")
    key, sig = fifths(first), meter(first)
    bars, scale, small, lean, wait, hidden = [], [F(1)], [], F(0), [], False
    for m in v.find(NS + "measures"):
        b = Bar([], sig, key)
        turned = 0  # after how many notes the key changes: after the last, it is for the next bar
        for e in m:
            t = tag(e)
            said = orders(e)
            if t == "lily-directive":
                name, text = said[0]
                if re.fullmatch(r"\s*%\{\s*", text):
                    hidden = True
                elif re.fullmatch(r"\s*%\}\s*", text):
                    hidden = False
                if hidden:
                    continue
                directive(name, text, e.findtext(NS + "display") or "", b, wait)
                continue
            if hidden:
                continue
            if t in ("chord", "rest"):
                base = e.find(NS + "duration")
                d = LONG[base.get("base")]
                dots = int(base.findtext(NS + "dots") or 0)
                d *= 2 - F(1, 2**dots)
                ps = sorted(pitch(x) for x in e.iterfind(f"{NS}notes/{NS}note")) if t == "chord" else []
                if e.get("grace"):
                    if ps:
                        small.append(ps[-1])
                        text = " ".join(x for _, x in said)
                        lean = F(0) if "accia" in text or e.get("grace") == "acciaccatura" else d
                    continue
                n = Note(d * scale[-1], (ps[-1] if high else ps[0]) if ps else None, tup=scale[-1])
                for name, text in said:
                    if name == "WholeMeasureRest" or re.search(r"\bR\d", text) and t == "rest":
                        n.d = b.full
                        continue
                    for w in re.findall(r"[-^_]\s*\+|\\?[A-Za-z]+", text):
                        w = w.lstrip("-^_ \\")
                        if w in MARK and MARK[w] not in n.marks:
                            n.marks.append(MARK[w])
                        elif w in LOUD and re.search(rf"\\{w}\b", text):
                            n.words.append(f"!{w}!")
                        elif w in LOST:
                            lost[w] += 1
                n.others = tuple(ps[:-1] if high else ps[1:])
                if n.others:
                    lost["double stop"] += 1
                n.tie = e.find(NS + "tie") is not None and bool(ps)
                n.opens = e.find(NS + "slur-begin") is not None
                n.closes = e.find(NS + "slur-end") is not None
                n.figures = (e.findtext(NS + "figure") or "").strip() if ps else ""
                n.words = wait + n.words
                wait = []
                if small:
                    n.grace, n.lean, small = small, lean, []
                b.notes.append(n)
            elif t == "tuplet-start":
                x = e.find(NS + "multiplier")
                scale.append(
                    scale[-1] * F(int(x.findtext(NS + "numerator")), int(x.findtext(NS + "denominator")))
                )
            elif t == "tuplet-end":
                if len(scale) > 1:
                    scale.pop()
            elif t == "time-signature":
                sig = b.meter = meter(e)
            elif t == "key-signature":
                key = fifths(e)
                if not b.notes:
                    b.key = key
                turned = len(b.notes)
            elif t not in ("clef", "stem-directive", "slur-start", "slur-end", "dynamic", "lyric"):
                raise AssertionError(f"what is this? <{t}> in bar {len(bars)}")
        if small and b.notes:  # small notes before the bar line finish the last one
            b.notes[-1].after, small = small, []
        lost["key inside a bar"] += 0 < turned < len(b.notes)
        bars.append(b)
    while bars and not bars[-1].notes and len(bars) > 1:
        extra = bars.pop()
        bars[-1].signs += [(len(bars[-1].notes), s) for _, s in extra.signs]
        bars[-1].says += extra.says
    for b in bars:
        if not b.notes:  # the program draws nothing: a bar of silence
            b.notes = [Note(b.short or b.full, None)]
    paired([n for b in bars for n in b.notes])
    return bars


def paired(notes):
    """Only the slurs with both ends: one begun on a small note is drawn with it anyway, and the forgotten ones say nothing"""
    begun = []
    for n in notes:
        if n.closes:
            if begun:
                begun.pop()
            else:
                n.closes = False
        if n.opens:
            begun.append(n)
    for n in begun:
        n.opens = False


def directive(name, text, shown, b, wait):
    at = len(b.notes)
    if m := re.search(r"\\partial\s+(\d+)(\.*)(?:\*(\d+))?", text):
        b.short = F(4, int(m[1])) * (2 - F(1, 2 ** len(m[2]))) * int(m[3] or 1)
    elif m := re.search(r'\\bar\s*"([^"]*)"', text):
        x = m[1]
        left, right = x.startswith(":"), x.endswith(":")
        if ":" in x:
            b.signs.append((at, ":|:" if left and right else ":|" if left else "|:"))
        elif x in ("||", "|."):
            b.signs.append((at, "||"))
    elif m := re.search(r"volta\s*\"?(\d)", text):
        b.signs.append((at, int(m[1])))
    elif m := re.search(r"repeatCommands.*?(start|end)-repeat", text):
        b.signs.append((at, "|:" if m[1] == "start" else ":|"))
    elif "volta" in text:
        pass
    elif (m := re.search(rf"\\({'|'.join(LOUD)})\b", text)) and (
        "Dynamic" in name or re.fullmatch(r"[\s<>_^-]*\\\w+\s*", text)
    ):
        wait.append(f"!{m[1]}!")
    elif "\\ottava" in text:  # only a way of drawing it: the notes are already where they sound
        b.says.append(spoken(shown))
    elif name in ("DenemoLink", "LineBreak", "PageBreak", "AllowLineBreak") or text.lstrip().startswith("%"):
        pass
    elif words := spoken(shown or text) if re.search(r"markup|\\line|\\mark", text) else "":
        if re.sub(r"\W", "", words).lower() in WORD:
            wait.append(f"!{WORD[re.sub(r'[^a-z]', '', words.lower())]}!")
        elif "\\line" in text and not re.search(r"\\mark(up)?\b", text):  # a note of the editor
            b.says.append(words)
        else:
            b.says.append(words)
            if re.search(FAST + "|cresc|rit", words) and len(words) < 30:
                wait.append(f'"^{words}"')


def movements(root):
    """[(what it is called, [Voice], what is lost)]. Only the voices that sound"""
    out = []
    for m in root.iter(NS + "movement"):
        said = sorted(
            (d.findtext(NS + "tag") != "TitledPiece", i, spoken(d.findtext(NS + "display") or ""))
            for i, d in enumerate(x for x in m.iter() if x.find(NS + "display") is not None)
            if "Break" not in (d.findtext(NS + "tag") or "")
        )
        name = next((x for other, _, x in said if len(x) < 60 and (not other or re.search(FAST, x))), "")
        voices, lost = [], Counter()
        for v in m.iter(NS + "voice"):
            p = v.find(NS + "initial-voice-params")
            if p is None or v.find(NS + "measures") is None:
                continue
            clef = p.find(NS + "clef").get("name")
            bars = voice(v, clef in ("treble", "french", "soprano", "g_8"), lost)
            if any(n.pitch for b in bars for n in b.notes):
                voices.append(Voice(v.findtext(f".//{NS}voice-name") or "", clef, bars))
        if voices:
            out.append((name, voices, +lost))
    return out


def faults(bars):
    """Bars that do not add up. The first may be an upbeat, and what goes before and after a repeat may share a bar"""
    out = []
    for i, b in enumerate(bars):
        want = b.short or b.full
        cut = any(s in (":|", ":|:", "||", "|:") or isinstance(s, int) for _, s in b.signs)
        near = i and any(s in (":|", ":|:", "||") for _, s in bars[i - 1].signs)
        if b.long == want or b.long < b.full and (i in (0, len(bars) - 1) or cut or near):
            continue
        out.append((i, b.long, want))
    return out


def fitted(bars):
    """The movement as events for ly.abc. Bars that a repeat cuts short keep their length"""
    ev = [("key", bars[0].key), ("time", bars[0].meter)]
    key, sig = bars[0].key, bars[0].meter
    if bars[0].long < bars[0].full:
        ev.append(("partial", bars[0].long))
    at = bars[0].full - bars[0].long if bars[0].long < bars[0].full else F(0)
    for i, b in enumerate(bars):
        if b.meter != sig:
            ev.append(("time", b.meter))
            sig, at = b.meter, F(0)
        if b.key != key:
            ev.append(("key", b.key))
            key = b.key
        if i and b.long < b.full and at == 0 and i + 1 < len(bars) and bars[i + 1].long == bars[i + 1].full:
            ev.append(("partial", b.long))  # an upbeat of its own after a complete section
            at = b.full - b.long
        elif i and at and b.long == b.full:  # a section that ended short: the next bar begins anew
            ev.append(("partial", b.full))
            at = F(0)
        signs = sorted(b.signs, key=lambda s: s[0])
        for k, n in enumerate(b.notes):
            ev += [sign(s) for j, s in signs if j == k and (s != ":|:" and s != ":|" or i or k)]
            if n.grace:
                ev.append(("grace", [(p % 7, a, 4 + p // 7) for p, a in n.grace], n.lean))
            if n.pitch is None:
                ev.append(("rest", n.d, 3) if n.tup != 1 else ("rest", n.d))
                ev += [("word", w) for w in n.words]
            else:
                assert n.tup in (1, F(2, 3)), f"bar {i}: a group of {n.tup}"
                p, a = n.pitch
                ev.append(("note", [p % 7, a, 4 + p // 7, n.d, n.tup != 1]))
                ev += [("mark", x) for x in n.marks] + [("word", w) for w in n.words]
                ev += [(")", None)] * n.closes + [("(", None)] * n.opens + [("~", None)] * n.tie
                if n.after:
                    ev.append(("after", [(p % 7, a, 4 + p // 7) for p, a in n.after]))
            at += n.d
        at %= b.full
        ev += [sign(s) for j, s in signs if j >= len(b.notes) and (i + 1 < len(bars) or s in (":|", ":|:"))]
    return ev


def sign(s):
    return ("ending", s) if isinstance(s, int) else ("bar", s)


def third(k, step):
    """The alteration that a key gives to a step"""
    order = "FCGDAEB" if k > 0 else "BEADGCF"
    return (1 if k > 0 else -1) if "CDEFGAB"[step % 7] in order[: abs(k)] else 0


# The size of an interval with a sign: + makes it major or augmented and - minor, whatever the key says. Crossed is the same as +, except the fifth and the seventh, which come down
SIZE = {(3, "+"): 4, (4, "+"): 6, (6, "+"): 9, (7, "+"): 11, (3, "-"): 3, (4, "-"): 5, (5, "-"): 6}
SIZE |= {(6, "-"): 8, (7, "-"): 10, (2, "/"): 3, (4, "/"): 6, (5, "/"): 6, (6, "/"): 9, (7, "/"): 9}


def chord(p, figures, k):
    """The pitch classes that figures ask for over the bass `p` (step, alteration) in the key `k`; None if there is nothing to read. 6 is 6 and 3; 5/ is a diminished fifth with its sixth"""
    marks = re.findall(r"(\d+|_)\s*([+\-!/\\]*)", figures)
    marks = [(int(n) if n != "_" else 3, s) for n, s in marks if n != "_" or s]
    if not marks:
        return None
    have = dict(marks)
    fifth = 0
    if 3 not in have and not {2, 4} & set(have):
        have[3] = ""
    if 2 in have or 4 in have and re.search(r"[+/\\]", have[4]):  # the seventh is in the bass
        have = {2: "", 4: "", 6: "", **have}
    elif 4 in have and 3 in have or 5 in have and "/" in have[5]:
        have = {6: "", **have}
    elif not {5, 6} & set(have):
        fifth = 7 * ("+" in have.get(3, "") or 4 in have)  # over a dominant it is perfect
        have[5] = ""
    if 7 in have and 4 not in have:
        have.setdefault(3, "")
    out = {midi(p) % 12}
    for n, s in have.items():
        a, s = third(k, p[0] + n - 1), s[:1].replace("\\", "/")
        if n in (1, 8, 9):
            continue  # an octave says nothing, and a ninth is a delay of it
        if n == 5 and fifth:
            out.add((midi(p) + fifth) % 12)
        elif (n, s) in SIZE:
            out.add((midi(p) + SIZE[n, s]) % 12)
        else:
            a = {"+": min(1, a + 1), "-": max(-1, a - 1), "!": 0}.get(s, a)
            up = midi((p[0] + n - 1, a)) - midi(p)
            if not s and n == 3:  # over a note that is sharpened, so is its third
                up = max(3, up)
            if not s and n == 6 and "+" in have.get(4, ""):  # and the sixth, over a dominant
                up = 9
            out.add((midi(p) + up) % 12)
    return out


def figured(bars):
    """[(quarter, how long, pitch classes)] for the bass notes with figures. `4 | 3` over a note shares it out"""
    out, q = [], F(0)
    for b in bars:
        for n in b.notes:
            if n.pitch and n.figures:
                bits = [x.strip() for x in n.figures.split("|")]
                for i, x in enumerate(bits):
                    if (c := chord(n.pitch, x, b.key)) is not None:
                        out.append((q + n.d * i / len(bits), n.d / len(bits), c))
            q += n.d
    for i, (a, b) in enumerate(zip(out, out[1:])):
        root = a[2] & b[2]
        if len(root) == 2 and delayed(a[2]) and 0 < b[0] - a[0] - a[1] <= 1:  # the 4 waits for its 3
            out[i] = (a[0], b[0] - a[0], a[2])
    return out


def delayed(pcs):
    """Whether they are a fourth and a fifth over a note"""
    return any({p, (p + 5) % 12, (p + 7) % 12} == pcs for p in pcs)


def quiet(rows, bass, step):
    """The keyboard keeps silent where the bass does"""
    out = []
    for b, row in zip(bass, rows):
        sounds = [any(n.name and n.q <= b.q + k * step < n.q + n.d for n in b.notes) for k in range(len(row))]
        out.append([c if s else "-" for c, s in zip(row, sounds)])
    return out


def check(path, voices):
    """What was written, read again, is what there was in the source"""
    _, mine = copied.read(path)
    for v, (got, bars) in enumerate(zip(mine, voices), 1):
        a = [(n.d, n.midi if n.name else None, n.tie) for b in got for n in b.notes]
        z = [(n.d, midi(n.pitch) if n.pitch else None, n.tie) for b in bars for n in b.notes]
        a, z = map(silence, (a, z))
        assert a == z, (path, f"voice {v}", next((i, x, y) for i, (x, y) in enumerate(zip(a, z)) if x != y))
    return copied.faults(mine)


def silence(notes):
    """Rests in a row are one"""
    out = []
    for d, m, t in notes:
        if m is None and out and out[-1][1] is None:
            out[-1] = (out[-1][0] + d, None, False)
        else:
            out.append((d, m, t))
    return out


def write(path, title, voices, up=0):
    R = [ly.abc(fitted(v)) for v in voices]
    key, sig = R[0][1]
    Path(path).write_text(
        f"X:1\nT:{title}\nM:{sig[0]}/{sig[1]}\nL:1/16\nK:{ly.NAME[key + 4]}\n"
        + "".join(f"V:{i + 1}\n{r[0].strip()}\n" for i, r in enumerate(R)),
        encoding="utf-8",
        newline="\n",
    )
    return check(path, voices)


def span(bars):
    m = [midi(n.pitch) for b in bars for n in b.notes if n.pitch]
    return copied.names(min(m)), copied.names(max(m))


def tell(path, says=False):
    for i, (name, voices, lost) in enumerate(movements(load(path)), 1):
        b = voices[0].bars
        if not b:  # begun by the editor and left empty
            print(f"{i}. {name or '?'}  empty")
            continue
        print(
            f"{i}. {name or '?'}  {b[0].meter[0]}/{b[0].meter[1]}, {ly.NAME[b[0].key + 4]}, {len(b)} bars",
            end="",
        )
        print(f"   not carried over: {dict(lost)}" if lost else "")
        for k, v in enumerate(voices, 1):
            bad = faults(v.bars)
            print(
                f"   {k} {v.name[:14]:14} {v.clef:8} {'-'.join(span(v.bars))}  figures {sum(bool(n.figures.strip('_ ')) for x in v.bars for n in x.notes)}"
                + (
                    f"  do not add up: {', '.join(f'bar {i} ({a} for {z})' for i, a, z in bad[:6])}"
                    if bad
                    else ""
                )
            )
            if says:
                for j, x in enumerate(v.bars):
                    for s in x.says:
                        print(f"      bar {j}: {s}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    A = [x for x in sys.argv[1:] if not re.match(r"-|\w+=", x)]
    O = dict(x.split("=") for x in sys.argv[1:] if re.match(r"\w+=", x))
    if len(A) == 1:
        tell(A[0], "--says" in sys.argv)
        sys.exit()
    _, V, lost = movements(load(A[0]))[int(A[3]) - 1]
    V = [V[int(k) - 1].bars for k in O.get("voices", "1,2").split(",")]
    if "bars" in O:
        a, z = map(int, O["bars"].split("-"))
        V = [v[a : z + 1] for v in V]
    print(A[1], write(A[1] + ".abc", A[2], V), dict(lost))
    if len(V) > 1 and (given := figured(V[-1])):
        step, f = F(O.get("step", 1)), Path(A[1] + ".chords")
        assert not f.exists() or "-f" in sys.argv, (
            f"{f} exists: it may have been corrected by hand (-f writes it again)"
        )
        head, back = copied.read(A[1] + ".abc")
        rows = continuo.harmony(back[0], back[-1], copied.sharps(head["K"]), step, given)
        grid = F(O.get("grid", step))
        rows = [
            [r[int(k * grid / step)] for k in range(math.ceil(sum(n.d for n in b.notes) / grid))]
            for r, b in zip(rows, back[0])
        ]
        continuo.write(quiet(rows, back[-1], grid), grid, f)
