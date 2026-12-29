"""python tests/library_test.py     the program for people who make libraries: it says the same as the app, it plays the repeats as Verovio does, and it explains each fault"""

import json
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bt import library as L

HERE = Path(L.__file__).resolve().parent.parent
APP = HERE.parent / "app"
DATA = json.loads((APP / "tests/format.json").read_text("utf-8"))

# The rules of the app and those of this program are the same, and give the same answer to each case
for k, v in L.SCHEMAS.items():
    kept = json.loads((APP / f"src/core/schemas/{k}.json").read_text("utf-8"))
    assert {x: y for x, y in kept.items() if x not in ("$schema", "title")} == v, (
        f"{k}.json is old: python -m bt.library schemas ../app/src/core/schemas"
    )
for what, why, by, good in DATA["cases"]:
    x = {k: v for k, v in {**DATA[what], **by}.items() if v is not None}
    e = L.wrong(x, L.SCHEMAS[what])
    if not e and what in ("card", "piece"):
        e = L.sense(x if what == "card" else DATA["card"], x if what == "piece" else None)
    if not e and what == "teacher":
        e = L.amiss(x)
    assert (e is None) == good, (what, why, e)
print(len(DATA["cases"]), "cases of the format")

# ── Repeats ──
TOP = '<?xml version="1.0"?><score-partwise version="4.0"><part-list><score-part id="P1"><part-name>F</part-name></score-part></part-list>'
SIGNS = "<attributes><divisions>1</divisions><key><fifths>0</fifths></key><time><beats>4</beats><beat-type>4</beat-type></time><clef><sign>G</sign><line>2</line></clef></attributes>"


def bar(step, before="", after="", head=""):
    return f"{before}{head}<note><pitch><step>{step}</step><octave>5</octave></pitch><duration>4</duration><type>whole</type></note>{after}"


def score(*bars, top=SIGNS):
    ms = "".join(f'<measure number="{i + 1}">{"" if i else top}{b}</measure>' for i, b in enumerate(bars))
    return f'{TOP}<part id="P1">{ms}</part></score-partwise>'.encode()


GO = '<barline location="left"><repeat direction="forward"/></barline>'
BACK = '<barline location="right"><repeat direction="backward"/></barline>'


def volta(n, back=True):
    a = f'<barline location="left"><ending number="{n}" type="start"/></barline>'
    r = '<repeat direction="backward"/>' if back else ""
    b = f'<barline location="right"><ending number="{n}" type="stop"/>{r}</barline>'
    return a, b


def said(word, sound=""):
    return f"<direction><direction-type>{word}</direction-type>{sound}</direction>"


def words(s, sound):
    return said(f"<words>{s}</words>", f'<sound {sound}="yes"/>')


def played(data):
    s = L.Score(data)
    return "".join("CDEFGAB"[[0, 2, 4, 5, 7, 9, 11].index(n[2] % 12)] for n in s.notes)


CASES = [
    ("CDEF", score(*map(bar, "CDEF"))),
    ("CDEDEF", score(bar("C"), bar("D", GO), bar("E", "", BACK), bar("F"))),
    ("CDCDE", score(bar("C"), bar("D", "", BACK), bar("E"))),
    ("CDCDEFEF", score(bar("C"), bar("D", "", BACK), bar("E", GO), bar("F", "", BACK))),
    ("CDCEF", score(bar("C", GO), bar("D", *volta(1)), bar("E", *volta(2, False)), bar("F"))),
    (
        "CDCEFGFAB",
        score(
            bar("C", GO),
            bar("D", *volta(1)),
            bar("E", *volta(2, False)),
            bar("F", GO),
            bar("G", *volta(1)),
            bar("A", *volta(2, False)),
            bar("B"),
        ),
    ),
    ("CDC", score(bar("C", "", words("Fine", "fine")), bar("D", "", words("D.C. al Fine", "dacapo")))),
]
try:
    import verovio
except ImportError:
    verovio = None
    print("without Verovio: the repeats are not compared with it")


