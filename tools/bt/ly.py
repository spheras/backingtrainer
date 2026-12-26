"""Turns simple LilyPond (a voice in a file) into the ABC of scores/abc, so that copied.py can check it, draw it and play it.
  python -m bt.ly OUT.abc 'title' de|nl|it VOICE1.ly [VOICE2.ly] [part=N|part=N-M]        part: a new one begins at every \\time; N-M joins several in one
  A voice may be FILE.ly:name, for a `name = { ... }` with absolute pitches
Where the bars, the keys and the repeats are in a file of their own, `planned` puts them back among the notes; `dacapo` writes out a dance, its double and the dance again, and `rondeau` says where the refrain comes back.
It is read as text: nothing in it is run. What it does not know stops it."""

import re
import sys
from fractions import Fraction as F
from pathlib import Path

TOK = re.compile(
    r'\s+|[-^_]?(?P<cmd>\\[A-Za-z]+)|(?P<str>"[^"]*")|(?P<note>[a-h](?:isis|eses|is|es|s)?(?![a-z])|[rRs](?![a-z]))(?P<oct>[\',]*)[!?]?(?: (?=\d))?(?P<dur>\d+)?(?P<dots>\.*)(?:\*(?P<mul>\d+(?:/\d+)?))?|(?P<sig>\d+/\d+|\d+)|[-^_]?(?P<art>(?<=[-^_])[+|.>-])|[-^_]\s*(?P<txt>\"[^\"]*\")|(?P<other>[{}|~()\[\]=.^_-]|#\S+(?:\s\S+)?)',
    re.S,
)
STEP = "cdefgab"
PC = (0, 2, 4, 5, 7, 9, 11)
NAME = "Ab Eb Bb F C G D A E B".split()
LATIN = dict(zip("do re mi fa sol la si".split(), "cdefgab"))
BARS = {":..:": ":|:", ".|:": "|:", ":|.": ":|"}  # other names of the same bars
MARKS = {
    "trill": "T",
    "prall": "T",
    "fermata": "H",
    "staccato": ".",
    "accent": "L",
    "tenuto": "M",
    "shake": "!prall!",
    "mordent": "!mordent!",
}
LOOKS = set(
    "sk ska skn sn skd skxd skad sknd sku skau sknu kl nm lh nh qbeam nbeam pad stemDown stemUp stemNeutral break noBreak pageBreak pageTurn pageturn".split()
)  # how it is drawn, which is not our business


def body(text, name=""):
    """The inside of \\relative x { ... } and x (or of name = { ... }, and nothing)"""
    text = re.sub(r"%\{.*?%\}|%[^\n]*|\\set[^\n]*|\\context[^\n]*", "", text, flags=re.S)
    text = re.sub(r"[-^_]?\s*\\markup\s*\{[^}]*\}", "", text)
    if not name and "\\relative" not in text:  # a file with nothing but the notes
        return "", text, ""
    m = re.search(
        rf"^{name}\s*=()\s*\{{" if name else r"\\relative\s+([a-h](?:is|es|s)?[',]*)\s*\{", text, re.M
    )
    n, i = 1, m.end()
    while n:
        n += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return m[1], text[m.end() : i - 1], "" if name else text[: m.start()]


def score(text, n):
    """The inside of the \\relative x << ... >> of score number n, a staff after another, as `body` gives it"""
    text = re.sub(r"%\{.*?%\}|%[^\n]*", "", text, flags=re.S)
    text = re.split(r"\\score\s*\{", text)[n]
    m = re.search(r"\\relative\s+([a-h](?:is|es|s)?[',]*)\s*<<", text)
    return m[1], text[m.end() : text.rindex(">>", 0, text.index("\\layout"))], ""


def plain(text):
    """Without what only says how it is drawn"""
    text = re.sub(r"\\(?:once\s*\\)?(?:override|set)\b[^\n]*(?:\n\s*#'[^\n]*)*", "", text)
    text = re.sub(r'[-^_]\s*\\markup\s*\{[^{}"]*"([^"]*)"[^{}]*\}', r'^"\1"', text)
    return text.replace("\\(", "(").replace("\\)", ")").replace("^(", "(")