def drawn(data):
    v = verovio.toolkit()
    v.setOptions({"inputFrom": "musicxml"})
    assert v.loadData(data.decode())
    v.renderToMIDI()
    tm = v.renderToTimemap({"includeMeasures": True})
    notes = [(e["qstamp"], v.getMIDIValuesForElement(i)["pitch"]) for e in tm for i in e.get("on", [])]
    return notes, tm[-1]["qstamp"], len({e["qstamp"] for e in tm if "measureOn" in e})


for want, data in CASES:
    s = L.Score(data)
    assert played(data) == want, (want, played(data))
    assert b"<repeat" not in s.data and b"<ending" not in s.data
    if verovio:
        mine = [(float(q), m) for q, _, m in s.notes]
        assert drawn(data)[0] == mine, (want, "Verovio reads something else")
        assert drawn(s.data) == (mine, float(s.end), len(s.bars)), (want, "once written out")
# Small notes: crushed before the beat they do not count, and leaning on it they take half of the note, as Verovio does


def tiny(how):
    return f"<note><grace{how}/><pitch><step>A</step><octave>5</octave></pitch><type>quarter</type></note>"


for how, want in ((' slash="yes"', [(0, 72)]), (' slash="no"', [(0, 81), (2, 72)]), ("", [(0, 81), (2, 72)])):
    data = score(bar("C", tiny(how)), bar("D"))
    assert [(float(q), m) for q, _, m in L.Score(data).notes] == [*want, (4, 74)], how
    if verovio and "yes" not in how:
        assert drawn(data)[0] == [*want, (4, 74)], how
# What Verovio does not follow: a repeat that begins where the one before ends, three times, and the coda
assert played(score(bar("C"), bar("D", "", BACK), bar("E"), bar("F", "", BACK))) == "CDCDEFEF"
assert (
    played(score(bar("C", GO), bar("D", *volta("1, 2")), bar("E", *volta(3, False)), bar("F"))) == "CDCDCEF"
)
assert (
    played(
        score(
            bar("C"),
            bar("D", said("<segno/>", '<sound segno="s"/>')),
            bar("E", "", words("To Coda", "tocoda")),
            bar("F", "", words("D.S. al Coda", "dalsegno")),
            bar("G", said("<coda/>", '<sound coda="c"/>')),
        )
    )
    == "CDEFDEG"
)
# Coming back from another key, the first one has to be written again
sharp = "<attributes><key><fifths>1</fifths></key></attributes>"
s = L.Score(score(bar("C", GO), bar("F", head=sharp, after=BACK), bar("G")))
ks = [m.findtext("attributes/key/fifths") for m in L.ET.fromstring(s.data).iter("measure")]
assert ks == ["0", "1", "0", "1", None], ks
print(len(CASES) + 4, "ways of repeating")


# ── The faults ──
def fails(f, *words):
    try:
        f()
    except L.Fault as e:
        assert all(w in str(e) for w in words), (words, str(e))
        return
    raise AssertionError(f"it said nothing: {words}")


def quiet(f, *a):
    out, sys.stdout = (
        sys.stdout,
        open(Path(tempfile.gettempdir()) / "library-test.txt", "w", encoding="utf-8"),
    )
    try:
        return f(*a)
    finally:
        sys.stdout.close()
        sys.stdout = out


def fail():
    raise L.Fault("")


def heard(f, *a):
    try:
        quiet(f, *a)
    except L.Fault as e:
        return str(e) + (Path(tempfile.gettempdir()) / "library-test.txt").read_text("utf-8")
    raise AssertionError("it should not be all right")


b_flat = SIGNS.replace("</clef>", "</clef><transpose><chromatic>-2</chromatic></transpose>")
fails(lambda: L.Score(score(bar("C"), top=b_flat)), "Concert pitch")
fails(lambda: L.Score(b"<html/>"), "MusicXML")
fails(lambda: L.Score(b"MThd"), "MusicXML")
fails(lambda: L.Score(score("<note><rest/><duration>4</duration></note>")), "no notes")
fails(lambda: L.mp3(b"RIFF" + bytes(9000)), "not an mp3")