def latin(text):
    """do re mi, as c d e; and the two endings, each after its word"""
    text = re.sub(
        r"(?<![\\A-Za-z])(do|re|mi|fa|sol|la|si)(dd|bb|d|b)?(?![A-Za-z])",
        lambda m: LATIN[m[1]] + (m[2] or "").replace("d", "is").replace("b", "es"),
        text,
    )
    ends = r"\\alternatives\s*(?:\{([^{}]*)\}|(\S+))\s*(?:\{([^{}]*)\}|(\S+))"
    return re.sub(ends, lambda m: rf"\first {m[1] or m[2]} \second {m[3] or m[4]} ", text)


def small_notes(text, near, name, last):
    """[(step, alter, octave)] of the notes of an ornament, and the last of them, from which the next is counted"""
    few = []
    for g in re.finditer(r"([a-h](?:is|es|s)?)([',]*)\d*", text):
        n, a = name(g[1])
        last = near(last, n) + 7 * (g[2].count("'") - g[2].count(","))
        few.append((n, a, last // 7))
    return few, last


def events(path, de=True, lean=False, n=0):
    """`de`: names of the notes in German, in Dutch or, with None, do re mi. `lean`: French engravings of 1700-1750: the small notes are quavers without a slash, that lean on the beat, and a wave is not a trill. `n`: which score, in a file with several
    [(kind, value)]: ('note', (step 0-6, alter, octave, quarters, marks...)), ('rest', quarters), ('bar', '||'), ('key', sharps), ('time', (n, d)), ('partial', quarters)"""
    path, _, var = str(path).partition(".ly:")
    path += ".ly" * bool(var)
    s = Path(path).read_text(encoding="utf-8")
    if de is None:
        de, lean, s = False, True, latin(s)
    first, s, before = score(s, n) if n else body(plain(s) if lean else s, var)
    s = plain(s) if lean else s
    out = []
    i = 0
    dur = F(1)
    scale = [F(1)]
    stack = []
    sung = False
    wide = 0  # longer slurs, written on a small note, that go on after the great one
    tail = False  # the small notes that come now finish a note
    owed = 0  # slurs that a grace note began: it is drawn with its own

    def name(t):
        if de and t[0] == "h":
            return 6, len(re.findall("is", t[1:])) - len(re.findall("es", t[1:]))
        if de and t == "b":
            return 6, -1
        return STEP.index(t[0]), len(re.findall("is", t[1:])) - len(
            re.findall("es|s$", re.sub("is", "", t[1:]))
        )

    def near(last, n):
        return 21 + n if not first else (k := last - last % 7 + n) + 7 * (k - last < -3) - 7 * (k - last > 3)

    last = (
        7 * (3 + first.count("'") - first.count(",")) + name(re.match("[a-z]+", first)[0])[0] if first else 0
    )
    if m := re.search(r"\\time\s+(\d+)/(\d+)", before):
        out.append(("time", (int(m[1]), int(m[2]))))
    major = {"c": 0, "g": 1, "d": 2, "a": 3, "e": 4, "f": -1, "b" if de else "bes": -2, "es": -3, "as": -4}

    def keyed(t, mode):
        return (
            major[t]
            if mode == "major"
            else major[t] - 3
            if t in major
            else {"fis": 3, "cis": 4, "h" if de else "b": 2}[t]
        )

    if m := re.search(r"\\key\s+([a-h]\w*)\s*\\(\w+)", before):
        out.append(("key", keyed(m[1], m[2])))
    while i < len(s):
        m = TOK.match(s, i)
        assert m, f"{path}: what is this? {s[i : i + 40]!r}"
        i = m.end()
        if m["cmd"]:
            c = m["cmd"][1:]
            if c in ("trill", "prall", "mordent", "fermata", "turn"):
                out.append(("mark", "shake" if lean and c == "prall" else c))
            elif lean and c in ("tr", "st"):
                out.append(("mark", {"tr": "trill", "st": "staccato"}[c]))
            elif lean and c in LOOKS or c in ("fractionTime", "fineMark", "dacapoMark", "dacapoOverrides"):
                pass
            elif (
                lean and c == "mark"
            ):  # "to the first one": `dacapo` writes it out, and `again` "D.C. al Fine"
                i = (
                    re.compile(r'[^"{]*(?:\{[^{}"]*(?:\{[^{}]*\}[^{}]*)*"[^"]*"[^{}]*\}|"[^"]*")')
                    .match(s, i)
                    .end()
                )
            elif c in ("first", "second"):
                out += [("bar", ":|")] * (c == "second") + [("ending", 1 + (c == "second"))]
            elif c in ("tempo", "midiTempo"):
                b = re.compile(r'\s*(?:"([^"]*)"|#\d+)').match(s, i)
                i = b.end()
                if b[1]:
                    out.append(("tempo", b[1]))
            elif c == "new":  # another staff: its first note is counted from the last one of the staff before
                i = re.compile(r"\s*Staff\s*\{").match(s, i).end()
                stack.append("staff")
                out.append(("staff", None))
            elif c == "afterGrace":
                tail = True
            elif c in ("p", "f", "pp", "ff", "mf", "mp"):
                out.append(("word", f"!{c}!"))
            elif c == "repeat":
                i = re.compile(r"\s*volta\s+2\s*\{").match(s, i).end()
                out.append(("bar", "|:"))
                stack.append("repeat")
            elif c == "alternative":
                i = re.compile(r"\s*\{").match(s, i).end()
                stack.append("alternative")
                turn = 0
            elif c in ("grace", "appoggiatura"):
                b = re.compile(r"\s*(?:\{([^}]*)\}|([a-h]\w*[',]*\d*))").match(s, i)
                i = b.end()
                inside = re.sub(r"\\[A-Za-z]+", "", b[1] or b[2])
                if m := re.search(r"[a-h](?:is|es|s)?[',]*(\d+)", inside):
                    dur = F(4, int(m[1]))
                few, last = small_notes(inside, near, name, last)
                out.append(("grace", few, dur) if lean else ("grace", few))
                begun = inside.count("(")
                owed += min(1, begun) if lean else begun
                wide = max(0, begun - 1) if lean else 0
            elif c == "clef":
                i = re.compile(r'\s*("[^"]*"|\w+)').match(s, i).end()
            elif c == "bar":
                b = re.compile(r'\s*"([^"]*)"').match(s, i)
                i = b.end()
                if b[1] != ";:":  # the dashed bar of an editor, who proposes to repeat from there
                    out.append(("bar", BARS.get(b[1], b[1])))
            elif c == "partial":
                b = re.compile(r"\s*(\d+)(\.*)(?:\*(\d+))?").match(s, i)
                i = b.end()
                out.append(("partial", F(4, int(b[1])) * (2 - F(1, 2 ** len(b[2]))) * int(b[3] or 1)))
            elif c == "time":
                b = re.compile(r"\s*(\d+)/(\d+)").match(s, i)
                i = b.end()
                out += [("part", None)] * sung + [("time", (int(b[1]), int(b[2])))]
            elif c == "key":
                b = re.compile(r"\s*([a-h]\w*)\s*\\(\w+)").match(s, i)
                i = b.end()
                out.append(("key", keyed(b[1], b[2])))
            elif c == "times":
                b = re.compile(r"\s*(\d+)/(\d+)\s*\{").match(s, i)
                i = b.end()
                scale.append(F(int(b[1]), int(b[2])))
                stack.append("times")
            else:
                raise AssertionError(f"{path}: \\{c} at {s[i : i + 30]!r}")
        elif m["art"]:
            out.append(
                (
                    "mark",
                    {"+": "trill", "|": "staccato", ".": "staccato", ">": "accent", "-": "tenuto"}[m["art"]],
                )
            )
        elif m["txt"]:
            out.append(("word", f'"^{m["txt"][1:-1]}"'))
        elif m["note"]:
            sung = True
            if m["dur"]:
                dur = F(4, int(m["dur"])) * (2 - F(1, 2 ** len(m["dots"]))) * F(m["mul"] or 1)
            d = dur * scale[-1]
            if m["note"] in "rRs":
                out.append(("rest", d, 3) if len(scale) > 1 else ("rest", d))
                continue
            n, a = name(m["note"])
            k = near(last, n)
            k += 7 * (m["oct"].count("'") - m["oct"].count(","))
            last = k
            out.append(("note", [n, a, k // 7, d, len(scale) > 1]))
            out += [("(", None)] * wide
            wide = 0
        elif m["other"] == ")" and owed:
            owed -= 1
        elif m["other"] in ("~", "(", ")"):
            out.append((m["other"], None))
        elif m["other"] == "{" and tail:
            b = re.compile(r"([^}]*)\}").match(s, i)
            i = b.end()
            few, last = small_notes(re.sub(r"\\[A-Za-z]+", "", b[1]), near, name, last)
            if ")" in b[1]:  # the slur that joins them to their note is drawn with them
                k = max(j for j, x in enumerate(out) if x[0] == "(")
                assert not any(x[0] in ("note", "rest") for x in out[k:]), s[i - 30 : i]
                out.pop(k)
            else:  # or to the next one, and then there is no slur to draw
                owed += lean and b[1].count("(")
            out.append(("after", few))
            tail = False
        elif m["other"] == "{":
            assert stack and stack[-1] == "alternative", s[i - 20 : i + 20]
            turn += 1
            stack.append("ending")
            out.append(("ending", turn))
        elif m["other"] == "}":
            x = stack.pop()
            if x == "times":
                scale.pop()
            elif x == "repeat" and not re.match(r"\s*\\alternative", s[i:]) or x == "ending" and turn == 1:
                out.append(("bar", ":|"))
        elif m["other"] == "|":
            out.append(("check", None))
        elif m["other"] in ("[", "]") or not m[0].strip():
            pass
        else:
            raise AssertionError(f"{path}: {m[0]!r} at {s[i : i + 30]!r}")
    return out


def size(d, unit):
    x = d / unit
    return (
        ""
        if x == 1
        else str(x)
        if x.denominator == 1
        else f"{x.numerator if x.numerator > 1 else ''}/{x.denominator}"
    )


def parts(ev):
    """What there is between one \\time and the next, each with the key in which it begins"""
    out, key = [[]], None
    for x in ev:
        if x[0] == "part":
            out.append([("key", key)] if key is not None else [])
            continue
        if x[0] == "key":
            key = x[1]
        out[-1].append(x)
    return out


def seamed(ev):
    """A note that runs over the bar line, as the old engravers wrote it with a dot, becomes two tied ones"""
    sig = next((x[1] for x in ev if x[0] == "time"), (4, 4))
    full, at, out = F(sig[0] * 4, sig[1]), F(0), []
    owed = []  # what ends with the note, kept for its second half
    for x in ev:
        if owed and x[0] not in ("mark", "word", "("):
            out += owed
            owed = []
        if x[0] == "partial":
            at = full - x[1]
        elif x[0] == "time":
            full, at = F(x[1][0] * 4, x[1][1]), F(0)
        elif x[0] == "rest":
            at = (at + x[1]) % full
        elif x[0] == "note":
            n, a, o, d, three = x[1]
            if at + d > full and at and not three:
                out.append(("note", [n, a, o, full - at, three]))
                owed = [("~", None), ("note", [n, a, o, at + d - full, three])]
                at = at + d - full
                continue
            at = (at + d) % full
        out.append(x)
    return out + owed


def abc(ev, unit=F(1, 4)):
    """-> the voice in ABC, with its bar lines where they fall, and its head"""
    ev = seamed([x for x in ev if x[0] not in ("check", "tempo")])
    key = next((x[1] for x in ev if x[0] == "key"), 0)
    sig = next((x[1] for x in ev if x[0] == "time"), (4, 4))
    full = F(sig[0] * 4, sig[1])
    at = F(0)
    out = []
    seen = {}

    def fresh():
        return dict.fromkeys(
            ([3, 0, 4, 1, 5, 2, 6] if key > 0 else [6, 2, 5, 1, 4, 0, 3])[: abs(key)], 1 if key > 0 else -1
        )

    def pulse():
        return (
            full
            if sig[1] == 8 and sig[0] == 3
            else F(3, 2)
            if sig[1] == 8 and sig[0] % 3 == 0
            else F(2)
            if sig[1] == 2
            else F(1)
        )

    def sign(n, a, o):
        """The accidental to write, if the key and the bar do not give it already"""
        was = seen.get((n, o), base.get(n, 0))
        seen[(n, o)] = a
        return "" if was == a else {0: "=", 1: "^", 2: "^^", -1: "_", -2: "__"}[a]

    base, beat = fresh(), pulse()
    trip = 0  # notes left in the triplet
    bars = 0
    head = (key, sig)
    tiny = ""
    for j, (k, v, *_) in enumerate(ev):
        if k in ("key", "time") and not any(x[0] in ("note", "rest") for x in ev[:j]):
            continue
        if k == "partial":
            at = full - v
        elif k == "grace":
            lean = ev[j][2] if len(ev[j]) > 2 else 0  # their written length, if they lean on the beat
            few = "".join(
                sign(n, a, o)
                + (STEP[n].upper() + "," * (4 - o) if o <= 4 else STEP[n] + "'" * (o - 5))
                + ((size(lean, unit) or "1") if lean else "")
                for n, a, o in v
            )
            tiny = "{" + few + "}"
        elif k == "after":
            shut = (
                "|" in out[-1]
            )  # they belong to the bar that has just been closed: each says its accidental
            note = "".join(
                ({0: "=", 1: "^", -1: "_"}[a] if shut else sign(n, a, o))
                + (STEP[n].upper() + "," * (4 - o) if o <= 4 else STEP[n] + "'" * (o - 5))
                for n, a, o in v
            )
            if shut:
                out[-1], note = "", f"{{>{note}}}{out[-1]}"
            else:
                note = f"{{>{note}}}"
            out.append(note)
        elif k == "ending":
            out.append(f" [{v} ")
        elif k in ("note", "rest"):
            after = ev[
                j + 1 : next(
                    (
                        i
                        for i in range(j + 1, len(ev))
                        if ev[i][0]
                        in ("note", "rest", "bar", "partial", "grace", "after", "ending", "key", "time")
                    ),
                    len(ev),
                )
            ]
            marks = [x[0] if x[0] in "~()" else x[1] for x in after if x[0] != "word"]
            words = "".join(x[1] for x in after if x[0] == "word")
            d = v[3] if k == "note" else v
            if out and out[-1] != " " and (at % beat == 0 or d >= 1):
                out.append(" ")
            if k == "rest" and len(ev[j]) > 2 and trip == 0:
                mark, trip = triplet(ev, j)
                out.append(mark)
            if k == "rest":
                while d > 0:
                    x = min(d, full - at)
                    three = len(ev[j]) > 2
                    out.append(words + f"z{size(x * F(3, 2) if three else x, unit)}")
                    words = ""
                    trip -= three
                    at += x
                    d -= x
                    at, bars = line(out, at, full, bars, seen)
                continue
            n, a, o, d, three = v
            tail = ""
            if three and trip == 0:
                mark, trip = triplet(ev, j)
                out.append(mark)
            real = d * F(3, 2) if three else d
            trip -= three
            for x in sorted(marks, key=lambda x: x == ")"):  # the tie goes with its note
                tail += {"~": "-", ")": ")"}.get(x, "")
            pre = "".join(
                MARKS[x] for x in sorted(marks, key=lambda x: x in ("shake", "mordent")) if x in MARKS
            )
            pre = words + "(" * marks.count("(") + tiny + pre
            tiny = ""
            acc = sign(n, a, o)
            assert at + d <= full, f"bar {bars}: a note over the bar line"
            low = o <= 4
            out.append(
                pre
                + acc
                + (STEP[n].upper() if low else STEP[n])
                + ("," * (4 - o) if low else "'" * (o - 5))
                + size(real, unit)
                + tail
            )
            at += d
            at, bars = line(out, at, full, bars, seen)
        elif k == "bar":
            if out and out[-1].strip() == "|":
                out[-1] = ""
            out.append({":|:": " :|: ", ":|": " :| ", "||": " || ", "|.": " |] ", "|:": " |: "}[v])
            seen.clear()
        elif k == "key":
            if v != key:
                key = v
                base = fresh()
                out.append(f"[K:{NAME[v + 4]}]")
                seen.clear()
        elif k == "time":
            if (
                at and "|" not in out[-2 if out[-1].startswith("[K:") else -1]
            ):  # a short bar before the change
                out.append(" | ")
            at, sig = F(0), v
            full = F(sig[0] * 4, sig[1])
            beat = pulse()
            out.append(f"[M:{sig[0]}/{sig[1]}]")
            seen.clear()
    text = re.sub(r"\|\s*(:\|:?|\|:|\|\||\|\])", r"\1", "".join(out))
    return re.sub(r":\|:?\s*\|:", ":|:", re.sub(r":\|:\s*$", ":|", text.strip())), head


def triplet(ev, j):
    """How to write the triplet that begins in the event `j`, and how many notes it has: three, unless they are unequal"""
    d, n = F(0), 0
    for x in ev[j:]:
        if x[0] in ("note", "rest"):
            d += x[1][3] if x[0] == "note" else x[1]
            n += 1
            if n > 1 and d.denominator % 3:  # a dotted note alone is not a whole one
                break
    return "(3" if n == 3 else f"(3:2:{n}", n


def line(out, at, full, bars, seen):
    if at < full:
        return at, bars
    out.append(" | " if (bars + 1) % 6 else " |\n")
    seen.clear()
    return F(0), bars + 1


def spans(ev):
    """[(event, where it falls, in quarters)]"""
    q, out = F(0), []
    for x in ev:
        out.append((x, q))
        q += x[1][3] if x[0] == "note" else x[1] if x[0] == "rest" else 0
    return out


def planned(plan, ev):
    """The voice `ev` with the bars, keys, meters and repeats of `plan`, a voice of silences only"""
    todo = [(x, q) for x, q in spans(plan) if x[0] not in ("rest", "part", "check")]
    long, own = (spans([*v, ("end", None)])[-1][1] for v in (plan, ev))
    assert long == own, f"the plan lasts {long} quarters and the voice {own}"
    out, said = [], []

    def due(q):
        while todo and todo[0][1] <= q:
            x = todo.pop(0)[0]
            if x[0] == "tempo":
                said.append(("word", f'"^{x[1]}"'))
            else:
                out.append(x)

    for x, q in spans(ev):
        if x[0] in ("key", "time", "partial", "part", "bar"):
            continue
        if x[0] in ("note", "grace", "rest"):
            due(q)
        end = q + x[1] if x[0] == "rest" else q
        cuts = sorted({y for _, y in todo if q < y < end}) if x[0] == "rest" else []
        for a in cuts:  # a long silence is cut where the plan has something to say
            out += [("rest", a - q), *said]
            said.clear()
            q = a
            due(q)
        out.append(("rest", end - q) if x[0] == "rest" else x)
        if x[0] in ("note", "rest"):
            out += said
            said.clear()
    due(long)
    return entered(out)


def entered(ev):
    """Where the first time through ends on a whole bar, its last notes are already the upbeat: the repeat goes back to the bar after it"""
    up = next((x[1] for x in ev if x[0] == "partial"), 0)
    time = next((x[1] for x in ev if x[0] == "time"), (4, 4))
    turn = next((q for x, q in spans(ev) if x[0] == "bar" and x[1].startswith(":")), None)
    if not up or turn is None or (turn - up) % F(4 * time[0], time[1]):
        return ev
    k = next(i for i, (x, q) in enumerate(spans(ev)) if q == up and x[0] in ("note", "rest", "grace"))
    return [*ev[:k], ("bar", "|:"), *ev[k:]]


def once(ev):
    """Without its repeats and with the second endings: how a dance is played when it comes back after another"""
    out, skip = [], False
    for x in ev:
        if x[0] == "ending":
            skip = x[1] == 1
        elif skip or x[0] == "word":
            continue
        elif x[0] == "bar" and ":" in x[1]:
            if x[1] != "|:" and out[-1][0] != "bar":
                out.append(("bar", "||"))
        else:
            out.append(x)
    return out[:-1] if out[-1][0] == "bar" else out


def titled(ev, name):
    """Says something above the first note"""
    k = next(i for i, x in enumerate(ev) if x[0] in ("note", "rest"))
    return [*ev[: k + 1], ("word", f'"^{name}"'), *ev[k + 1 :]]


def room(ev, entry, time):
    """The last note a little shorter where a dance ends on a whole bar and the next begins before the bar line: that upbeat belongs in its last bar"""
    m, size = next(x[1] for x in ev if x[0] == "time"), F(4 * time[0], time[1])
    up = next((x[1] for x in entry if x[0] == "partial"), F(0))
    begun = next((x[1] for x in ev if x[0] == "partial"), F(0))
    k = max(i for i, x in enumerate(ev) if x[0] in ("note", "rest"))
    long = spans([*ev, ("end", None)])[-1][1]
    if not up or m != time or (long - begun) % size or ev[k][0] == "rest" or ev[k][1][3] <= up:
        return ev
    return [*ev[:k], ("note", (*ev[k][1][:3], ev[k][1][3] - up, *ev[k][1][4:])), *ev[k + 1 :]]


def dacapo(one, two, names):
    """A dance, its double, and the dance again without repeats: what "to the first one" asks for"""
    one, two = ([x for x in v if x[0] != "check"] for v in (one, two))
    key, time = (next(x for x in one if x[0] == k) for k in ("key", "time"))
    after = next(x[1] for x in two if x[0] == "time")
    seams = room(one, two, after), room(two, one, time[1])
    closed = [v if v[-1][0] == "bar" else [*v, ("bar", "||")] for v in seams]
    turns = [x[1] for x in two if x[0] == "bar" and ":" in x[1]]
    if (
        turns and turns[0] != "|:" and ":" not in closed[0][-1][1]
    ):  # its first repeat goes back to its own beginning
        k = next(i for i, x in enumerate(closed[1]) if x[0] in ("partial", "note", "rest", "grace"))
        closed[1] = [*closed[1][:k], ("bar", "|:"), *closed[1][k:]]
    back = [x for x in once(one) if x not in (key, time)]
    return [
        *titled(closed[0], names[0]),
        *titled(closed[1], names[1]),
        time,
        key,
        *titled(back, names[0]),
        ("bar", "|."),
    ]


def again(ev, size=None):
    """A rondeau that ends in Da Capo: its refrain, which goes up to the first repeat or lasts `size` quarters, written once more at the end. A fermata there is for that last time"""
    k = next(i for i, (x, q) in enumerate(spans(ev)) if (x == ("bar", ":|") if size is None else q == size))
    first = [x for x in ev[:k] if x[0] not in ("key", "time", "partial", "check", "word")]
    rest = ev[:-1] if ev[-1][0] == "bar" else ev
    rest = [x for i, x in enumerate(rest) if i > k or x != ("mark", "fermata")]
    return [*rest, ("bar", "||"), *first, ("bar", "|.")]


def rondeau(voices, size, alike=0.6):
    """Says above the notes where the refrain comes back and where each couplet begins. `size`: quarters of the refrain, which opens the piece. It is known by its notes in both voices, `alike` of them at least, because it may come back a little changed. -> the voices, and where each part begins"""
    notes = [{(q, *x[1][:4]) for x, q in spans(v) if x[0] == "note"} for v in voices]
    end = max(q + d for n in notes for q, *_, d in n)
    first = [[x for x in v if x[0] < size] for v in notes]

    def same(a):
        return sum((q + a, *x) in v for v, f in zip(notes, first) for q, *x in f) / sum(map(len, first))

    back, a = [], size
    while a < end:
        hit = same(a) >= alike
        back += [a] * hit
        a += size if hit else F(1, 2)
    marks, a = {F(0): "Refrain"}, size
    for b in [*back, end]:
        if b - a >= size / 4:  # and not the last note, held a little longer
            marks[a] = f"Couplet {sum('C' in x for x in marks.values()) + 1}"
        if b < end:
            marks[b] = "Refrain"
        a = b + size
    out = []
    for v in voices:
        cut = []
        for x, q in spans(v):  # a silence may run over the seam
            if x[0] == "rest":
                edges = [q, *(b for b in marks if q < b < q + x[1]), q + x[1]]
                cut += [("rest", b - a) for a, b in zip(edges, edges[1:])]
            else:
                cut.append(x)
        todo, w = dict(marks), []
        for x, q in spans(cut):
            w.append(x)
            if x[0] in ("note", "rest") and todo and q >= min(todo):  # a held note may cross it too
                w.append(("word", f'"^{todo.pop(min(todo))}"'))
        out.append(w)
    return out, marks


def write(dst, title, voices, key=None):
    """`key`: the sharps of the key signature to write, when the old edition leaves a flat out of it"""
    if key is not None:
        voices = [[("key", key), *(x for x in v if x[0] != "key")] for v in voices]
    R = [abc(v) for v in voices]
    k, sig = R[0][1]
    assert all(r[1] == R[0][1] for r in R), [r[1] for r in R]
    Path(dst).write_text(
        f"X:1\nT:{title}\nM:{sig[0]}/{sig[1]}\nL:1/16\nK:{NAME[k + 4]}\n"
        + "".join(f"V:{i + 1}\n{r[0].strip()}\n" for i, r in enumerate(R)),
        encoding="utf-8",
        newline="\n",
    )


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    dst, title, tongue, *src = sys.argv[1:]
    k, _, to = next((x[5:] for x in src if x.startswith("part=")), "1").partition("-")
    V = [
        sum(parts(events(f, {"de": True, "it": None}.get(tongue, False)))[int(k) - 1 : int(to or k)], [])
        for f in src
        if not f.startswith("part=")
    ]
    for v in V[1:]:
        if not any(k == "time" for k, _ in v):
            v.insert(0, next(x for x in V[0] if x[0] == "time"))
    write(dst, title, V)