example = HERE.parent / "docs/example-library"
with tempfile.TemporaryDirectory() as tmp:
    t = Path(tmp)
    quiet(L.new, t / "a")
    assert "still to be written" in heard(L.build, t / "a")
    page = (t / "a/library.txt").read_text("utf-8")
    for x in ("name", "about", "by"):
        page = page.replace(f"{x}: {L.FILL}", f"{x}: Ana")
    (t / "a/library.txt").write_text(page.replace(f"contact: {L.FILL}", "contact: ana@example.org"), "utf-8")
    assert "no scores" in heard(L.build, t / "a")
    P = t / "a/pieces"
    (P / "My Waltz.musicxml").write_bytes(score(*map(bar, "CDEFGC")))
    assert "where does the music come from" in heard(L.build, t / "a")
    about = P / "My Waltz.txt"
    for text, why in (
        ("right: mine", "did you mean “rights”?"),
        ("rights", "a name, a colon"),
        ("rights: mine\nlevel: hard", "not a number"),
        ("rights: mine\nlevel: 9", "between 1 and 5"),
        ("rights: mine\nkey: Sol mayor", "like “G major”"),
        ("rights: mine\ncolours: red blue green", "palette[0]"),
        ("rights: mine\nrights: yours", "twice"),
        ("rights: mine\nsource: www.example.org", "source"),
    ):
        about.write_text(text, "utf-8")
        assert why in heard(L.build, t / "a"), (text, why, heard(L.build, t / "a"))
    about.write_text("rights: mine\n  and nobody else’s\ncomposer: Ana\ntitle.es: Mi vals", "cp1252")
    site = quiet(L.build, t / "a")
    x = json.loads((site / "my-waltz/piece.json").read_text("utf-8"))
    assert (x["title"], x["rights"], x["bars"], x["keyName"]) == (
        "My Waltz",
        "mine and nobody else’s",
        6,
        "C major",
    ), x
    assert json.loads((site / "es.json").read_text("utf-8")) == {"my-waltz": {"title": "Mi vals"}}
    # What another program knows of the piece
    more = P / "My Waltz.more.json"
    for text, why in (
        ('{"solo": []}', "only map, played"),
        ('{"map": {"q": [0, 12], "t": [1, 9]}}', "does not end where the score does"),
        ('{"played": 3}', "played"),
    ):
        more.write_text(text, "utf-8")
        assert why in heard(L.build, t / "a"), (text, heard(L.build, t / "a"))
    more.write_text('{"map": {"q": [0, 24], "t": [1, 9]}, "swing": true}', "utf-8")
    x = json.loads((quiet(L.build, t / "a") / "my-waltz/piece.json").read_text("utf-8"))
    assert x["swing"] and x["map"]["t"] == [1, 9] and 9 < x["duration"] < 13, x
    more.unlink()
    # The movements of a work are joined by their titles
    for i in (1, 2):
        (P / f"sonata-{i}.musicxml").write_bytes(score(*map(bar, "CDE")))
        (P / f"sonata-{i}.txt").write_text(
            f"title: Sonata\nsubtitle: Op. 1 · Part {i}\nrights: mine", "utf-8"
        )
    quiet(L.build, t / "a")
    index = json.loads((site / "index.json").read_text("utf-8"))
    assert [p["title"] for p in index["pieces"]] == ["My Waltz", "Sonata · 1", "Sonata · 2"], index
    # Somebody who teaches with it: the folder `teacher`
    T = t / "a/teacher"
    T.mkdir()
    ana = json.loads(json.dumps(DATA["teacher"]))
    del ana["instrument"]["tones"], ana["instrument"]["line"]
    ana["course"][0]["works"] = ["my-waltz"]
    ana["notes"] = {}

    def teach(x):
        (T / "teacher.json").write_text(json.dumps(x), "utf-8")

    teach(ana)
    assert "needs a face" in heard(L.build, t / "a")

    def drawn_as(w):
        return b"RIFF" + bytes(4) + b"WEBPVP8X" + bytes(8) + (w - 1).to_bytes(3, "little") + bytes(3)

    (T / "face.webp").write_bytes(b"GIF89a" + bytes(40))
    assert "not a WebP" in heard(L.build, t / "a")
    (T / "face.webp").write_bytes(drawn_as(9000))
    assert "pixels" in heard(L.build, t / "a")
    (T / "face.webp").write_bytes(drawn_as(600))
    (T / "es.json").write_text('{"Good morning. Shall we play?": "Buenos días. ¿Tocamos?"}', "utf-8")
    assert "sentences are not there" in heard(L.build, t / "a")
    (T / "es.json").unlink()
    ana["course"][0]["works"] = ["my-waltz", "greensleeves"]
    teach(ana)
    assert "1 pieces are not in this library" in heard(lambda x: (L.build(x), fail()), t / "a")
    # What a lesson about the instrument speaks of has to be there
    page = lambda x, **what: x["lessons"][0]["steps"][0].update(what)  # noqa: E731

    def grip(x, tip, **what):
        x["instrument"]["grip"] = {
            "picture": "lesson-g",
            "size": [90, 60],
            "tips": {"left": {"index": tip}},
            **what,
        }

    def solid(names, **more):
        g = {
            "asset": {"version": "2.0", "copyright": "Ana, CC BY 4.0"},
            "scenes": [{"nodes": list(range(len(names)))}],
            "nodes": [{"name": n} for n in names],
            "accessors": [{"type": "SCALAR", "count": 300}],
        } | more
        j = json.dumps(g).encode()
        return b"glTF" + bytes(8) + len(j).to_bytes(4, "little") + b"JSON" + j

    def planned(x, **unit):
        x["plan"] = {"strands": [{"id": "sound", "title": "The sound", "why": "So that it is yours."}]}
        x["course"][0].update(unit)

    need = {"t", "1"}
    assert L.solid(solid(["body", "t", "1"]), need) is None
    for b, says in (
        (b"RIFF" + bytes(40), "not a binary glTF"),
        (solid(["body", "t"]), "called 1, which is pressed"),
        (solid(["t", "1"], asset={"version": "2.0"}), "whose is it"),
        (solid(["t", "1"], images=[{"uri": "https://example.org/a.png"}]), "inside of it"),
        (solid(["t", "1"], extensionsRequired=["KHR_draco_mesh_compression"]), "does not know KHR_draco"),
        (solid(["t", "1"], accessors=[{"type": "SCALAR", "count": 900_000}]), "300000 triangles"),
        (solid(["t", "1"], scenes=[]), "cannot be read"),
    ):
        assert says in (L.solid(b, need) or ""), (says, L.solid(b, need))

    for change, says in (
        (lambda x: x["instrument"]["positions"][0].update(press=["t", "9"]), "there is no 9 in the board"),
        (lambda x: x["instrument"]["positions"][1].update(kind="Swiss"), "is not one of its kinds"),
        (lambda x: x["instrument"]["board"]["parts"][0].update(id="t"), "t is there twice"),
        (lambda x: grip(x, [95, 10]), "the left index is out of what is seen"),
        (lambda x: grip(x, [20, 10], view=[30, 0, 60, 60]), "the left index is out of what is seen"),
        (lambda x: grip(x, [40, 10], view=[40, 0, 60, 60]), "it goes out of the picture"),
        (lambda x: grip(x, [20, 10]), "lesson-g.webp"),
        (lambda x: x["course"][0].update(lessons=["c"]), "there is no lesson c"),
        (lambda x: x["lessons"][0].pop("steps"), "how-to-hold-it is empty"),
        (lambda x: x["lessons"][1].update(notes=[60]), "teaches the note 60"),
        (lambda x: x["lessons"][0]["steps"][0].update(picture="lesson-hands"), "lesson-hands.webp"),
        (lambda x: page(x, show={"press": ["9"]}), "page 1: there is no 9 in the board"),
        (lambda x: page(x, show={}, check=["Sit up"]), "one thing in each page"),
        (lambda x: page(x, hands={"left": ["t", "9", "", "", ""]}), "there is no 9 in the board"),
        (lambda x: page(x, find={"any": True}), "it wants notes, or parts"),
        (lambda x: page(x, find={"notes": [60]}), "the note 60 has no position"),
        (lambda x: page(x, tune={"music": "C4 C4"}), "the note C4 has no position"),
        (lambda x: page(x, tune={"music": "B5 B5", "words": ["la"]}), "2 notes, and 1 words"),
        (lambda x: page(x, ask={"ask": "Which?", "say": ["a", "A"]}), "answers are the same"),
        (lambda x: page(x, order=[{"says": "a"}, {"says": "a"}]), "two cards are the same"),
        (lambda x: page(x, blow={"seconds": 40}), "seconds"),
        (lambda x: page(x, ask={"ask": "Which?", "say": ["a", "b"], "picture": "lesson-x"}), "lesson-x.webp"),
        (lambda x: page(x, spot={"music": "G4 A4 | B4:2", "bars": [3]}), "spot"),
        (lambda x: planned(x, practice={"breath": ["x.hold.new.long"]}), "there is no such strand"),
        (lambda x: planned(x, practice={"sound": ["x.hold.C6.long"]}), "asks for C6"),
        (lambda x: planned(x, practice={"sound": ["x.hold.new.loud"]}), "x.hold.new.loud"),
        (lambda x: planned(x, practice={"sound": ["x.hold.new.long"] * 2}), "is there twice"),
        (lambda x: planned(x, week=[["sound"], ["fingers"]]), "there is no strand fingers"),
        (
            lambda x: planned(
                x, trial=[{"title": t, "says": "So.", "of": ["my-waltz"], "marks": 40} for t in "ab"]
            ),
            "add up to 80",
        ),
        (
            lambda x: planned(
                x,
                trial=[{"title": t, "says": "So.", "of": ["my-waltz"], "marks": 50, "draw": 2} for t in "ab"],
            ),
            "fewer than are drawn",
        ),
        (lambda x: x["exams"].append(x["exams"][0]), "is there twice"),
        (lambda x: x["exams"][0]["questions"][0].update(say=["Three", "three"]), "answers are the same"),
        (lambda x: x["exams"][0]["questions"][0].update(hear=True), "it has no music"),
        (lambda x: x["exams"][0]["questions"][1].update(music="H4"), "question"),
        (lambda x: x["exams"][0]["questions"][1].update(music="G4:7"), "question"),
        (lambda x: x["exams"][0]["questions"][0].update(picture="lesson-parts"), "lesson-parts.webp"),
        (lambda x: x["exams"][0]["questions"].append(x["exams"][0]["questions"][0]), "asks twice"),
    ):
        x = json.loads(json.dumps(ana))
        change(x)
        teach(x)
        assert says in (got := heard(L.build, t / "a")), (says, got[-600:])
    teach(ana)
    (T / "lesson-hands.webp").write_bytes(drawn_as(600))
    assert "nothing shows it" in heard(L.build, t / "a")
    (T / "lesson-hands.webp").unlink()
    head = json.loads((site / "library.json").read_text("utf-8"))["teacher"]
    # The pages of the lessons go apart, and together again they are what was written
    assert (head["name"], sorted(head["files"])) == (
        "Ana",
        ["face.webp", "lessons-1.json", "teacher.json"],
    ), head
    inside = {f.name: f.read_bytes() for f in (site / "teacher").glob("*.json")}
    assert not any("steps" in l for l in json.loads(inside["teacher.json"])["lessons"])
    assert json.loads(L.joined(inside)["teacher.json"]) == json.loads(L.dumps(ana))
    say = {s: f"[{s}]" for s in L.spoken(ana)}
    say[f"{ana['lessons'][0]['id']}|{ana['lessons'][0]['steps'][0]['says']}"] = "otherwise"
    whole = {"teacher.json": L.dumps(ana), "es.json": L.dumps(say)}
    assert json.loads(L.joined(L.parted(whole))["es.json"]) == json.loads(L.dumps(say))
    before = (site / "index.json").read_bytes()
    (P / "bad.musicxml").write_text("nothing", "utf-8")
    assert "Nothing has been changed" in heard(L.build, t / "a")
    assert (site / "index.json").read_bytes() == before
    (P / "bad.musicxml").unlink()

    # Somebody may teach with the tunes of the app, and bring none
    alone = t / "alone"
    (alone / "teacher").mkdir(parents=True)
    for n in ("library.txt", "teacher/teacher.json", "teacher/face.webp"):
        (alone / n).write_bytes((t / "a" / n).read_bytes())
    assert "0 pieces" in heard(lambda x: (L.build(x), fail()), alone)
    assert "the library of a teacher" in (alone / "site/index.html").read_text("utf-8")
    # And take works from another library, by their names
    page = (alone / "library.txt").read_text("utf-8")
    (alone / "library.txt").write_text(
        page
        + "\nalso: btmusicbooks:telemann-canon-1, btmusicbooks:satie-gymnopedie-1\n  # two\n  btmusicbooks:telemann-canon-1\n",
        "utf-8",
    )
    L.build(alone)
    assert json.loads((alone / "site/index.json").read_text("utf-8"))["also"] == [
        "btmusicbooks:telemann-canon-1",
        "btmusicbooks:satie-gymnopedie-1",
    ]
    (alone / "library.txt").write_text(page + "\nalso: telemann-canon-1\n", "utf-8")
    assert "is not a work of another library" in heard(L.build, alone)
    (alone / "library.txt").write_text(page, "utf-8")

    # Once published: what a half-uploaded or a badly kept library looks like
    def look():
        return "\n".join(L.check(lambda n, most: (site / n).read_bytes()))

    assert look() == ""
    f = site / "my-waltz/score.musicxml"
    whole = f.read_bytes()
    f.write_bytes(whole[:-9])
    assert "half uploaded" in look()
    f.unlink()
    assert "score.musicxml" in look()
    f.write_bytes(whole)

    class Mute(L.Lend):
        def end_headers(self):
            super(L.Lend, self).end_headers()

    class Mover(L.Lend):
        def do_GET(self):
            self.send_response(301)
            self.send_header("Location", "https://example.org/")
            self.end_headers()

    for kind, why in ((L.Lend, ""), (Mute, "Access-Control-Allow-Origin"), (Mover, "sends elsewhere")):
        with ThreadingHTTPServer(("127.0.0.1", 0), lambda *a, k=kind: k(*a, directory=str(site))) as s:
            threading.Thread(target=s.serve_forever, daemon=True).start()
            r = "\n".join(L.check(L.online(f"http://127.0.0.1:{s.server_port}/")))
            s.shutdown()
            assert why in r and bool(why) == bool(r), (kind.__name__, r)
print("the faults are explained")

# ── The example ──
with tempfile.TemporaryDirectory() as tmp:
    import shutil

    shutil.copytree(example, Path(tmp) / "e", ignore=shutil.ignore_patterns("site*"))
    site = quiet(L.build, Path(tmp) / "e")
    cards = {c["id"]: c for c in json.loads((site / "index.json").read_text("utf-8"))["pieces"]}
    assert cards["twinkle"]["kids"] and cards["koehler-andante"]["duo"] and len(cards) == 2
    assert cards["koehler-andante"]["voices"] == [[72, 88], [62, 79]] and "voices" not in cards["twinkle"]
    if verovio:
        for c in cards:
            p = json.loads((site / c / "piece.json").read_text("utf-8"))
            _, end, bars = drawn((site / c / "score.musicxml").read_bytes())
            assert (end, bars) == (p["end"], p["bars"]), c
assert [
    L.address(x)
    for x in ("Ana/duets", "https://github.com/ana/duets", "https://a.org/x/library.json", "localhost:8000")
] == [
    "https://ana.github.io/duets/",
    "https://ana.github.io/duets/",
    "https://a.org/x/",
    "http://localhost:8000/",
]
print("the example is right")
