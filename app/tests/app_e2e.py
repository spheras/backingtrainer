"""Uses the app as a person would.  python tests/app_e2e.py [scenario ...]   (the built app served at :4173, or at BT_URL; pip install playwright)"""

import json
import math
import os
import re
import struct
import sys
import time
import traceback
from pathlib import Path

from playwright.sync_api import Error, sync_playwright

URL = os.environ.get("BT_URL", "http://127.0.0.1:4173/")
OLD = os.environ.get(
    "BT_CHROME"
)  # the path of another Chromium: old tablets have old ones
ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "public/content"
sys.path.insert(0, str(ROOT.parent / "tools/bt"))
import library as LIB  # noqa: E402

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 and "/" in sys.argv[1] else None


def content(name="index"):
    return json.loads((CONTENT / f"{name}.json").read_text(encoding="utf8"))


FLUTE = next(
    (
        d
        for d in (
            ROOT.parent / ".tools/tutti-flute/site",
            ROOT.parent.parent / "tutti-flute/site",
        )
        if d.is_dir()
    ),
    Path("tutti-flute/site"),
)


def whole(site):
    "(teacher.json, es.json) of a library that is built, with the pages of its lessons in their places again"
    d, files = Path(site) / "teacher", {}
    for x in d.glob("*.json"):
        files[x.name] = x.read_bytes()
    x = LIB.joined(files)
    return json.loads(x["teacher.json"]), json.loads(x.get("es.json", b"{}"))


def instead(script, es, site=FLUTE):
    "the files of a teacher with another course, for `App.flute(change=…)`"
    head = json.loads((site / "library.json").read_text("utf-8"))
    files = {"teacher.json": json.dumps(script), "es.json": json.dumps(es)}
    files = {k: x.encode() for k, x in files.items()}
    head["teacher"]["files"] |= {k: len(x) for k, x in files.items()}
    return {f"teacher/{k}": x for k, x in files.items()} | {
        "library.json": json.dumps(head).encode()
    }


def spanish(lent=False):
    "every piece, with the titles that a browser in Spanish shows. `lent`: also those that came with Aurelia"
    es = content("es")
    out = [p | es[p["id"]] for p in content()["pieces"]]
    if lent:
        read = lambda f: json.loads((FLUTE / f).read_text(encoding="utf8"))
        hers = read("es.json")
        here = {p["id"] for p in out}
        out += [
            p | hers.get(p["id"], {}) | {"id": "btmusicbooks:" + p["id"]}
            for p in read("index.json")["pieces"]
            if p["id"] not in here  # the example of the guide is one of the app
        ]
    return out


def said(en):
    "what the app says in Spanish for a text in English"
    s = (ROOT / "src/core/es.ts").read_text(encoding="utf8")
    return re.search(rf"^  '?{re.escape(en)}'?:\s+'(.+)',$", s, re.M)[1]


def gathered(lent=False):
    "the catalogue as it is shown: the movements of a work make up one entry"
    out = {}
    for p in spanish(lent):
        m = re.search(r" · (\d+)$", p["title"])
        w = p["id"].rsplit("-", 1)[0] if m and p["id"].endswith("-" + m[1]) else p["id"]
        out.setdefault(w, []).append(p)
    return [
        l[0]
        if len(l) == 1
        else {
            **l[0],
            "title": l[0]["title"].rsplit(" · ", 1)[0],
            "duration": sum(p["duration"] for p in l),
            "level": sorted(p["level"] for p in l)[len(l) // 2],
            "range": [min(p["range"][0] for p in l), max(p["range"][1] for p in l)],
            "moves": sorted(l, key=lambda p: p["title"]),
        }
        for l in out.values()
    ]


class App:
    def __init__(s, p, size=(1180, 820), gpu=False, mobile=False, locale="es-ES"):
        s.b = p.chromium.launch(
            **({"executable_path": OLD} if OLD else {"channel": "chrome"}),
            args=[
                "--autoplay-policy=no-user-gesture-required",
                "--mute-audio",
                "--host-resolver-rules=MAP tutti-academy.github.io 127.0.0.1:9",  # our second library comes only in `second`
            ]
            + (["--enable-gpu"] if gpu else []),
        )
        s.c = s.b.new_context(
            viewport={"width": size[0], "height": size[1]},
            has_touch=True,
            locale=locale,
            device_scale_factor=2 if mobile else 1,
        )
        s.g = s.c.new_page()
        s.lent = False
        s.errors = []
        s.g.on("pageerror", lambda e: s.errors.append(str(e)[:300]))
        s.g.on(
            "console",
            lambda m: (
                m.type == "error"
                and "favicon.ico"
                not in m.location.get("url", "")  # what a bare picture asks for
                and "tutti-academy.github.io/tutti-" not in m.location.get("url", "")
                and s.errors.append(m.text[:300])
            ),
        )

    def flute(
        s, url="https://tutti-academy.github.io/tutti-flute/", change=None, site=FLUTE
    ):
        "the library of Aurelia, or of another teacher, from this computer, as if it were published. `change`: {file: what is there instead}"
        assert (site / "library.json").is_file(), (
            f"{site} is not there: python library.py build"
        )

        def answer(r):
            f = r.request.url[len(url) :].split("?")[0]
            body = (change or {}).get(f)
            if body is None and (site / f).is_file():
                body = (site / f).read_bytes()
            r.fulfill(
                status=404 if body is None else 200,
                body=body or b"",
                headers={"Access-Control-Allow-Origin": "*"},
            )

        s.c.route(url + "**", answer)
        s.lent = True

    def academy(s, course, es):
        "the course of the head of the academy, instead of that of the app"
        year = {l: u["grade"] for u in course["units"] for l in u["lessons"]}
        bare = [
            {**u, "test": {k: v for k, v in u["test"].items() if k != "questions"}}
            if "test" in u
            else u
            for u in course["units"]
        ]
        names = [
            {k: v for k, v in l.items() if k != "steps"} for l in course["lessons"]
        ]
        parts = [("theory", {"units": bare, "lessons": names, "es": es})]
        for n in range(1, 6):
            steps = {
                l["id"]: l["steps"]
                for l in course["lessons"]
                if year.get(l["id"]) == n and "steps" in l
            }
            asked = {
                u["id"]: u["test"]["questions"]
                for u in course["units"]
                if u["grade"] == n and "questions" in u.get("test", {})
            }
            parts.append(
                (f"theory-{n}", {"steps": steps, "questions": asked, "es": es})
            )
        for name, x in parts:
            # Its mark has eight letters: “theory-*” would be those of the years too
            s.c.route(
                re.compile(rf"/assets/{name}-[\w-]{{8}}\.js"),
                lambda r, _, b=f"export default {json.dumps(x)}": r.fulfill(
                    body=b, content_type="text/javascript"
                ),
            )

    def enter(s, name="Ana", kids=False, teacher=False):
        "without a teacher the first page is the library, which is where nearly all of this happens"
        s.g.goto(URL)
        s.g.click(".about .btn")
        s.g.click(".hello footer >> text=Prefiero rellenar un formulario")
        s.g.fill("input[type=text]", name)
        if kids:
            s.g.click("text=Infantil")
        s.g.click("text=Empezar")
        s.g.wait_for_selector(".k" if kids else ".meet" if s.lent else ".hero")
        if teacher:
            s.g.click("text=30 min")
        elif s.lent and not kids:
            s.alone()

    def alone(s):
        "the teacher introduces herself, and one says no; or there is nobody"
        s.g.click(".meet > .btn" if s.lent else "nav >> text=/Biblioteca|Library/")
        s.g.wait_for_selector(".hero")

    def open(s, title, stand=True):
        "the one called exactly like that, before the others that have it in their name. Each row of the first page shows a few: the rest, by their name"
        s.g.wait_for_selector(".c, .k, input[type=search]")
        same = lambda x: s.g.locator(f'{x}:has(:text-is("{title}"))')
        some = lambda x: s.g.locator(f'{x}:has-text("{title}")')
        near = next((l for l in (same(".c"), same(".k")) if l.count()), None)
        if not near and title not in NAMES and some(".c").count():
            near = some(".c")
        if not near and s.g.locator("input[type=search]").count():
            s.g.fill("input[type=search]", title)
            some(".it").first.wait_for()
            near = same(".it") if same(".it").count() else some(".it")
        (near or some(".k")).first.click()
        s.g.wait_for_selector(".pc h1")
        if stand:
            s.g.click(".acts .main")
            s.ready()

    def ready(s):
        s.wait('window.__stand&&__stand.s.phase=="ready"', 30)

    def s(s):
        pass

    def st(s):
        return s.g.evaluate("__stand.s")

    def shot(s, n):
        SHOTS and s.g.screenshot(path=str(SHOTS / f"{n}.png"))

    def db(s, store):
        return s.g.evaluate(
            "store => new Promise((ok, no) => { const r = indexedDB.open('backingtrainer'); r.onsuccess = () => { const q = r.result.transaction(store).objectStore(store).getAll(); q.onsuccess = () => { r.result.close(); ok(q.result.map(x => ({ ...x, score: undefined, backing: undefined }))) } }; r.onerror = no })",
            store,
        )

    def wait(s, js, t=20):
        "wait_for_function evaluates texts inside the page, which the page forbids (its Content-Security-Policy)"
        until = time.time() + t
        while time.time() < until:
            try:
                if s.g.evaluate(
                    f"new Promise(ok => {{ const end = Date.now() + 1000, f = () => ({js}) ? ok(true) : Date.now() > end ? ok(false) : setTimeout(f, 5); f() }})"
                ):
                    return
            except Error as e:
                if "context was destroyed" not in str(e):
                    raise
        raise AssertionError(f"never happened: {js}")


def finish(a):
    "plays a whole piece: result, rating, statistics"
    a.enter()
    a.open("Cumpleaños")
    a.g.evaluate("__stand.setRate(1.3)")
    a.g.click(".go")
    time.sleep(1)
    assert a.st()["phase"] == "playing"
    a.wait('document.querySelector(".res")', 55)
    time.sleep(0.8)
    a.shot("finish1")
    ss = a.db("sessions")
    assert (
        len(ss) == 1
        and ss[0]["completed"]
        and ss[0]["rate"] == 1.3
        and 28 < ss[0]["seconds"] < 40
    ), ss
    a.g.click("text=Limpia")
    time.sleep(0.4)
    a.shot("finish2")
    assert a.db("sessions")[0]["rating"] == "clean"
    st = a.db("states")[0]
    assert st["clean"] == 1.3 and st["stars"] == 3 or st["stars"] == 2, st
    # From the end one can go back to the score, and play it again just as it was
    texts = a.g.locator(".res .acts .btn").all_inner_texts()
    assert [x.strip() for x in texts][:2] == ["Otra vez", "Volver a la partitura"] and len(texts) <= 3, texts
    was = a.st()["rate"]
    a.g.click('.res >> text="Otra vez"')
    a.wait("__stand.s.phase === 'playing'", 14)
    assert a.st()["rate"] == was
    a.g.wait_for_selector(".res", timeout=60000)
    a.g.keyboard.press("Escape")
    a.g.wait_for_selector(".res", state="detached")
    assert a.g.locator(".stand").count(), "it is still the score"
    a.g.click("[aria-label=Volver]")
    a.g.wait_for_selector(".pc")
    a.g.click("[aria-label=Volver]")
    a.g.wait_for_selector("nav")
    time.sleep(0.5)
    a.g.click("nav >> text=Progreso")
    time.sleep(0.8)
    a.shot("finish3")
    assert "Cumpleaños" in a.g.inner_text("main")


def loops(a):
    "picks a passage by touching the score, repeats it and speeds up by itself"
    a.enter()
    a.open("Greensleeves")
    option(a.g, "loop")
    a.g.click("text=Solo un pasaje")
    box = a.g.evaluate(
        "(() => { const p = __stand.parsed().bars, r = i => { const b = document.getElementById(p[i].id).querySelector('g.staff>path').getBoundingClientRect(); return [b.left + b.width / 2, b.top + 12] }; return [r(5), r(7)] })()"
    )
    for x, y in box:
        a.g.mouse.click(x, y)
        time.sleep(0.25)
    assert a.st()["loop"] == [5, 7], a.st()
    a.shot("loop1")
    a.g.click(".chips .loop")
    a.g.click("text=Subir la velocidad sola")
    a.g.click("text=Cada vuelta")
    a.shot("loop2")
    a.g.keyboard.press("Escape")
    time.sleep(0.3)
    a.g.evaluate("__stand.setRate(.9)")
    a.g.click(".go")
    seen = []
    t = time.time()
    while time.time() - t < 38 and len({x[0] for x in seen}) < 4:
        s = a.st()
        if s["where"] and s["where"]["state"] == "play":
            seen.append((s["where"]["pass"], s["where"]["rate"], round(s["q"], 2)))
        time.sleep(0.1)
    r = {n: v for n, v, _ in seen}
    assert r[0] == 0.9 and r[1] == 0.95 and r[2] == 1 and r[3] == 1, r
    assert min(q for *_, q in seen) >= 14.9 and max(q for *_, q in seen) <= 24.05, (
        min(q for *_, q in seen),
        max(q for *_, q in seen),
    )
    a.g.go_back()
    time.sleep(0.5)
    assert a.st()["phase"] == "ready", "back must pause first"
    a.g.go_back()
    a.g.wait_for_selector(".pc")
    time.sleep(0.5)
    a.shot("loop3")
    assert "los que más repites" in a.g.inner_text(".pc")
    s = a.db("sessions")[0]
    assert not s["completed"] and s["loops"] == 3 and [s["from"], s["to"]] == [5, 7], s


def rounds(a):
    "a piece that has the way back recorded is played round and round without stopping: how many is chosen before, and changed while it sounds"
    a.enter()
    a.open("Greensleeves", stand=False)
    g = a.g
    g.click(".fx .round")
    assert "al acabar el compás 36" in g.inner_text(".say") and "nuestro arreglo" in g.inner_text(".say")
    a.shot("rounds-page")
    g.click(".acts .main")
    a.ready()
    option(g, "loop")
    a.shot("rounds1")
    g.click(".seg button:has-text('2')")
    g.keyboard.press("Escape")
    time.sleep(0.4)
    assert "2" in g.inner_text(".chips .loop")
    # As on paper: where it goes back, and where the ending begins; whoever does not know the signs touches them
    g.locator(".sgn span").last.scroll_into_view_if_needed()
    assert g.locator(".sgn").count() == 2
    a.shot("rounds-signs")
    g.locator(".sgn span").first.click()
    time.sleep(0.5)
    assert "coda" in g.inner_text("dialog[open]").lower()
    a.shot("rounds-what")
    g.click("text=Entendido >> nth=-1")
    # What sounds is written down, to look for holes and steps where one thing goes on as another
    g.evaluate("""() => { const e = __stand.e, a = e.ctx.createAnalyser(); a.fftSize = 2048; e.output.connect(a); window.__lv = [];
      const x = new Float32Array(2048); setInterval(() => { if (!e.playing) return; a.getFloatTimeDomainData(x); let s = 0; for (const v of x) s += v * v;
      __lv.push([e.where().media, e.where().pass, Math.sqrt(s / 2048)]) }, 40) }""")
    bar = lambda i: g.evaluate(f"__stand.parsed().bars[{i}].q")  # noqa: E731
    seen = []

    def follow(until, most):
        t = time.time()
        while time.time() - t < most:
            s = a.st()
            seen.append((s["lap"], round(s["q"], 1), s["more"], s["phase"]))
            if until(s):
                return s
            time.sleep(0.1)
        raise AssertionError(seen[-12:])

    g.evaluate(f"__stand.play({bar(31)})")
    follow(lambda s: s["more"] is True, 8)
    assert "Vuelta 1 de 2" in g.inner_text(".turns"), g.inner_text(".turns")
    a.shot("rounds2")
    # Four bars before, what comes is said, and there is nothing to choose any more
    follow(lambda s: s["q"] > bar(33) + 0.5, 12)
    assert "Vuelves al principio en 3 compases" in g.inner_text(".near"), g.inner_text(".near")
    assert g.locator(".near .ahead svg").count() and not g.locator(".turns .seg").count()
    a.shot("rounds-near")
    s = follow(lambda s: s["lap"] == 1, 18)
    assert s["q"] < 3 and s["phase"] == "playing", s
    assert s["more"] is False, "the second one was to be the last"
    follow(lambda s: s["q"] > 13, 16)  # through the link and into the piece again
    a.shot("rounds3")
    lv = g.evaluate("__lv")
    turn = [v for m, n, v in lv if n == 1 and m < 14 or n == 0 and m > 86]
    assert min(turn) > 2e-4, f"a hole where it goes round: {min(turn)}"
    g.evaluate("__stand.pause()")
    time.sleep(0.6)
    # Now the other way: it was going to end, and another one is asked for; and then the end
    g.evaluate("__stand.setRate(1.2)")
    option(g, "loop")
    g.click(".seg button:has-text('1')")
    g.keyboard.press("Escape")
    time.sleep(0.4)
    assert not g.locator(".sgn").count(), "the signs are only for whoever goes round"
    g.evaluate(f"__stand.play({bar(30)})")
    follow(lambda s: s["more"] is False, 8)
    g.click(".turns >> text=Otra vuelta")
    s = follow(lambda s: s["lap"] == 1, 18)
    assert s["q"] < 3, s
    g.evaluate("__stand.pause()")
    time.sleep(0.6)
    g.evaluate("__stand.setRate(1)")
    option(g, "loop")
    g.click(".seg button:has-text('2')")
    g.keyboard.press("Escape")
    time.sleep(0.4)
    g.evaluate(f"__stand.play({bar(30)})")
    follow(lambda s: s["phase"] == "playing", 5)
    g.click(".turns >> text=Terminar")
    follow(lambda s: s["q"] > bar(34), 14)
    assert "Última vez" in g.inner_text(".near")
    a.shot("rounds-last")
    follow(lambda s: s["q"] > 109, 14)
    assert not g.query_selector(".turns"), "the last round is ending"
    a.shot("rounds4")
    follow(lambda s: s["phase"] == "ready", 30)
    assert max(q for _, q, _, _ in seen) > 118, "it was not played to its end"


def rounds_held(a):
    "a tune whose last note is held over the place where it goes back comes round as well"
    a.enter()
    g = a.g
    for name, last in (("Londonderry", 25), ("Noche de paz", 51), ("Adeste fideles", 41), ("La feria de Scarborough", 39), ("Oda a la alegría", 25), ("Minueto en Sol", 34)):
        a.open(name, stand=False)
        assert "Con orquesta" in g.inner_text(".fx") and "Por vueltas" in g.inner_text(".fx")
        g.click(".acts .main")
        a.ready()
        option(g, "loop")
        g.click(".seg button:has-text('2')")
        g.keyboard.press("Escape")
        time.sleep(0.4)
        a.shot("held-" + name[:5])
        g.evaluate(f"__stand.play(__stand.parsed().bars[{last}].q)")
        a.wait("__stand.s.lap === 1", 14)
        a.wait("__stand.s.q > 5 && __stand.s.phase === 'playing'", 14)
        a.shot("held-again-" + name[:5])
        g.evaluate("__stand.pause()")
        g.goto(URL)
        g.wait_for_selector("nav")


def rounds_phone(a):
    "on a phone, going round: what is said of what comes does not cover what is being played"
    a.enter()
    a.open("Greensleeves")
    g = a.g
    bar = lambda i: g.evaluate(f"__stand.parsed().bars[{i}].q")  # noqa: E731
    option(g, "loop")
    g.click(".seg button:has-text('2')")
    g.keyboard.press("Escape")
    for w, h in ((390, 780), (780, 360), (320, 640)):
        g.set_viewport_size({"width": w, "height": h})
        time.sleep(1.5)
        option(g, "loop")
        time.sleep(0.5)
        a.shot(f"rounds-{w}-how")
        g.keyboard.press("Escape")
        time.sleep(0.4)
        g.locator(".sgn span").last.scroll_into_view_if_needed()
        a.shot(f"rounds-{w}-signs")
        g.evaluate(f"__stand.play({bar(33)})")
        t = time.time()
        while a.st()["q"] < bar(33) + 1 or a.st()["phase"] != "playing":
            assert time.time() - t < 9, a.st()
            time.sleep(0.1)
        time.sleep(1)
        a.shot(f"rounds-{w}-near")
        n = g.locator(".near").bounding_box()
        c = g.evaluate("""() => { return [...document.querySelectorAll('.curs *, .score g.on')]
          .map((x) => x.getBoundingClientRect()).filter((r) => r.width && r.height && r.height < 200).map((r) => r.bottom) }""")
        assert c and max(c) < n["y"] + 2, f"{w}x{h}: it covers the mark: {c}, {n}"
        g.evaluate("__stand.pause()")
        time.sleep(0.6)


# A note may be 0.07 of a quarter from its recording: the old ones have a few late after a crushed note (docs/architecture.md)
def everything(a):
    "opens every piece: what is drawn is what sounds   (PART=1/3 opens one third)"
    a.enter()
    idx = spanish()
    if os.environ.get("ONLY"):  # some pieces: the beginnings of their ids
        idx = [
            p for p in idx if p["id"].startswith(tuple(os.environ["ONLY"].split(",")))
        ]
    bad = []
    slow = 0
    k, n = map(int, os.environ.get("PART", "1/1").split("/"))
    for p in idx[k - 1 :: n]:
        name, _, no = p["title"].rpartition(" · ")
        a.g.fill("input[type=search]", name if no.isdigit() else p["title"])
        if no.isdigit():
            a.g.click(f'.it:has(b:text-is("{name}"))')
            a.g.click(f".mv >> nth={int(no) - 1}")
            a.g.wait_for_selector(".fx")
        else:
            a.g.click(f'.it:has(b:text-is("{p["title"]}")):has-text("{p["subtitle"]}")')
        a.g.wait_for_selector(".pc h1")
        t = time.time()
        a.g.click(".acts .main")
        a.ready()
        slow = max(slow, time.time() - t)
        r = a.g.evaluate(
            "(() => { const i = __stand.info(), p = __stand.parsed(); return { id: i.id, end: Math.abs(p.end - i.end), miss: i.solo.filter(n => !p.solo.some(m => m[2] === n[2] && m[1] > 0 && Math.abs(m[0] - n[0]) < 0.07)).length, n: i.solo.length, bars: [i.bars, p.bars.length], bare: document.querySelectorAll('.score g.tuplet').length - document.querySelectorAll('.score g.tupletNum').length, pts: __stand.s.points, dur: Math.abs(__stand.e.duration - i.duration), over: document.documentElement.scrollWidth > innerWidth , junk: [...document.querySelectorAll('.score text')].some(t => /dynamics|undefined|NaN/.test(t.textContent)) } })()"
        )
        why = [
            k
            for k, x in dict(
                id=r["id"] != p["id"],
                end=r["end"] > 0.01,
                notes=r["miss"],
                points=r["pts"] < 10,
                triplets=r["bare"],
                bars=r["bars"][0] != r["bars"][1],
                duration=r["dur"] > 0.1,
                overflow=r["over"],
                text=r["junk"],
            ).items()
            if x
        ]
        if why:
            bad.append((p["id"], why, r))
        a.g.click(".top [aria-label=Volver]")
        a.g.wait_for_selector(".pc .fx")
        a.g.click(".pc [aria-label=Volver]")
        if no.isdigit():
            a.g.wait_for_selector(".mv")
            a.g.click(".pc [aria-label=Volver]")
        a.g.wait_for_selector("input[type=search]")
    print("   slowest to open: %.1f s" % slow)
    assert not bad, bad


def catalogue(a):
    "the whole catalogue: every piece under a heading, whatever the order, and the choice is remembered"
    a.flute()
    ids = sorted(p["title"] for p in gathered(True))
    a.enter()
    g = a.g
    g.click('.two button:has-text("Todas")')
    shown = "[...document.querySelectorAll('.it b')].map(e => e.textContent)"
    heads = "[...document.querySelectorAll('section h2>span:not(.lv)')].map(e => e.textContent)"
    for name in (
        "Autor",
        "Estilo",
        "Título",
        "Duración",
        "Velocidad",
        "Tonalidad",
        "Colección",
        "Lo último",
        "Nivel",
    ):
        g.click(f'.chips .chip:has-text("{name}")')
        # the first rows come at once and the rest right after
        a.wait(f"document.querySelectorAll('.it').length >= {len(ids)}")
        l = sorted(g.evaluate(shown))
        assert l == ids, (name, len(l), len(ids), set(l) ^ set(ids))
        h = g.evaluate(heads)
        assert len(set(h)) == len(h), (name, h)
        print("  ", name, h[:5], "...")
        a.shot("cat-" + name)
    g.click('.chips .chip:has-text("Nivel")')
    assert g.evaluate(heads)[0] == "Reto"
    g.fill("input[type=search]", "bach")
    n = g.evaluate(shown)
    assert 2 < len(n) < len(ids) / 5, n
    g.fill("input[type=search]", "")
    P = gathered(True)
    ask = lambda f: sorted(p["title"] for p in P if f(p))

    def now():
        "the first rows come at once and the rest right after"
        a.wait(
            "document.querySelectorAll('.it').length == +document.querySelector('.sum b')?.textContent"
        )
        return sorted(g.evaluate(shown))

    num = lambda: int(g.inner_text(".sum b"))
    panel = lambda t: g.click(f'dialog .o:has-text("{t}")')
    assert num() == len(P)
    g.click('.lvs button:has-text("Fácil")')
    assert (
        g.evaluate(heads) == ["Fácil"]
        and now() == ask(lambda p: p["level"] == 2)
        and num() == len(now())
    )
    a.shot("cat-level")
    g.click('aside .o:has-text("Hasta 2 minutos")')
    assert now() == ask(lambda p: p["level"] == 2 and p["duration"] < 120)
    g.click('aside .o:has-text("Hasta 2 minutos")')
    # Those with a band written for them, and those that go round
    for name, k in (("Con orquesta", "orchestra"), ("Por vueltas", "rounds")):
        g.click(f'aside .o:has-text("{name}")')
        assert now() == ask(lambda p, k=k: p["level"] == 2 and p.get(k)), name
        g.click(f'aside .o:has-text("{name}")')
    g.set_viewport_size({"width": 390, "height": 844})
    assert not g.locator("aside").is_visible()
    g.click('[aria-label^="Filtros"]')
    g.wait_for_selector("dialog")
    n = int(g.inner_text('dialog .o:has-text("Con banda") .num'))
    panel("Con banda")
    band = lambda p: not p.get("alone") and not p.get("duo")
    assert n == num() and now() == ask(lambda p: p["level"] == 2 and band(p))
    panel("Intermedio")
    a.shot("cat-filters")
    assert now() == ask(lambda p: p["level"] in (2, 3) and band(p))
    assert g.inner_text(".foot .main") == f"Ver {num()} piezas"
    g.click(".foot .main")
    assert g.locator(".marks .chip").count() == 3
    g.click('.marks .chip:has-text("Con banda")')
    assert now() == ask(lambda p: p["level"] in (2, 3))
    g.click("text=Quitar todos")
    assert now() == ids
    g.fill("input[type=search]", "zzz")
    g.click("text=Ver todo")
    assert now() == ids
    bar = lambda t: g.click(f'.bar button:has-text("{t}")')
    by = lambda t: g.click(f'.chips .chip:has-text("{t}")')
    short = lambda p: p["duration"] < 120
    bach = lambda p: p["composer"].endswith(("Sebastian Bach", "J. S. Bach"))
    by("Autor")
    a.wait(
        "document.querySelectorAll('.who img[src*=bach]').length && document.querySelectorAll('.who img').length > 25"
    )
    assert g.locator(".lvs").count() == 0
    time.sleep(0.5)
    a.shot("cat-who")
    bar("Bach")
    assert now() == ask(bach) and g.evaluate(heads) == ["Bach, Johann Sebastian"]
    by("Duración")
    assert now() == ask(bach) and g.locator(".marks .chip").all_inner_texts() == [
        "Bach, Johann Sebastian"
    ]
    bar("Hasta 2")
    assert now() == ask(lambda p: bach(p) and short(p))
    a.shot("cat-kept")  # the filter follows the order, and what was chosen stays
    by("Tonalidad")
    bar("Sol mayor")
    by("Título")
    assert g.locator(".marks .chip").count() == 3 and now() == ask(
        lambda p: bach(p) and short(p) and p["keyName"] == "G major"
    )
    g.click('.marks .chip:has-text("Bach")')
    assert now() == ask(lambda p: short(p) and p["keyName"] == "G major")
    g.click("text=Quitar todos")
    by("Nivel")
    by("Nivel")
    g.click('.two button:has-text("Para ti")')
    g.wait_for_selector(".hero")
    # Of a collection, and not of the games
    g.click("section:not(:has(.gc)) > h2.hd button >> nth=0")
    assert g.locator(".marks .chip").count() == 1 and now() == ask(
        lambda p: said(p["collection"]) == g.inner_text(".marks .chip")
    )
    g.click("text=Quitar todos")
    g.evaluate("document.querySelector('.screen').scrollTop = 900")
    time.sleep(0.3)
    assert g.evaluate(
        "(() => { const s = document.querySelector('.screen').getBoundingClientRect(); return [...document.querySelectorAll('section h2')].some(h => Math.abs(h.getBoundingClientRect().top - s.top) < 2) })()"
    ), "the heading does not stay"
    g.locator(".it").nth(20).scroll_into_view_if_needed()
    time.sleep(0.3)
    y = g.evaluate("document.querySelector('.screen').scrollTop")
    g.locator(".it").nth(20).click()
    g.wait_for_selector(".pc h1")
    time.sleep(0.6)
    g.click(".pc [aria-label=Volver]")
    g.wait_for_selector(".it")
    time.sleep(0.6)
    assert abs(g.evaluate("document.querySelector('.screen').scrollTop") - y) < 100
    g.click('[aria-label^="Filtros"]')
    g.wait_for_selector("dialog .foot")
    small = g.evaluate(
        "[...document.querySelectorAll('button')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.height < 40 }).map(e => e.textContent)"
    )
    assert not small, small
    g.keyboard.press("Escape")
    g.reload()
    g.wait_for_selector(".it")
    assert g.evaluate(heads)[0] == "Reto"


def bring(a):
    "adds a piece of one's own, at a steady tempo and by tapping"
    d = CONTENT / "estrellita"
    info = json.loads((d / "piece.json").read_text(encoding="utf8"))
    a.enter()
    for mode in ("steady", "tap"):
        a.g.click('[aria-label="Añadir la mía"]')
        f = a.g.locator("input[type=file]")
        f.nth(0).set_input_files(str(d / "score.musicxml"))
        f.nth(1).set_input_files(str(d / "backing.mp3"))
        f.nth(2).set_input_files(str(d / "backing.mp3"))
        a.g.click("text=Seguir")
        a.g.wait_for_selector("text=Casar la partitura")
        if mode == "steady":
            a.g.fill('[aria-label="Pulsos por minuto"]', "104")
            a.g.fill('[aria-label="Inicio en segundos"]', "0.6")
            a.g.click("text=Comprobar")
            time.sleep(4)
            a.shot("import1")
            assert "Compás 2" in a.g.inner_text(".acts"), a.g.inner_text(".acts")
        else:
            a.g.click("text=El tempo se mueve")
            a.g.click("text=Empezar a marcar")
            bar = 4 * 60 / 104
            pad = a.g.locator(".pad")
            for k in range(8):
                a.wait(f"__app.where().media >= {0.6 + bar * k}")
                a.g.keyboard.press("Space")
            a.shot("import2")
            a.g.click("text=Terminar")
        a.g.locator(".acts .main").click()
        a.g.fill(".l input >> nth=0", "Mi pieza " + mode)
        a.shot("import3")
        a.g.click("text=Guardar")
        a.g.wait_for_selector(".pc h1")
        a.g.click(".acts .main")
        a.ready()
        off = (
            a.g.evaluate("q => __stand.sec(q)", 40)
            - __import__("numpy").interp(40, info["map"]["q"], info["map"]["t"])
            if False
            else a.g.evaluate("q => __stand.sec(q)", 40)
            - next(t for q, t in zip(info["map"]["q"], info["map"]["t"]) if q == 40)
        )
        print(f"   {mode}: {off * 1000:+.0f} ms at bar 11")
        assert abs(off) < (0.03 if mode == "steady" else 0.2)
        a.g.evaluate("__stand.play(16)")
        time.sleep(1.5)
        assert a.st()["phase"] == "playing"
        a.g.evaluate("__stand.pause()")
        a.g.go_back()
        a.g.wait_for_selector(".pc")
        a.g.go_back()
        a.g.wait_for_selector(".hero")
    n = [x["info"]["title"] for x in a.db("pieces")]
    assert len(n) == 2, n
    a.g.reload()
    a.g.wait_for_selector(".hero")
    a.shot("import4")
    assert "Mi pieza tap" in a.g.inner_text("main"), a.g.inner_text("main")[:400]


LEVEL = "new Promise(ok => { const e = __stand.e, a = e.ctx.createAnalyser(), b = new Float32Array(2048); let m = 0, n = 0; e.soloGain.connect(a); const f = () => { a.getFloatTimeDomainData(b); for (const x of b) m = Math.max(m, Math.abs(x)); if (++n < 50) setTimeout(f, 40); else { e.soloGain.disconnect(a); ok(m) } }; setTimeout(f, 300) })"


def alone(a):
    "scores for one: nobody plays along; the melody and the metronome do, at any speed, and one's own scores need no audio"
    g = a.g
    a.flute()
    a.enter()
    g.click('[aria-label^="Filtros"]')
    g.click('dialog .o:has-text("Sin banda")')
    g.click(".foot .main")
    g.wait_for_selector("dialog", state="detached")
    g.fill("input[type=search]", "Flauta para Hugo")
    g.click('.it:has-text("Flauta para Hugo")')
    g.wait_for_selector("text=a solas")
    a.shot("alone1")
    g.click(".acts .main")
    a.ready()
    a.shot("alone2")
    band = (
        "(() => [__stand.e.hasBand, __stand.e.hasSolo, __stand.parsed().bars.length])()"
    )
    assert g.evaluate(band)[:2] == [False, False]

    def hears():
        if not chip(g, "guide"):
            option(g, "guide")
            a.wait("__stand.e.hasSolo")
        g.evaluate("__stand.play(12)")
        a.wait('__stand.s.where&&__stand.s.where.state=="play"')
        v = g.evaluate(LEVEL)
        g.evaluate("__stand.pause()")
        return v

    v = [hears()]
    g.evaluate("__stand.setRate(.8)")
    v.append(hears())
    print("   heard at 100 and 80 %:", [round(x, 3) for x in v])
    assert min(v) > 0.03
    option(g, "click")
    assert chip(g, "click")
    option(g, "mix")
    assert "Banda" not in g.inner_text("dialog")
    g.keyboard.press("Escape")
    time.sleep(0.4)
    g.go_back()
    g.wait_for_selector(".pc")
    g.go_back()
    g.wait_for_selector(".chips")
    g.click('[aria-label="Añadir la mía"]')
    g.locator("input[type=file]").nth(0).set_input_files(
        str(CONTENT / "estrellita/score.musicxml")
    )
    g.click('text="Seguir"')
    g.wait_for_selector("text=¿A qué tempo?")
    g.fill('[aria-label="Pulsos por minuto"]', "96")
    g.click("text=Escuchar cómo queda")
    g.wait_for_selector(".acts >> text=Compás 2", timeout=12000)
    a.shot("alone3")
    g.locator(".acts .main").click()
    g.fill(".l input >> nth=0", "A solas")
    g.click("text=Guardar")
    g.wait_for_selector(".pc h1")
    g.click(".acts .main")
    a.ready()
    assert abs(g.evaluate("__stand.sec(40) - __stand.sec(0)") - 40 * 60 / 96) < 0.01
    v = [hears()]
    g.evaluate("__stand.setRate(.7)")
    v.append(hears())
    print("   one of mine:", [round(x, 3) for x in v])
    assert min(v) > 0.03
    a.shot("alone4")
    assert chip(g, "guide")


def offline(a):
    "without a connection, what has been opened once still plays"
    a.enter()
    a.open("Martinillo")
    a.g.go_back()
    a.g.click(".pc .seg >> text=La obra")
    a.g.wait_for_selector(".pc >> text=Guardada para tocar sin conexión")
    a.g.evaluate("navigator.serviceWorker.ready.then(() => 1)")
    time.sleep(4)
    a.c.set_offline(True)
    a.g.reload()
    a.g.wait_for_selector(".hero", timeout=15000)
    a.open("Martinillo")
    a.g.click(".go")
    time.sleep(2.5)
    assert a.st()["q"] > 1
    a.g.evaluate("__stand.pause()")
    a.g.go_back()
    a.g.wait_for_selector(".pc")
    a.g.go_back()
    a.g.wait_for_selector("input[type=search]")
    a.errors.clear()
    a.open("Minueto", False)
    a.g.click(".acts .main")
    a.g.wait_for_selector("text=No hay conexión")
    a.shot("offline")
    a.errors.clear()


def novelties(a):
    "what a teacher publishes is there the next time the app is opened, without waiting for a day"
    index = json.loads((FLUTE / "index.json").read_text("utf-8"))
    head = json.loads((FLUTE / "library.json").read_text("utf-8"))
    few = [p for p in index["pieces"] if p["collection"] != "Arrangements"]
    assert len(few) < len(index["pieces"])
    before = {
        "index.json": json.dumps({**index, "pieces": few}).encode(),
        "library.json": json.dumps({**head, "revision": "before"}).encode(),
    }
    a.flute(change=before)
    a.enter()
    shelf = a.g.locator("section h2:has-text('Adaptaciones')")
    a.g.wait_for_selector("section h2:has-text('Flauta sola')")
    assert not shelf.count()
    before.clear()  # it is published
    a.g.reload()
    a.g.click("nav >> text=Biblioteca")
    shelf.wait_for(timeout=20000)
    assert str(len(index["pieces"]) - len(few)) in shelf.inner_text()


def ticking(a):
    "a device that stops to think for more than a second does not lose a tick of the metronome, nor sound it late"
    a.c.add_init_script(
        """{ const start = OscillatorNode.prototype.start; window.__ticks = [];
        OscillatorNode.prototype.start = function (at) { __ticks.push([at, at - this.context.currentTime]); return start.call(this, at) } }"""
    )
    a.enter()
    a.open("Minueto", False)
    a.g.click("text=Su ritmo, en el tambor")
    a.ready()
    a.g.keyboard.press("Space")  # as the first touch of the drum
    a.wait("__stand.s.phase === 'playing'", 10)
    for _ in range(4):
        time.sleep(1)
        a.g.evaluate(
            "{ const t = performance.now(); while (performance.now() - t < 1500); }"
        )
    lost, late = a.g.evaluate(
        """(() => { const p = __app.passes[0], now = __app.ctx.currentTime,
        want = p.clicks.map((c) => p.play + (c.at - p.from) / p.pace).filter((t) => t < now);
        if (want.length < 8) throw Error('too few: ' + want.length);
        return [want.filter((t) => !__ticks.some((x) => Math.abs(x[0] - t) < 1e-3)).length, __ticks.filter((x) => x[1] < 0.02).length] })()"""
    )
    assert not lost and not late, (lost, late)


def renews(a):
    "a new version comes in by itself on opening the app, even with another window of it open; if it arrives later, it asks"
    import re
    import shutil
    import tempfile

    here = Path(tempfile.mkdtemp())
    dist = Path(__file__).resolve().parent.parent / "dist"
    shutil.copytree(
        dist, here, dirs_exist_ok=True, ignore=shutil.ignore_patterns("content")
    )
    (here / "content").mkdir()
    shutil.copy(dist / "content/index.json", here / "content")
    web = Site(here, 4197)

    def publish(n):
        page, sw = here / "index.html", here / "sw.js"
        page.write_text(
            re.sub(
                r"<body( data-v=.\d+.)?", f'<body data-v="{n}"', page.read_text("utf-8")
            ),
            "utf-8",
        )
        new, k = re.subn(
            r'(url:"index.html",revision:")\w*', rf"\g<1>test{n}", sw.read_text("utf-8")
        )
        assert k == 1
        sw.write_text(new, "utf-8")

    version = "document.body.dataset.v"
    publish(1)
    try:
        g = a.g
        g.goto(web.url)
        g.evaluate("navigator.serviceWorker.ready.then(() => 1)")
        g.reload()  # from here on it is the kept one that answers
        g.click(".about .btn")
        assert g.evaluate(version) == "1"
        assert g.evaluate("!!navigator.serviceWorker.controller")
        other = a.c.new_page()  # a tab left behind
        other.goto(web.url)
        other.click(".about .btn")
        # It arrives while the app is being used: it asks, and changes nothing
        publish(2)
        g.evaluate("navigator.serviceWorker.getRegistration().then((r) => r.update())")
        g.wait_for_selector(".toast >> text=Hay una versión nueva", timeout=30000)
        assert g.evaluate(version) == "1"
        # Nobody answers. The next time it is opened, it is the new one
        g.reload()
        a.wait(f"{version} === '2'")
        g.wait_for_selector("#app > *")
        time.sleep(1)
        assert g.evaluate(version) == "2" and not g.locator(".toast").count()
        # and the tab left behind is told that it is an old one
        other.wait_for_selector(".toast >> text=Hay una versión nueva")
        other.click(".toast >> text=Actualizar")
        a.g = other
        a.wait(f"{version} === '2'")
        a.errors.clear()  # the pictures of the pieces are not here
    finally:
        web.server.shutdown()
        shutil.rmtree(here, ignore_errors=True)


def turn(a):
    "turns the device while playing; the cursor stays on the note"
    a.enter()
    a.open("Londonderry")
    a.g.evaluate("__stand.play(40)")
    time.sleep(5)
    for w, h in ((820, 1180), (390, 844), (844, 390), (1180, 820)):
        a.g.set_viewport_size({"width": w, "height": h})
        time.sleep(1.6)
        s = a.st()
        # Just before each note the cursor is already on its way to the next one: looked at then, it is not on any
        for _ in range(8):
            r = a.g.evaluate(
                "(() => { const c = document.querySelector('.fr').getBoundingClientRect(), n = document.querySelector('g.note.on'); const b = n?.querySelector('.notehead').getBoundingClientRect(); return { inside: c.top > 0 && c.bottom < innerHeight && c.left > 0 && c.right < innerWidth, on: !b || (c.left < b.left && c.right > b.right && c.top < b.top && c.bottom > b.bottom), over: document.querySelector('.view').scrollWidth > innerWidth + 1 } })()"
            )
            if r["on"]:
                break
            time.sleep(0.07)
        assert s["phase"] == "playing" and r["inside"] and r["on"] and not r["over"], (
            w,
            h,
            r,
        )
        a.shot(f"turn{w}")


def kids(a):
    "children's mode: stars, and a switch in the settings to change to the complete one and back"
    a.enter("Leo", True)
    assert "Greensleeves" not in a.g.inner_text("main")
    a.open("Tres notas")
    assert a.st()["rate"] == 0.7
    a.g.evaluate("__stand.setRate(1.3)")
    a.g.click(".ctl .main")
    a.wait('document.querySelector(".res")', 60)
    time.sleep(1.5)
    a.shot("kids")
    assert "¡Bravo!" in a.g.inner_text(".res")
    a.g.click(".res >> text=Siguiente")
    a.g.wait_for_selector(".pc h1")
    assert "Tres notas" not in a.g.inner_text(".pc h1")
    a.g.click("[aria-label=Volver]")
    a.g.wait_for_selector(".k")
    g = a.g
    assert (
        g.evaluate(
            "[...document.querySelectorAll('img')].every(i => i.getAttribute('src'))"
        )
        and not a.errors
    )
    on = lambda: g.evaluate("document.documentElement.classList.contains('kids')")
    g.click("nav >> text=Ajustes")
    g.click('[role=switch]:has-text("Modo infantil")')
    a.alone()
    assert not on() and a.db("profiles")[0]["kids"] is False
    time.sleep(0.5)
    a.shot("grown")
    g.reload()
    g.wait_for_selector(".hero")
    assert not g.locator('.head :text("Infantil")').count()
    g.click("nav >> text=Ajustes")
    g.click('[role=switch]:has-text("Modo infantil")')
    g.click("nav >> text=Canciones")
    g.wait_for_selector(".k")
    time.sleep(0.5)
    a.shot("kids-home")


def name(a):
    "the name of the note that sounds, under it, with its sharp; and the advice to install, which goes away when asked to"
    g = a.g
    # Chrome only offers to install when it feels like it, so the offer is made here
    g.add_init_script(
        "addEventListener('load', () => { const e = new Event('beforeinstallprompt'); e.prompt = async () => { window.__asked = true }; e.userChoice = Promise.resolve({ outcome: 'dismissed' }); setTimeout(() => dispatchEvent(e), 300) })"
    )
    a.enter()
    g.click(".inv >> text=Instalar")
    g.wait_for_selector(".inv", state="detached")
    assert g.evaluate("window.__asked")
    a.open("Greensleeves")
    option(g, "view")
    g.click("text=Nombre de la nota que suena")
    g.keyboard.press("Escape")
    time.sleep(1.2)
    g.evaluate("__stand.play(20)")
    a.wait("document.querySelector('g.note.on')", 20)
    seen = {}
    for _ in range(30):
        time.sleep(0.15)
        r = g.evaluate(
            """(() => { const t = document.querySelector('.tag.now'), n = document.querySelector('g.note.on'); if (!t || !n || t.classList.contains('off')) return null
              const a = t.firstElementChild.getBoundingClientRect(), h = n.querySelector('.notehead').getBoundingClientRect(), c = document.querySelector('.fr').getBoundingClientRect()
              return { name: t.textContent, id: n.id, aside: a.left + a.width / 2 - h.left - h.width / 2, below: a.top - h.bottom, framed: c.top < h.top && c.bottom > h.bottom } })()"""
        )
        if r:
            seen[r["id"]] = r
    print("   named:", [x["name"] for x in seen.values()])
    assert len(seen) > 4 and all(
        abs(x["aside"]) < 2 and x["below"] >= 0 and x["framed"] for x in seen.values()
    ), seen
    want = g.evaluate(
        "(() => { const p = __stand.parsed(); return Object.fromEntries(Object.keys(p.names).map(k => [k, p.names[k] + (p.signs[k] ?? '')])) })()"
    )
    do = dict(zip("CDEFGAB", ("Do", "Re", "Mi", "Fa", "Sol", "La", "Si"), strict=True))
    assert all(
        x["name"] == do[want[k][0]] + want[k][1:] for k, x in seen.items()
    ) and any("♯" in v for v in want.values())
    a.shot("name")


def install(a):
    "the splash screen; and on a phone, before anything else, the advice to install: once, by the way of each browser, and never on a computer"
    PHONE = {
        "android": "Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36",
        "ios": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.2 Mobile/15E148 Safari/604.1",
    }
    for name, agent in PHONE.items():
        for w, h in ((360, 640), (390, 844), (844, 390), (820, 1180)):
            c = a.b.new_context(
                viewport={"width": w, "height": h},
                screen={"width": w, "height": h},
                user_agent=agent,
                has_touch=True,
                locale="es-ES",
            )
            g = c.new_page()
            g.on("pageerror", lambda e: a.errors.append(str(e)[:300]))
            g.goto(URL, wait_until="commit")
            g.wait_for_selector("#splash .word")
            g.wait_for_selector(".as h1")
            g.wait_for_selector("#splash", state="detached")
            assert ("tablet" in g.inner_text(".as h1")) == (w == 820)
            time.sleep(0.6)
            SHOTS and g.screenshot(path=str(SHOTS / f"install-{name}-{w}.png"))
            r = g.evaluate(
                "(() => { const s = document.querySelector('.as'), b = [...s.querySelectorAll('button')].map(e => e.getBoundingClientRect()); return [s.scrollWidth <= innerWidth, b.every(r => r.height >= 40 && r.left >= 0 && r.right <= innerWidth), s.scrollHeight - innerHeight] })()"
            )
            assert r[0] and r[1], (name, w, r)
            assert w != 390 or r[2] <= 0, "on a usual phone all of it is seen at once"
            if w != 390:
                c.close()
                continue
            if name == "android":  # the browser does not ask: the steps come up
                assert not g.locator(".as ol").count()
                g.click(".as >> text=Instalar >> nth=-1")
                g.wait_for_selector(".as ol >> text=menú del navegador")
                # and if it does ask, a yes is enough
                g.evaluate(
                    "(() => { const e = new Event('beforeinstallprompt'); e.prompt = async () => { window.__asked = true }; e.userChoice = Promise.resolve({ outcome: 'accepted' }); dispatchEvent(e) })()"
                )
                g.click(".as .main")
                g.wait_for_selector(".as >> text=Ya está")
                assert g.evaluate("window.__asked")
                g.click(".as button")
            else:
                assert "Safari" in g.inner_text(".as ol")
                g.click(".as >> text=Ahora no")
            g.wait_for_selector(".hello")
            time.sleep(0.5)
            g.reload()
            g.wait_for_selector(".hello")
            assert not g.locator(".as").count()
            c.close()
    # A computer is not told
    a.g.goto(URL)
    a.g.wait_for_selector(".hello")


def smooth(a):
    "frames with each effect and the processor slowed down 4 and 6 times"
    a.enter()
    a.open("gruta")
    cdp = a.c.new_cdp_session(a.g)
    for name, k in (
        ("Ninguno", 6),
        ("Humo", 1),
        ("Humo", 4),
        ("Humo", 6),
        ("Cuerdas", 6),
        ("Marcas", 6),
    ):
        if name == "Marcas":  # a hundred of them, and nothing else
            a.g.evaluate(
                "(() => { const j = __stand.jot, k = ['breath', 'ring', 'look', 'sign', 'dynamic'], e = __stand.parsed().events.filter(e => !e.rest); j.enter(); for (let i = 0; i < 100; i++) { j.pick(k[i % 5]); const b = document.getElementById(e[i * 2].ids[0]).querySelector('.notehead').getBoundingClientRect(), p = document.querySelector('.paper').getBoundingClientRect(); j.tap(b.left + b.width / 2 - p.left, b.top + b.height / 2 - p.top) } j.leave() })()"
            )
            print("   marks:", a.g.locator(".jot .m").count())
        effect = "Ninguno" if name == "Marcas" else name
        option(a.g, "view")
        [
            a.g.click("dialog .exp")
            for _ in "1"
            if a.g.get_attribute("dialog .exp", "aria-expanded") == "false"
        ]
        a.g.click(f'dialog .fx >> text="{effect}"')
        a.g.keyboard.press("Escape")
        time.sleep(0.5)
        cdp.send("Emulation.setCPUThrottlingRate", {"rate": k})
        a.g.evaluate("__stand.play(104)")
        time.sleep(1.5)
        d = a.g.evaluate(
            "new Promise(ok => { const d = []; let l = 0; const f = t => { if (l) d.push(t - l); l = t; if (d.length < 480) requestAnimationFrame(f); else ok(d) }; requestAnimationFrame(f) })"
        )
        q = a.g.evaluate("__stand.fx()")
        a.g.evaluate("__stand.pause()")
        time.sleep(0.4)
        m = sorted(d)[len(d) // 2]
        late = sum(x > m * 1.6 for x in d) / len(d)
        print(
            f"   {name}, CPU/{k}: {1000 / m:.0f} fps, late frames {late:.1%}, worst {max(d):.0f} ms, {q}"
        )
        assert q["on"] or effect == "Ninguno"
        assert m < 18 and late < 0.05


MIC = """navigator.mediaDevices.getUserMedia = async () => { const e = __app, c = e.ctx, d = c.createMediaStreamDestination(), l = c.createDelay(1), g = c.createGain(); l.delayTime.value = .15; g.gain.value = .3; e.output.connect(l).connect(g).connect(d); window.__mic = d; const o = c.createOscillator(), z = c.createGain(); z.gain.value = 2e-4; o.connect(z).connect(d); o.start(); return d.stream }
window.__flute = wrong => { (window.__old ?? []).forEach(s => s.stop()); window.__old = []; const e = __app, c = e.ctx, l = e.log[0], v = c.createGain(); v.gain.value = .9; v.connect(__mic); __stand.info().solo.forEach(([q, d, m], i) => { const a = __stand.sec(q), n = (__stand.sec(q + d) - a) / l.rate, x = i in wrong ? wrong[i] : 0; if (x === null || a < l.from - .01) return; const s = c.createBufferSource(), g = c.createGain(), t = l.play + (a - l.from) / l.rate + .17; s.buffer = e.solo; s.playbackRate.value = 2 ** (x / 12); s.connect(g).connect(v); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(1, t + .01); g.gain.setValueAtTime(1, t + n - .02); g.gain.linearRampToValueAtTime(0, t + n); if (l.rate < .99) { s.loop = true; s.loopStart = a + n * l.rate * .4; s.loopEnd = a + n * l.rate * .8 } s.start(t, a); s.stop(t + n + .01); __old.push(s) }) }"""


def ear(a):
    "listens to a flute with three mistakes and a missing note, with the band sounding in the same microphone"
    a.c.add_init_script("addEventListener('DOMContentLoaded', () => { " + MIC + " })")
    a.enter()
    a.open("Cumpleaños")
    option(a.g, "guide")
    a.wait("__stand.e.hasSolo")
    option(a.g, "ear")
    a.g.click("dialog [role=switch]")
    time.sleep(0.8)
    a.g.click("dialog [role=switch]:has-text('Poder guardar')")
    a.shot("ear1")
    assert a.g.evaluate("__stand.ear.on")
    a.g.keyboard.press("Escape")
    time.sleep(0.4)
    bad = {3: 2, 8: None, 12: -1, 17: 1}
    js = "x => __flute(x)"
    arg = {str(k): v for k, v in bad.items()}

    def play():
        a.g.evaluate("__stand.play()")
        a.g.evaluate(js, arg)

    def verdicts():
        return a.g.evaluate(
            "__stand.told().map(t => [t.h.v, t.h.midi ?? null, t.h.off ?? null])"
        )

    solo = "new Promise(ok => { const e = __stand.e, a = e.ctx.createAnalyser(), b = new Float32Array(2048); let m = 0, n = 0; e.soloGain.connect(a); const f = () => { a.getFloatTimeDomainData(b); for (const x of b) m = Math.max(m, Math.abs(x)); if (++n < 60) setTimeout(f, 40); else { e.soloGain.disconnect(a); ok(m) } }; setTimeout(f, 300) })"
    a.g.evaluate("__stand.play(9)")
    a.wait('__stand.s.where&&__stand.s.where.state=="play"')
    q = a.g.evaluate(solo)
    option(a.g, "guide")
    a.g.wait_for_selector("text=Mientras suena la guía, no te escucho")
    time.sleep(0.3)
    r = a.g.evaluate(solo)
    print("   guide:", round(q, 3), "and, when asked for,", round(r, 3))
    assert q < 0.001 and r > 0.03
    assert not chip(a.g, "ear")
    time.sleep(3)
    a.g.evaluate("__stand.pause()")
    time.sleep(1)
    # With the guide in it, a take is nobody's: neither judged nor kept
    assert not a.g.evaluate("__stand.report()")
    assert not a.g.locator('text="Escucharme"').count()
    option(a.g, "guide")
    assert chip(a.g, "ear")
    # With nobody playing, it says so, and gives no mark
    a.g.evaluate("__stand.play(0)")
    time.sleep(9)
    a.g.evaluate("__stand.pause()")
    a.g.wait_for_selector("text=No te he oído tocar", timeout=15000)
    assert not a.g.locator(".said .num").count()
    a.g.evaluate("document.querySelector('[aria-label=\"Ir al principio\"]').click()")
    play()
    time.sleep(13)
    a.g.evaluate("__stand.pause()")
    a.wait("__stand.report()", 15)
    time.sleep(0.7)
    a.shot("ear2")
    v = verdicts()
    print(
        "   paused:",
        len(v),
        "notes,",
        [(i, *x[:2]) for i, x in enumerate(v) if x[0] != "ok"],
    )
    assert (
        len(v) > 6
        and v[3][0] == "wrong"
        and sum(x[0] == "ok" for x in v) >= len(v) - 4
        and a.g.locator(".pen path").count() >= 1
    )
    # The take can be saved to a file, with everything that is needed to look at it (tools/bt/recording.py)
    a.g.click('text="Guardar la grabación"')
    a.g.click("text=Con fallos a propósito")
    a.g.click("dialog >> text=Por el altavoz")
    a.shot("ear-save")
    with a.g.expect_download() as w:
        a.g.click('dialog >> text="Guardar el archivo"')
    f = Path(w.value.path()).read_bytes()
    n = int.from_bytes(f[40:44], "little")
    facts, data = json.loads(f[44 : 44 + n]), f[44 + n + n % 2 :]
    assert f[36:40] == b"tuti" and data[:4] == b"data", f[:60]
    size = int.from_bytes(data[4:8], "little") / 4 / 24000
    assert size > 10 and len(facts["notes"]) == len(v) == len(facts["report"]["notes"])
    assert facts["told"] == "faults" and not facts["sounding"]["guide"], facts
    assert 0 < facts["notes"][0]["t0"] < facts["notes"][-1]["t1"] < size
    left, right = (
        max(abs(x) for x in struct.unpack(f"<{(len(data) - 8) // 2}h", data[8:])[k::2])
        for k in (0, 1)
    )
    assert left > 300 and right > 300, (left, right)
    a.g.keyboard.press("Escape")
    a.wait("!document.querySelector('dialog[open]')")
    # What was played can be heard again, at its place in the score, and the band is silent
    a.g.click('text="Escucharme"')
    a.wait('__stand.s.where && __stand.s.where.state == "play"')
    heard = a.g.evaluate(
        """new Promise(ok => { const e = __stand.e, n = e.ctx.createAnalyser(), b = e.ctx.createAnalyser(); n.fftSize = b.fftSize = 4096; e.out.connect(n); e.bandGain.connect(b)
        const d = new Float32Array(n.frequencyBinCount), t = new Float32Array(4096), out = [], solo = __stand.info().solo; let band = 0
        const f = () => { const w = __stand.s.where; if (!w || out.length > 60) { e.out.disconnect(n); e.bandGain.disconnect(b); return ok([out, band]) }
          n.getFloatFrequencyData(d); b.getFloatTimeDomainData(t); for (const x of t) band = Math.max(band, Math.abs(x))
          const i = solo.findIndex(([q, l]) => w.media > __stand.sec(q) + 0.16 && w.media < __stand.sec(q + l) - 0.03)
          if (i >= 0) { let k = 40; for (let j = 40; j < 400; j++) if (d[j] > d[k]) k = j; out.push([i, 69 + 12 * Math.log2(k * e.ctx.sampleRate / 4096 / 440) - solo[i][2]]) }
          setTimeout(f, 60) }; f() })"""
    )
    # its first harmonic is often the strongest: an octave away is the same note
    near = [abs((x + 6) % 12 - 6) < 0.7 for i, x in heard[0] if i not in bad]
    print(
        "   heard again:",
        len(near),
        "looks,",
        sum(near),
        "in their place; band",
        heard[1],
    )
    assert len(near) > 15 and sum(near) > 0.75 * len(near) and heard[1] < 1e-4
    assert a.g.locator(".pen path").count() >= 1
    a.shot("ear-again")
    seconds = a.g.evaluate("__stand.pause(), __stand.s.phase")
    assert seconds == "ready"
    b = a.g.evaluate(
        "(() => { const r = document.getElementById(__stand.parsed().bars[5].id).querySelector('g.staff>path').getBoundingClientRect(); return [r.left + r.width / 2, r.top + 8, __stand.parsed().bars[5].q] })()"
    )
    a.g.mouse.click(*b[:2])
    a.wait(f"__stand.s.where && __stand.s.q >= {b[2]} && __stand.s.q < {b[2] + 3}")
    a.g.keyboard.press("Space")
    a.g.click('text="Ya me he escuchado"')
    a.g.wait_for_selector('text="Escucharme"')
    a.g.evaluate("__stand.e.where()")
    a.g.evaluate("document.querySelector('[aria-label=\"Ir al principio\"]').click()")
    play()
    a.wait('document.querySelector(".res .pc")', 70)
    time.sleep(0.6)
    a.shot("ear3")
    v = verdicts()
    r = a.g.evaluate("__stand.report()")
    midi = a.g.evaluate("__stand.info().solo.map(n => n[2])")
    print(
        "   whole:",
        {
            k: (round(x, 3) if isinstance(x, float) else x)
            for k, x in r.items()
            if k != "notes"
        },
    )
    assert r["leak"] and abs(r["delay"] - 0.15) < 0.08
    for i, x in bad.items():
        assert v[i][0] == ("missing" if x is None else "wrong") and (
            x is None or v[i][1] == midi[i] + x
        ), (
            i,
            x,
            v[i],
        )
    odd = [(i, x) for i, x in enumerate(v) if x[0] != "ok" and i not in bad]
    assert len(odd) < 4 and all(x[0] == "doubt" for _, x in odd), odd
    s = a.db("sessions")[-1]
    n = len(v) - len(odd)
    assert abs(s["accuracy"] - (n - 4) / n) < 0.001 and s["rating"], s
    # And what was found out is kept, for the tutor and the statistics
    t = s["takes"][-1]
    assert t["whole"] and t["heard"]["wrong"] + t["heard"]["missing"] == 4, s
    assert sum(t["heard"]["bad"].values()) == 4 and t["heard"]["by"]["high"][1] > 0, t
    # A work that is played whole, without the guide, gets a mark
    mark = a.g.inner_text(".res .mk b")
    assert 5 <= float(mark.replace(",", ".")) < 10, mark
    # Listening from there, one comes back there
    a.g.click(".res >> text=Más opciones")
    a.g.click('.res >> text="Escucharme"')
    a.wait('__stand.s.where && __stand.s.where.state == "play"')
    a.g.evaluate("__stand.pause()")
    a.g.click('text="Ya me he escuchado"')
    a.g.wait_for_selector(".res .pc")
    a.g.click(".res .x")
    a.g.wait_for_selector(".res", state="detached")
    a.wait(
        '__stand.told().filter(t => t.h.v == "wrong" || t.h.v == "missing").length == 4 && document.querySelectorAll(".pen path").length >= 4',
        8,
    )
    a.shot("ear4")


def silence(a):
    "a phone whose microphone is open and gives nothing: it is asked for in another way before the music, and never while it sounds; if there is none, it is said; and one that is lost with the music is asked for in another way the next time"
    g = a.g
    a.c.add_init_script(
        """window.__asked = []; window.__good = 1; addEventListener('DOMContentLoaded', () => { navigator.mediaDevices.getUserMedia = async w => {
          const c = __app.ctx, d = c.createMediaStreamDestination(), n = __asked.push(w.audio); if (n <= __good) return d.stream
          const o = c.createOscillator(), z = window.__z = c.createGain(); z.gain.value = .02; o.connect(z).connect(d); o.start(); return d.stream } })"""
    )
    a.flute()
    a.enter()
    a.open("Flauta para Hugo")
    option(g, "follow")
    a.wait("__stand.ear.on")
    g.click(".go")
    g.wait_for_selector(".live .level")
    a.wait("__stand.ear.level > .01", 10)
    assert g.evaluate("__asked.length") == 2 and not g.locator(".deaf").count()
    a.shot("silence1")
    g.evaluate("__stand.pause()")
    # The way that heard is the first one the next time
    assert g.evaluate("localStorage.getItem('mic-way')") == "1", g.evaluate(
        "[localStorage.getItem('mic-way'), __asked, __stand.ear.way, __stand.ear.top]"
    )
    # Another one that never gives anything
    g.evaluate("(__stand.ear.close(), __asked.length = 0, __good = 7)")
    g.click(".go")
    g.wait_for_selector(".deaf", timeout=25000)
    asked = g.evaluate("__asked")
    assert len(asked) == 7 and asked[6] is True, asked
    a.shot("silence2")
    # Whoever had it has let it go
    g.click(".deaf button")
    a.wait("__stand.ear.level > .01", 10)
    g.wait_for_selector(".live .level")
    assert not g.locator(".deaf").count()
    # With music: it is proved before the first note, and not asked for again while it sounds
    g.evaluate("(__stand.pause(), __stand.ear.close(), __asked.length = 0, __good = 2)")
    option(g, "band")
    option(g, "ear")
    g.click("dialog [role=switch]")
    g.keyboard.press("Escape")

    def plays():
        g.evaluate("void __stand.play()")
        a.wait('__stand.s.phase == "playing" && __stand.s.where?.state == "play"', 25)
        return g.evaluate("__asked.length")

    assert plays() == 3 and g.evaluate("__stand.ear.level > .01"), g.evaluate("__asked")
    assert g.evaluate("__asked[2].channelCount == 1") is True
    # and now it is lost with the music
    g.evaluate("(__stand.ear.clear(), __z.gain.value = 0)")
    time.sleep(1)
    g.evaluate("(__stand.ear.top = 0)")
    time.sleep(9)
    assert g.evaluate("__asked.length") == 3
    g.evaluate("__stand.pause()")
    g.wait_for_selector("text=lo pediré de otra manera", timeout=15000)
    g.evaluate("(__asked.length = 0, __good = 0)")
    a.wait('__stand.s.phase == "ready"')
    plays()
    assert g.evaluate("__asked.length == 1 && __asked[0].noiseSuppression === false"), (
        g.evaluate("__asked")
    )
    g.evaluate("__stand.pause()")
    a.wait('__stand.s.phase == "ready"')
    # Nothing at all: it is said, and the music sounds the same, with the microphone let go
    g.evaluate("(__stand.ear.close(), __asked.length = 0, __good = 9)")
    assert plays() == 7 and not g.evaluate("__stand.ear.on")
    g.wait_for_selector("text=En el afinador puedes probarlo")
    a.shot("silence3")
    # A score that is only open, with nobody touching it, has neither the sound nor the microphone open
    g.evaluate("(__asked.length = 0, __good = 0)")
    g.evaluate("__stand.pause()")
    a.wait('__stand.s.phase == "ready"')
    a.wait("__app.ctx.state == 'suspended' && !__stand.ear.on", 20)
    assert plays() == 1 and g.evaluate("__app.ctx.state == 'running'")


def dark(a):
    "with the screen off no sound is left open, which would empty the battery, and on coming back everything is as it was"
    g = a.g
    a.c.add_init_script(
        """window.__made = []; const Real = AudioContext; window.AudioContext = class extends Real { constructor(o) { super(o); __made.push(this) } }
        window.__screen = on => { for (const [k, v] of [['hidden', !on], ['visibilityState', on ? 'visible' : 'hidden']]) Object.defineProperty(document, k, { value: v, configurable: true }); document.dispatchEvent(new Event('visibilitychange')) }"""
    )
    a.flute()
    a.enter()
    a.open("Flauta para Hugo")
    states = "__made.map(c => c.state)"
    for playing in (True, False):
        if playing:
            g.evaluate("__stand.play()")
            a.wait('__stand.s.where && __stand.s.where.state == "play"')
        assert "running" in g.evaluate(states)
        g.evaluate("__screen(false)")
        a.wait('__made.every(c => c.state != "running")', 5)
        # Nor is it opened by something that was about to begin
        g.evaluate("__app.ctx.resume()")
        time.sleep(0.5)
        assert "running" not in g.evaluate(states)
        g.evaluate("__screen(true)")
        a.wait('__app.ctx.state == "running"', 5)
        assert not g.evaluate("__app.playing"), "it waits for whoever comes back"
    g.evaluate("__stand.play()")
    a.wait('__stand.s.where && __stand.s.where.state == "play"')
    t = g.evaluate("__app.ctx.currentTime")
    a.wait(f"__app.ctx.currentTime > {t} + 1", 5)


def follow(a):
    "the score follows the player: no sound but theirs, a stop, bars played again, a bar touched, the end, listening back, and no microphone"
    g = a.g
    a.c.add_init_script(
        "window.__deny = false; addEventListener('DOMContentLoaded', () => { "
        + MIC.split("\n")[0].replace(
            "async () => {",
            "async () => { if (__deny) throw new DOMException('', 'NotAllowedError');",
        )
        + " })"
    )
    # A player with a time of their own: pieces of the guide flute, note by note, straight into the microphone
    a.c.add_init_script(
        """window.__perform = plan => { const e = __app, c = e.ctx, N = __stand.info().solo, sec = __stand.sec, out = []; let t = c.currentTime + .4
          for (const [from, to, slow, rest] of plan) { t += rest; N.forEach(([q, d], i) => { if (q < from || q >= to) return
            const a = sec(q), n = sec(q + d) - a, next = N[i + 1] ? sec(N[i + 1][0]) - a : n, k = slow * (1 + .25 * Math.sin(i / 3)), len = Math.min(n, n * k) - .03
            const s = c.createBufferSource(), v = c.createGain(); s.buffer = __solo; s.connect(v).connect(__mic)
            v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(.8, t + .015); v.gain.setValueAtTime(.8, t + len - .03); v.gain.linearRampToValueAtTime(0, t + len)
            s.start(t, a); s.stop(t + len + .01); out.push([t, i]); t += next * k }) }
          window.__truth = out; window.__over = t; return t - c.currentTime }"""
    )
    a.flute()
    a.enter()
    a.open("Flauta para Hugo")
    # The guide is only a way of having a flute here; it is off again before starting
    option(g, "guide")
    a.wait("__stand.e.hasSolo")
    g.evaluate("window.__solo = __stand.e.solo")
    option(g, "guide")
    option(g, "follow")
    a.wait("__stand.ear.on")
    a.shot("follow1")
    assert (
        g.locator(".ctl button").count() == 3 and g.locator(".chips button").count() == 1
    )
    g.click(".go")
    g.wait_for_selector('.live >> text="Toca cuando quieras"')
    time.sleep(1.2)
    N = g.evaluate("__stand.info().solo.map(n => n[0])")
    bars = g.evaluate("__stand.parsed().bars.map(b => b.q)")
    assert a.st()["q"] == N[0], "it waits at the first note"
    # Eight bars, a stop of three seconds, two more; from the fifth again, up to the twelfth
    plan = [
        [0, bars[8], 1.2, 0],
        [bars[8], bars[10], 0.9, 3],
        [bars[4], bars[12], 1, 0.7],
    ]
    g.evaluate(
        """plan => { const e = __app, n = e.ctx.createAnalyser(), b = new Float32Array(2048); e.output.connect(n); window.__loud = 0; window.__seen = []
        window.__watch = setInterval(() => { n.getFloatTimeDomainData(b); for (const x of b) __loud = Math.max(__loud, Math.abs(x)); __seen.push([e.ctx.currentTime, __stand.s.q]) }, 30); __perform(plan) }""",
        plan,
    )
    a.wait("__app.ctx.currentTime > __truth[14][0]")
    a.shot("follow2")
    a.wait("__app.ctx.currentTime > __over + .3", 60)
    truth, seen, loud = g.evaluate(
        "(clearInterval(__watch), [__truth, __seen, __loud])"
    )
    at = lambda l, t: max((x for x in l if x[0] <= t), default=l[0])[1]
    good = late = 0
    look = [(t, q) for t, q in seen if truth[0][0] < t < truth[-1][0]]
    back = next(t for (_, i), (t, j) in zip(truth, truth[1:]) if j < i)
    for t, q in look:
        i = at(truth, t)
        note = max(k for k, x in enumerate(N) if x <= q + 1e-3)
        good += abs(note - i) <= 1
        late += abs(note - i) > 1 and back < t < back + 4
    stop = next(t for (t, i), (u, j) in zip(truth, truth[1:]) if u - t > 3)
    held = {
        max(k for k, x in enumerate(N) if x <= q + 1e-3)
        for t, q in seen
        if stop + 1 < t < stop + 3
    }
    print(
        f"   {good} of {len(look)} looks at the note or beside it, {late} of the others after going back; loudest {loud}"
    )
    assert loud == 0, "it must not sound"
    assert good > 0.9 * len(look) and held == {at(truth, stop)}, (good, len(look), held)
    assert a.st()["phase"] == "playing", "a stop does not end it"
    # A finger on another bar, and it waits there
    x, y = (
        g.evaluate(
            "(() => { const r = document.getElementById(__stand.parsed().bars[2].id).querySelector('g.staff>path').getBoundingClientRect(); return [r.left + r.width / 2, Math.max(r.top + 12, 130)] })()"
        )
        if g.evaluate(
            "document.getElementById(__stand.parsed().bars[2].id).getBoundingClientRect().top > 60"
        )
        else (None, None)
    )
    if x:
        g.mouse.click(x, y)
        a.wait(f"__stand.s.q === {next(q for q in N if q >= bars[2])}")
    g.keyboard.press("ArrowRight")
    time.sleep(0.2)
    assert a.st()["phase"] == "playing"
    g.keyboard.press("Space")
    a.wait('__stand.s.phase == "ready"')
    a.shot("follow3")
    # What was played is heard again, and the score goes the way it went
    g.click('text="Escucharme"')
    a.wait('__stand.s.where && __stand.s.phase == "playing"')
    t0, t1 = truth[0][0], truth[20][0]
    a.wait(f"__stand.s.q >= {N[truth[20][1]] - 1.1}", t1 - t0 + 8)
    q = a.st()["q"]
    assert q < N[truth[20][1]] + 4, q
    g.keyboard.press("Space")
    # In every size its buttons are within the screen, and the take goes out as a file that any player opens
    was = g.viewport_size
    for w, h in ((320, 640), (390, 780), (780, 360)):
        g.set_viewport_size({"width": w, "height": h})
        time.sleep(0.4)
        a.shot(f"heard-{w}")
        out = g.evaluate(
            "[...document.querySelectorAll('footer button')].map(e => [e.innerText, e.getBoundingClientRect()]).filter(([, r]) => r.left < 0 || r.right > innerWidth || r.bottom > innerHeight).map(([t]) => t)"
        )
        assert not out, (w, out)
    g.set_viewport_size(was)
    g.evaluate("navigator.canShare = undefined")
    with g.expect_download() as d:
        g.click('footer >> text="Guardar"')
    b = Path(d.value.path()).read_bytes()
    n = struct.unpack("<I", b[40:44])[0]
    told = json.loads(b[44 : 44 + n])
    print("  ", d.value.suggested_filename, len(b) // 1000, "kB", told["trail"][-1:])
    assert b[:4] == b"RIFF" and b[22] == 1 and len(b) > 48000 and told["health"]
    g.click('text="Ya me he escuchado"')
    # The end: the last three bars, and it stops by itself
    g.evaluate("__stand.play(__stand.parsed().bars.at(-6).q)")
    a.wait("__stand.steps().length")
    g.evaluate("__perform([[__stand.parsed().bars.at(-6).q, 1e9, 1, 0]])")
    a.wait('__stand.s.phase == "ready"', 40)
    # Remembered; and without permission, it is said and everything is as always
    g.reload()
    a.open("Flauta para Hugo")
    assert chip(g, "follow")
    g.evaluate("__deny = true")
    g.click(".go")
    g.wait_for_selector("text=Sin permiso para usar el micrófono")
    a.wait('__stand.s.where && __stand.s.where.state == "count"')
    assert not chip(g, "follow")


def touch(a):
    "with fingers, on a phone: pinch, hold and drag, two taps; and nothing too small for a fingertip"
    g = a.g
    g.set_viewport_size({"width": 390, "height": 844})
    cdp = a.c.new_cdp_session(g)
    cdp.send("Emulation.setEmitTouchEventsForMouse", {"enabled": False})
    cdp.send(
        "Emulation.setTouchEmulationEnabled", {"enabled": True, "maxTouchPoints": 5}
    )
    tiny = {}

    def fingers(kind, *pts):
        cdp.send(
            "Input.dispatchTouchEvent",
            {
                "type": kind,
                "touchPoints": [
                    {"x": x, "y": y, "id": i} for i, (x, y) in enumerate(pts)
                ],
            },
        )

    def audit(where):
        for t in g.evaluate(
            "[...document.querySelectorAll('button,input[type=range],select')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.top < innerHeight && r.bottom > 0 && !e.closest('[inert]') && (r.width < 40 || r.height < 40) }).map(e => (e.ariaLabel || e.innerText || e.className).slice(0, 30) + ' ' + Math.round(e.getBoundingClientRect().width) + 'x' + Math.round(e.getBoundingClientRect().height))"
        ):
            tiny.setdefault(where, []).append(t)

    a.enter()
    # A finger that goes down the page over a slider leaves it as it was; sideways, or lifted at once, it moves it
    to_settings(g)
    bar = g.locator('input[aria-label="Volumen general"]')
    bar.scroll_into_view_if_needed()
    loud = lambda: int(bar.input_value())
    for ends in ((0, -14, -60, -120), (0, 10, 30, 50)):
        r = bar.bounding_box()
        x, y = r["x"] + r["width"] * 0.3, r["y"] + r["height"] / 2
        fingers("touchStart", (x, y))
        for d in ends:
            fingers("touchMove", (x + 1, y + d))
            time.sleep(0.03)
        fingers("touchEnd")
        time.sleep(0.4)
        assert loud() == 100, (ends, loud())
    bar.scroll_into_view_if_needed()
    r = bar.bounding_box()
    x, y = r["x"] + r["width"] * 0.3, r["y"] + r["height"] / 2
    fingers("touchStart", (x, y))
    fingers("touchEnd")
    time.sleep(0.2)
    assert 38 < loud() < 50, loud()
    fingers("touchStart", (x, y))
    for d in (5, 15, 40, 90):
        fingers("touchMove", (x + d, y + 2))
        time.sleep(0.03)
    fingers("touchEnd")
    time.sleep(0.2)
    assert 55 < loud() < 80, loud()
    time.sleep(0.5)
    assert any(x.get("volAll") == loud() / 100 for x in a.db("kv"))
    bar.fill("100")
    g.click("nav >> text=Biblioteca")
    a.wait("document.querySelectorAll('section:has(.hs)').length > 1")
    audit("library")
    wide = {}
    side = lambda n: wide.setdefault(
        n,
        g.evaluate(
            "(() => { const s = document.querySelector('.screen'); return s.scrollWidth - s.clientWidth })()"
        ),
    )
    side("Para ti")
    g.evaluate(
        "document.querySelectorAll('section:has(.hs)')[1].scrollIntoView({ block: 'center' })"
    )
    time.sleep(0.4)
    y = g.locator("section:has(.hs) h2").nth(1).bounding_box()["y"] + 12
    g.evaluate("window.__row = [...document.querySelectorAll('section .hs')][1]")
    at = lambda: g.evaluate(
        "[document.querySelector('.screen').scrollLeft, __row.scrollLeft, document.querySelector('section:has(.hs) h2').getBoundingClientRect().left]"
    )
    was = at()
    fingers("touchStart", (300, y))
    [(fingers("touchMove", (300 - 25 * k, y)), time.sleep(0.02)) for k in range(1, 10)]
    assert at() == was, ("a heading drags the page", was, at())
    fingers("touchEnd")
    time.sleep(0.3)
    fingers("touchStart", (300, y + 110))
    [
        (fingers("touchMove", (300 - 25 * k, y + 110)), time.sleep(0.02))
        for k in range(1, 10)
    ]
    fingers("touchEnd")
    time.sleep(0.5)
    assert at()[1] > 60 and at()[0] == 0, ("the row must move", at())
    g.click('text="Todas"')
    time.sleep(0.5)
    side("Todas")
    audit("Todas")
    g.click('text="Para ti"')
    [
        (g.click(f"nav >> text={t}"), time.sleep(0.6), audit(t), side(t))
        for t in ("Progreso", "Afinador", "Ajustes")
    ]
    g.click("nav >> text=Biblioteca")
    time.sleep(0.5)
    assert not any(wide.values()), wide
    a.open("Greensleeves", False)
    audit("piece")
    g.click(".acts .main")
    a.ready()
    time.sleep(1.2)
    audit("stand")
    over = lambda: g.evaluate(
        "[...document.querySelectorAll('.ctl button')].some(b => { const r = b.getBoundingClientRect(); return r.width && (r.left < 0 || r.right > innerWidth) })"
    )
    assert not over()
    a.shot("touch1")
    bar = lambda i: g.evaluate(
        "i => { const b = document.getElementById(__stand.parsed().bars[i].id).querySelector('g.staff>path').getBoundingClientRect(); return [b.left + b.width / 2, b.top + 12] }",
        i,
    )
    before = a.st()["systems"]
    fingers("touchStart", (150, 400))
    fingers("touchStart", (150, 400), (240, 400))
    for k in range(1, 9):
        fingers("touchMove", (150 - 5 * k, 400), (240 + 5 * k, 400))
        time.sleep(0.03)
    a.shot("touch2")
    assert g.locator(".size").is_visible()
    fingers("touchEnd")
    time.sleep(1.2)
    a.shot("touch3")
    s = a.st()
    assert (
        s["systems"] > before
        and s["phase"] == "ready"
        and g.locator(".size").count() == 0
        and g.evaluate("document.querySelector('.paper').style.transform") == ""
        and g.evaluate("visualViewport.scale") == 1
    ), s
    x, y = bar(5)
    fingers("touchStart", (x, y))
    time.sleep(0.55)
    X, Y = bar(8)
    for k in range(1, 11):
        fingers("touchMove", (x + (X - x) * k / 10, y + (Y - y) * k / 10))
        time.sleep(0.03)
    a.shot("touch4")
    fingers("touchEnd")
    time.sleep(0.4)
    assert a.st()["loop"] == [5, 8] and a.st()["phase"] == "ready", a.st()
    a.shot("touch5")
    assert not over(), "the controls do not fit"
    top = g.evaluate("document.querySelector('.view').scrollTop")
    fingers("touchStart", (200, 600))
    for k in range(1, 9):
        fingers("touchMove", (200, 600 - 30 * k))
        time.sleep(0.02)
    fingers("touchEnd")
    time.sleep(1.4)
    assert (
        g.evaluate("document.querySelector('.view').scrollTop") > top + 100
        and a.st()["phase"] == "ready"
    ), "one finger must scroll"
    n = g.evaluate(
        "__stand.parsed().bars.findIndex(b => { if (b.i < 9) return false; const r = document.getElementById(b.id).querySelector('g.staff>path').getBoundingClientRect(); return r.top > 250 && r.left > 10 })"
    )
    x, y = bar(n)
    for _ in 1, 2:
        fingers("touchStart", (x, y))
        fingers("touchEnd")
        time.sleep(0.02)
    a.wait('__stand.s.phase=="playing"')
    time.sleep(2.5)
    q = a.st()["q"]
    b = g.evaluate(
        "i => { const b = __stand.parsed().bars[i]; return [b.q, b.end] }", n
    )
    assert b[0] - 3.1 <= q <= b[1] + 6, (n, b, q)
    a.shot("touch6")
    fingers("touchStart", (200, 500))
    fingers("touchEnd")
    time.sleep(0.5)
    assert a.st()["phase"] == "ready", "a tap must pause"
    assert not a.db("marks") and not g.locator(".jot").count(), (
        "nobody asked for a mark"
    )
    print("   smaller than 40 px:", tiny or "nothing")


def favourites(a):
    "the works with a heart have their row on the first page and a button beside the search, which also says how to have one"
    g = a.g
    a.enter()
    heart = '[aria-label="Tus favoritas"]'
    assert g.locator(".loved").count() == 0
    g.click(heart)
    g.wait_for_selector("text=Todavía no tienes favoritas")
    g.click(heart)
    for name in ("Greensleeves", "Para Elisa"):
        a.open(name, stand=False)
        g.click('[aria-label="Añadir a favoritas"]')
        g.evaluate("history.back()")
        g.wait_for_selector("input[type=search]")
        time.sleep(0.6)
    g.fill("input[type=search]", "")
    g.click('button:has-text("Para ti")')
    g.wait_for_selector(".loved")
    names = g.locator(".loved .c b").all_inner_texts()
    assert sorted(names) == ["Greensleeves", "Para Elisa"], names
    a.shot("favourites")
    g.click(heart)
    g.wait_for_selector(".it")
    assert g.locator(".it").count() == 2
    assert g.get_attribute(heart, "aria-pressed") == "true"
    g.click(heart)
    a.wait("document.querySelectorAll('.it').length !== 2")
    g.set_viewport_size({"width": 360, "height": 740})
    g.click('button:has-text("Para ti")')
    b = g.locator(heart).bounding_box()
    assert b["width"] >= 40 and b["height"] >= 40, b
    assert g.evaluate("document.documentElement.scrollWidth") <= 360
    g.evaluate("document.querySelector('.screen').scrollTop = 0")
    a.shot("favourites-phone")


def looks(a):
    "papers, colours of the notes, the cursor, and notes that go some bars after they sound"
    g = a.g
    a.enter()
    KV = "x => new Promise(ok => { const r = indexedDB.open('backingtrainer'); r.onsuccess = () => { const t = r.result.transaction('kv', 'readwrite').objectStore('kv'); const q = x ? t.put(x, 'settings') : t.get('settings'); q.onsuccess = () => { r.result.close(); ok(q.result) } } })"
    g.evaluate(KV, {"cursor": "trail", "paper": "night", "volBand": 0.5})
    g.reload()
    g.wait_for_selector(".hero")
    a.open("Greensleeves")
    assert (
        g.locator(".curs.frame").count() == 1
        and g.evaluate("__stand.fx().on") is not True
        and g.locator(".stand.night").count() == 1
    ), "settings of an older version"
    option(g, "view")
    seen = set()
    for n in (
        "Crema",
        "Blanco",
        "Pergamino",
        "Reciclado",
        "Acuarela",
        "Noche",
        "Pizarra",
        "Nogal",
        "Negro",
    ):
        g.click(f'dialog .pp >> text="{n}"')
        time.sleep(0.15)
        seen.add(
            g.evaluate(
                "(() => { const s = getComputedStyle(document.querySelector('.stand')), r = getComputedStyle(document.querySelector('.roll')); const L = c => { const [r, g, b] = c.match(/[\\d.]+/g).map(x => (x /= 255) <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b }, d = document.createElement('i'); d.style.color = s.getPropertyValue('--edge'); document.body.append(d); const p = L(getComputedStyle(d).color), worst = Math.min(...['c0', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'graphite', 'blue', 'green', 'violet'].map(i => { d.style.color = s.getPropertyValue('--' + i); const c = L(getComputedStyle(d).color); return (Math.max(c, p) + .05) / (Math.min(c, p) + .05) })); d.remove(); window.__worst = Math.min(window.__worst ?? 99, worst); return s.color + r.backgroundImage })()"
            )
        )
    assert len(seen) == 9, seen
    w = g.evaluate("__worst")
    print("   weakest colour against its paper:", round(w, 1), "to 1")
    assert w >= 3
    g.click('dialog .pp >> text="Crema"')
    g.click('dialog >> text="Por nombre"')
    time.sleep(0.2)
    c = g.evaluate(
        "(() => { const m = {}; for (const [id, n] of Object.entries(__stand.parsed().names)) { const e = document.getElementById(id)?.querySelector('.notehead'); if (e) (m[n] ??= new Set()).add(getComputedStyle(e).color) } return Object.fromEntries(Object.entries(m).map(([k, v]) => [k, [...v]])) })()"
    )
    assert (
        len(c) >= 6
        and all(len(v) == 1 for v in c.values())
        and len({v[0] for v in c.values()}) == len(c)
    ), c
    g.click("dialog .exp")
    g.click('dialog .fx >> text="Humo"')
    g.click('dialog >> text="Un compás después"')
    time.sleep(0.5)
    g.keyboard.press("Escape")
    time.sleep(0.4)
    k = g.evaluate(KV)
    assert (
        k["paper"] == "paper"
        and k["hue"] == "names"
        and k["late"] == 1
        and k["volBand"] == 0.5
    ), k
    gone = "(() => { const s = __stand.s, ids = __stand.parsed().events.filter(e => !e.rest).map(e => ({ q: e.q, off: document.getElementById(e.ids[0]).classList.contains('ash') })); return { q: s.q, off: Math.max(...ids.filter(i => i.off).map(i => i.q), -1), next: Math.min(...ids.filter(i => !i.off && i.q >= 12).map(i => i.q)), n: ids.filter(i => i.off).length } })()"
    g.evaluate("__stand.play(12)")
    a.wait('__stand.s.where&&__stand.s.q>18.5&&__stand.s.where.state=="play"', 30)
    r = g.evaluate(gone)
    a.shot("looks")
    print("   one bar later:", r)
    assert r["n"] and r["off"] <= r["q"] - 3 + 0.1 and r["next"] >= r["q"] - 3 - 0.25, r
    g.evaluate("__stand.pause()")
    time.sleep(0.4)
    assert g.evaluate(gone)["n"] == 0
    g.evaluate("__stand.setLoop([5,5])")
    g.evaluate("__stand.play()")
    most = 0
    t = time.time()
    while time.time() - t < 9:
        most = max(most, g.evaluate(gone)["n"])
        time.sleep(0.1)
    assert most >= 2, "in a passage of one bar the notes must go too"
    g.evaluate("__stand.pause()")


def cursor(a):
    "the rectangle is around the note that sounds, and that note is painted, on every paper"
    g = a.g
    a.enter()
    a.open("Greensleeves")
    look = """(() => { const f = document.querySelector('.fr').getBoundingClientRect(), n = document.querySelector('g.note.on'); if (!n) return null; const h = n.querySelector('.notehead'), b = h.getBoundingClientRect(), s = __stand.parsed().events.filter(e => !e.rest && e.q <= __stand.s.q + 1e-6).pop(), next = __stand.parsed().events.find(e => e.q > s.q), left = next ? next.q - __stand.s.q : 9
      return { left, since: __stand.s.q - s.q, right: s.ids.includes(n.id), in: f.left < b.left && f.right > b.right && f.top < b.top && f.bottom > b.bottom, clear: [...n.querySelectorAll('g.accid, g.dots ellipse')].map(e => e.getBoundingClientRect()).filter(r => r.width).every(r => r.left > f.left + 2.5 && r.right < f.right - 2.5), dot: !!n.querySelector('g.dots ellipse'), col: getComputedStyle(h).color, pen: getComputedStyle(document.querySelector('.stand')).color, many: document.querySelectorAll('g.note.on').length } })()"""
    g.evaluate("__stand.play(8)")
    a.wait('__stand.s.where&&__stand.s.where.state=="play"')
    seen = []
    t = time.time()
    while time.time() - t < 8:
        r = g.evaluate(look)
        r and seen.append(r)
        time.sleep(0.02)
    a.shot("cursor")
    still = [r for r in seen if r["left"] > 0.12 and r["since"] > 0.08]
    print(f"   {len(still)} looks, {seen[0]['col']}")
    assert len(still) > 25 and all(
        r["in"] and r["right"] and r["clear"] and r["col"] != r["pen"] for r in still
    ), [r for r in still if not (r["in"] and r["right"] and r["clear"])][:3]
    assert any(r["dot"] for r in still)  # the edge of the frame hid it
    # The other way: the whole bar that sounds, with the note inside
    g.evaluate("__stand.pause()")
    option(g, "view")
    g.click('dialog >> text="Compás entero"')
    a.shot("cursor-choice")
    g.keyboard.press("Escape")
    time.sleep(0.4)
    g.evaluate("__stand.play(8)")
    a.wait('__stand.s.where&&__stand.s.where.state=="play"')
    seen, t = [], time.time()
    while time.time() - t < 6:
        r = g.evaluate("""(() => { const f = document.querySelector('.br').getBoundingClientRect(), n = document.querySelector('g.note.on'); if (!n) return null; const m = n.closest('g.measure').querySelector('g.staff>path').getBoundingClientRect(), b = n.querySelector('.notehead').getBoundingClientRect(), s = __stand.parsed().events.filter(e => !e.rest && e.q <= __stand.s.q + 1e-6).pop(), next = __stand.parsed().events.find(e => e.q > s.q)
          return { q: __stand.s.q, left: next ? next.q - __stand.s.q : 9, since: __stand.s.q - s.q, in: f.left < b.left && f.right > b.right, bar: Math.abs(f.left - m.left) < 2 && Math.abs(f.right - m.right) < 2, frame: getComputedStyle(document.querySelector('.fr')).display, shown: (() => { let e = document.querySelector('.br'), o = 1; for (; e; e = e.parentElement) o *= +getComputedStyle(e).opacity; return o })() } })()""")
        r and seen.append(r)
        time.sleep(0.02)
    a.shot("cursor-bar")
    still = [r for r in seen if r["left"] > 0.12 and r["since"] > 0.08]
    assert len(still) > 20 and all(
        r["in"] and r["bar"] and r["shown"] == 1 and r["frame"] == "none" for r in still
    ), [r for r in still if not (r["in"] and r["bar"])][:3]
    g.evaluate("__stand.pause()")
    time.sleep(0.3)
    assert g.locator("g.note.on").count() == 0


def solo(a):
    "the guide is silent, and not even made, until one button asks for it, also while the music sounds and at other speeds, on every size"
    g = a.g
    a.flute()
    a.enter()
    a.open("Greensleeves")
    assert not chip(g, "guide") and not g.evaluate("__stand.e.hasSolo")
    option(g, "click")
    for w, h in (
        (360, 640),
        (390, 844),
        (667, 375),
        (844, 390),
        (820, 1180),
        (1180, 820),
    ):
        g.set_viewport_size({"width": w, "height": h})
        time.sleep(0.5)
        a.shot(f"solo{w}")
        r = g.evaluate(
            "(() => { const R = s => [...document.querySelectorAll(s)].map(e => e.getBoundingClientRect()).filter(r => r.width), b = R('.chips button')[0]; return { big: b.height >= 40 && b.width >= 80, inside: b.left >= 0 && b.right <= innerWidth && b.top > 0 && b.bottom <= innerHeight, hit: R('.ctl button,.top button,.said').some(r => r.left < b.right && r.right > b.left && r.top < b.bottom && r.bottom > b.top) } })()"
        )
        assert r["big"] and r["inside"] and not r["hit"], (w, h, r)
    g.click(".chips .click")
    assert not chip(g, "click")
    playing = lambda: a.wait('__stand.s.where&&__stand.s.where.state=="play"')
    level = lambda: g.evaluate(LEVEL)

    def ask():
        t = time.time()
        option(g, "guide")
        g.wait_for_selector(".mk")
        assert a.st()["phase"] == "ready"
        a.shot("solo-making")
        a.wait('!document.querySelector(".mk")')
        took = time.time() - t
        playing()
        assert g.evaluate("__stand.e.hasSolo")
        time.sleep(1)
        return took  # the music waits, and goes on

    g.evaluate("__stand.play(9)")
    playing()
    off = level()
    took = ask()
    on = level()
    assert a.st()["phase"] == "playing" and chip(g, "guide")
    option(g, "guide")
    time.sleep(0.4)
    out = level()
    a.shot("solo-off")
    option(g, "guide")
    time.sleep(0.4)
    again = level()
    print(
        f"   ready in {took:.1f} s; without, with, without, with:",
        [round(x, 3) for x in (off, on, out, again)],
    )
    assert max(off, out) < 0.001 and min(on, again) > 0.03
    g.evaluate("__stand.pause()")
    g.go_back()
    g.wait_for_selector(".pc")
    g.click(".acts .main")
    a.ready()
    assert not chip(g, "guide")
    g.evaluate("__stand.setRate(.8)")
    g.evaluate("__stand.play(9)")
    playing()
    off = level()
    took = ask()
    time.sleep(0.4)
    on = level()
    print(f"   at 80 %, ready in {took:.1f} s:", [round(x, 3) for x in (off, on)])
    assert off < 0.001 and on > 0.03 and a.st()["phase"] == "playing"
    g.evaluate("__stand.pause()")
    option(g, "guide")
    option(g, "mix")
    g.click('dialog >> text="Que suene"')
    g.keyboard.press("Escape")
    assert chip(g, "guide")


def phrasing(a):
    "the guide phrases as the score says: with and without its vibrato, and as before; a volume for everything; and in the page of a piece, for which instrument it is, and how far that is from its original"
    g = a.g
    away = "https://tutti-academy.github.io/tutti-recorder/"
    a.flute()
    a.flute(away, site=FLUTE.parent.parent / "tutti-recorder/site")
    a.flute(
        away.replace("recorder", "melodica"),
        site=FLUTE.parent.parent / "tutti-melodica/site",
    )
    a.enter()
    assert "con Aurelia" in g.inner_text(".w")
    a.open("Dos voces enamoradas", False)
    low = lambda: g.evaluate("Math.min(...__stand.parsed().notes.map(n => n[2]))")
    who = g.locator(".body .w")
    assert (
        who.inner_text().startswith(
            "Obra para flauta travesera, de la biblioteca de Aurelia"
        )
        and not who.locator("small").count()
    )
    a.shot("phrasing-page")
    g.click(".acts .main")
    a.ready()
    assert low() == 62
    # What sounds, in short: its strength in each fifth of a second
    HEARD = """(() => { const x = __stand.e.solo.getChannelData(0), n = __stand.e.ctx.sampleRate / 5 | 0, l = [];
      for (let i = 0; i + n < x.length; i += n) { let s = 0; for (let k = i; k < i + n; k++) s += x[k] * x[k]; l.push(Math.sqrt(s / n)) } return l })()"""
    apart = lambda x, y: sum(abs(p - q) for p, q in zip(x, y)) / sum(x)
    t = time.time()
    option(g, "guide")
    a.wait("__stand.e.hasSolo")
    print(f"   ready in {time.time() - t:.1f} s")
    new = g.evaluate(HEARD)
    assert max(new) > 0.05
    a.wait('!document.querySelector(".mk")')

    def switch(name):
        g.evaluate("window.__was = __stand.e.solo")
        option(g, "mix")
        g.click(f'dialog [role=switch]:has-text("{name}")')
        a.wait("__stand.e.solo !== __was")
        a.shot("phrasing-volumes")
        g.keyboard.press("Escape")
        a.wait('!document.querySelector(".mk")')
        return g.evaluate(HEARD)

    still, old = switch("Vibrato"), switch("Frasear")
    print(
        "   how different: without vibrato, as before:",
        apart(new, still),
        apart(new, old),
    )
    assert 0.001 < apart(new, still) < apart(new, old)
    switch("Frasear")
    assert apart(still, g.evaluate(HEARD)) < 1e-6, "it always sounds alike"
    # At another speed what sounds is the one that was made last
    g.evaluate("__stand.setRate(.7)")
    g.evaluate("__stand.play(0)")
    a.wait('__stand.s.where&&__stand.s.where.state=="play"')
    assert g.evaluate(LEVEL) > 0.02
    g.evaluate("__stand.pause()")
    # Everything has a volume of its own, that reaches what is heard
    option(g, "mix")
    g.locator('dialog input[aria-label="Volumen general"]').fill("20")
    time.sleep(0.6)
    assert any(x.get("volAll") == 0.2 for x in a.db("kv"))
    g.locator('dialog input[aria-label="Volumen general"]').fill("100")
    g.keyboard.press("Escape")
    g.go_back()
    # With another instrument it goes beyond, and the page stays where it was written
    who.click()
    fits(a, "phrasing-who")
    g.click("dialog button:has-text('Bruno')")
    a.wait("document.querySelector('.body .w small')")
    says = who.inner_text()
    print("  ", says.replace("\n", " | "))
    assert says.startswith("Obra para flauta travesera")
    assert "con Bruno" in says and "imposibles" in says
    a.shot("phrasing-bruno")
    g.click(".acts .main")
    a.ready()
    assert (
        low() == 62
        and g.evaluate("Math.min(...__stand.info().solo.map(n => n[2]))") == 74
    )
    # In the library, what cannot be played is left out, and it says how much and for whom
    g.goto(URL)
    g.click("nav >> text=Biblioteca")
    g.wait_for_selector(".w")
    assert "con Bruno" in g.inner_text(".w")
    g.click(".two button >> nth=1")
    g.wait_for_selector(".sum b")
    n = lambda: int(g.inner_text(".sum b"))
    few = n()
    assert few > 100 and not g.locator(".theirs").count()
    fits(a, "phrasing-library")
    others = lambda: (
        g.click("text=Obras para otros instrumentos"),
        fits(a, "phrasing-instruments"),
        a.wait("document.querySelectorAll('dialog [role=switch]').length==2"),
        g.click("dialog [role=switch]:has-text('Flauta travesera')"),
        g.keyboard.press("Escape"),
        g.wait_for_selector("dialog", state="detached"),
    )
    others()
    g.wait_for_selector(".it .theirs img")
    print("   for a recorder, and with those for others:", few, n())
    assert n() > few + 50 and not g.locator(".tx .never").count()
    fits(a, "phrasing-others")
    others()
    a.wait("!document.querySelector('.it .theirs')")
    assert n() == few
    # By its name everything is found, and says so
    g.fill("input[type=search]", "Dos voces enamoradas")
    g.wait_for_selector(".tx .never")
    a.shot("phrasing-found")


def listening(a):
    "only listening: the guide and the band at their speed, the page moving, and nothing written down; and of what sounds to the end, the player says whether they played it"
    g = a.g
    a.enter()
    a.open("Bailemos la capuchina", stand=False)
    fits(a, "listening-page")
    g.click("text=Escucharla entera")
    a.wait('window.__stand&&__stand.s.where&&__stand.s.where.state=="play"', 60)
    s = a.st()
    assert (s["rate"], s["loop"]) == (1, None) and s["q"] < 4, s
    assert g.evaluate("__stand.e.hasSolo") and "Estás escuchando" in g.inner_text(
        ".live"
    )
    a.wait("__stand.s.q>8")  # it begins with four bars of rest
    assert g.evaluate(LEVEL) > 0.01, "the guide does not sound"
    a.shot("listening-1")
    # It stops, goes on, and at the end it offers the turn
    g.keyboard.press("Space")
    g.wait_for_selector(".ctl >> text=Ahora la toco yo")
    fits(a, "listening-stopped")
    g.evaluate("__stand.play(__stand.info().end - 5)")
    g.wait_for_selector("text=¿La tocas tú ahora?", timeout=20000)
    fits(a, "listening-end")
    assert not a.db("sessions") and not any(x["plays"] for x in a.db("states"))
    # Their turn: everything as it was, without the guide
    g.click("text=Ahora la toco yo")
    g.wait_for_selector(".ctl .go")
    assert not chip(g, "guide")
    # And again from here, coming back to the speed that was chosen
    g.evaluate("__stand.setRate(1.3)")
    option(g, "hark")
    a.wait('__stand.s.where&&__stand.s.where.state=="play"')
    assert a.st()["rate"] == 1
    g.keyboard.press("Space")
    g.click("text=Ahora la toco yo")
    assert a.st()["rate"] == 1.3
    a.shot("listening-stand")

    def whole():
        g.evaluate("__stand.play(0)")
        g.wait_for_selector(".res", timeout=60000)

    whole()
    fits(a, "listening-asked")
    assert a.db("sessions")[0]["unsure"]
    g.click(".res >> text=Solo estaba escuchando")
    g.wait_for_selector(".res", state="detached")
    time.sleep(0.3)
    assert not a.db("sessions")
    # Without an answer it waits in the diary, and counts for nothing
    whole()
    g.click(".res >> text=Salir")
    g.wait_for_selector(".pc h1")
    st = lambda: next(x for x in a.db("states") if x["piece"] == "capucine")
    assert a.db("sessions")[0]["unsure"] and not st()["completed"]
    fits(a, "listening-unsure")
    g.goto(URL)
    g.click("nav >> text=Progreso")
    g.click("text=Historial")
    g.click(".sr:has-text('sin confirmar')")
    fits(a, "listening-diary")
    g.click("dialog [role=switch]:has-text('Sí que la he tocado')")
    g.click("dialog >> text=Guardar")
    g.wait_for_selector("dialog", state="detached")
    assert not a.db("sessions")[0].get("unsure") and st()["completed"] == 1


def narrow(a):
    "on every size of phone, all that can be done before playing is within the screen; and from the mode that follows the player one sees how to come back"
    g = a.g
    a.flute()
    a.c.add_init_script("addEventListener('DOMContentLoaded', () => { " + MIC + " })")
    a.enter()
    outside = """[...document.querySelectorAll('.solo button, footer button')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.left < 0 || r.right > innerWidth) }).map(e => e.innerText || e.ariaLabel)"""
    sizes = ((390, 780), (360, 640), (780, 360), (820, 1180))
    for title in ("Dos voces enamoradas", "Greensleeves", "Mazurca"):
        a.open(title, False)
        g.click(".acts .main")
        a.ready()
        for led in (False, True):
            if led:
                option(g, "follow")
                g.wait_for_selector(".chips .follow")
                assert not g.locator(".sp1").count()
            for w, h in sizes:
                g.set_viewport_size({"width": w, "height": h})
                time.sleep(0.4)
                a.shot(f"narrow-{title[:4]}-{int(led)}-{w}")
                assert not g.evaluate(outside), (title, led, w, g.evaluate(outside))
        g.click(".chips .follow")
        g.wait_for_selector(".sp1")
        g.goto(URL)
        g.click("nav >> text=Biblioteca")


def versions(a):
    "a work with several versions says which one is open, and leads to the others; one that is only a part of a work says so, also in the list"
    a.enter()
    g = a.g
    g.set_viewport_size({"width": 390, "height": 780})
    a.open("Canon en Re", stand=False)
    g.wait_for_selector(".fx .versions")
    time.sleep(0.8)  # the page is still coming in
    says = g.locator(".fx .g button")
    assert says.count() >= 7 and min(says.nth(k).bounding_box()["height"] for k in range(says.count())) >= 40
    assert g.evaluate("document.documentElement.scrollWidth <= innerWidth")
    a.shot("versions-page")
    for x in says.all():  # each one says what it is, and only one at a time
        x.click()
        assert len(g.inner_text(".fx .say")) > 10 and g.locator(".fx .say").count() == 1
    a.shot("versions-canon")
    b = g.locator(".say button")
    assert b.count() == 1 and "Versión fácil" in b.inner_text() and b.bounding_box()["height"] >= 40
    b.click()
    g.wait_for_selector("h1:has-text('Canon, versión fácil')")
    g.click(".fx .versions")
    assert "Canon en Re" in g.inner_text(".say")
    g.click("[aria-label=Volver]")
    g.wait_for_selector("h1:has-text('Canon en Re')")
    g.click("[aria-label=Volver]")
    a.open("Largo del Nuevo Mundo", stand=False)
    g.click(".fx .versions")
    assert "solo una parte de la obra" in g.inner_text(".say") and not g.locator(".say button").count()
    a.shot("versions-largo")
    for name in ("La obra", "Tu avance", "Practicar"):
        g.click(f".pc .seg >> text={name}")
        a.shot("versions-" + name.lower().replace(" ", "-"))
    g.click("[aria-label=Volver]")
    g.wait_for_selector("[data-id=largo-nuevo-mundo] .kind")
    a.shot("versions-list")


def options(a):
    "all that the stand can do is in one panel, each thing with its name; what is on is seen on the score and goes away with a touch; also while the music sounds"
    g = a.g
    a.flute()
    a.enter()
    a.open("Greensleeves")
    assert g.locator(".top button").count() == 1 and g.locator(".ctl button").count() == 4
    assert not g.locator(".chips").count()
    for w, h in ((320, 640), (390, 780), (780, 360), (820, 1180), (1280, 800)):
        g.set_viewport_size({"width": w, "height": h})
        time.sleep(0.5)
        g.click(".mn1")
        time.sleep(0.3)
        fits(a, f"options-{w}")
        if w == 390:
            assert g.evaluate("(d => d.scrollHeight <= d.clientHeight + 1)(document.querySelector('dialog'))"), "all of it is seen at once"
        g.keyboard.press("Escape")
        g.wait_for_selector("dialog", state="detached")
    g.set_viewport_size({"width": 390, "height": 780})
    # Each door leads somewhere, and nothing is lost on the way
    for id, says in (
        ("mix", "Volúmenes"),
        ("view", "Partitura"),
        ("print", "PDF"),
        ("speaker", "altavoz"),
        ("ear", "Escucharme"),
        ("loop", "Repetir"),
        ("help", "Qué hace"),
    ):
        option(g, id)
        time.sleep(0.3)
        assert says.lower() in g.inner_text("dialog").lower(), (id, g.inner_text("dialog")[:80])
        g.keyboard.press("Escape")
        g.wait_for_selector("dialog", state="detached")
    # What is on is seen
    option(g, "click")
    option(g, "loop")
    g.click(".seg button:has-text('2')")
    g.keyboard.press("Escape")
    g.wait_for_selector("dialog", state="detached")
    assert chip(g, "click") and chip(g, "loop")
    a.shot("options-on")
    # While it sounds: the panel opens, the music goes on, and a touch on what is on puts it off without stopping
    g.click(".go")
    a.wait('__stand.s.where&&__stand.s.where.state=="play"')
    assert chip(g, "click") and not chip(g, "loop")
    g.click('.live [aria-label="Opciones"]')
    time.sleep(0.4)
    a.shot("options-playing")
    assert not g.locator("dialog .follow, dialog .pencil").count()
    g.click("dialog .click")
    g.keyboard.press("Escape")
    g.wait_for_selector("dialog", state="detached")
    assert not chip(g, "click")
    option(g, "click")
    g.click(".chips .click")
    assert not chip(g, "click") and a.st()["phase"] == "playing"
    g.evaluate("__stand.pause()")


def duet(a):
    "two flutes: one voice is for the player and the other one sounds; they can be swapped, and the choice is remembered"
    g = a.g
    a.flute()
    a.enter()
    a.open("Mazurca", False)
    g.wait_for_selector("text=elige qué voz")
    a.shot("duet-page")
    g.click(".acts .main")
    a.ready()
    other = LEVEL.replace("soloGain", "bandGain")
    first = lambda: g.evaluate("__stand.info().solo.slice(0, 40).map(n => n[2])")

    def level(js):
        g.evaluate("__stand.play(3)")
        a.wait('__stand.s.where&&__stand.s.where.state=="play"')
        v = g.evaluate(js)
        g.evaluate("__stand.pause()")
        time.sleep(0.3)
        return v

    one, v = first(), [level(other), level(LEVEL)]
    a.shot("duet1")
    assert not chip(g, "voice")
    option(g, "voice")
    a.wait("__stand.info().solo[2][2]!=" + str(one[2]))
    a.ready()
    two = first()
    v += [level(other)]
    a.shot("duet2")
    assert chip(g, "voice") and one != two
    option(g, "guide")
    a.wait("__stand.e.hasSolo")
    v += [level(LEVEL)]
    print(
        "   the other voice, mine, the other after swapping, mine when asked for:",
        [round(x, 3) for x in v],
    )
    assert min(v[0], v[2], v[3]) > 0.03 and v[1] < 0.001
    g.evaluate("__stand.setRate(.7)")
    assert level(other) > 0.03
    g.go_back()
    g.wait_for_selector(".pc")
    g.click(".acts .main")
    a.ready()
    assert chip(g, "voice") and first() == two


def work(a):
    "a work in several movements is one entry; played whole, each movement starts by itself after the one before, and the last one closes it"
    g = a.g
    a.flute()
    a.enter()
    g.fill("input[type=search]", "spirituoso")
    a.wait('document.querySelectorAll(".it b").length==3')
    assert {"Fantasía n.º 6", "Fantasía n.º 8"} < set(
        g.locator(".it b").all_text_contents()
    )
    g.fill("input[type=search]", "")
    a.open("Fantasía n.º 6", False)
    g.wait_for_selector(".mv")
    time.sleep(0.5)
    a.shot("work")
    assert g.locator(".mv").count() == 3
    on = lambda i: a.wait(
        f'window.__stand&&__stand.info()&&__stand.info().id=="btmusicbooks:telemann-fantasia-6-{i}"&&__stand.s.phase=="playing"',
        40,
    )
    g.click(".all")
    a.ready()
    assert a.st()["phase"] == "ready" and g.inner_text(".ttl p") == "Dolce"
    g.evaluate("__stand.setRate(1.3)")
    g.click(".go")
    a.wait('__stand.s.where&&__stand.s.where.state=="play"&&__stand.s.q>1')
    g.evaluate(
        "(() => { const m = __stand.e.where; const e = __stand.e; e.where = function () { const w = m.call(this); return w.state === 'play' ? { ...w, state: 'done', media: __stand.sec(__stand.parsed().end) } : w } })()"
    )
    g.wait_for_selector(".nxt")
    time.sleep(0.5)
    a.shot("work-next")
    assert "Allegro" in g.inner_text(".nxt")
    g.evaluate("delete __stand.e.where")
    on(2)
    time.sleep(3)
    g.evaluate("__stand.pause()")
    assert a.st()["phase"] == "ready"
    g.go_back()
    g.wait_for_selector(".mv")
    time.sleep(0.4)
    # Nobody has said that the first one was played, and it is asked here
    assert not g.locator(".n.ok").count()
    fits(a, "work-asked")
    g.click("text=Sí que la he tocado")
    g.wait_for_selector(".n.ok")
    assert "1 de 3" in g.inner_text("h2") and g.locator(".n.ok").count() == 1
    g.click(".mv >> nth=2")
    g.wait_for_selector(".fx")
    g.click(".acts .main")
    a.ready()
    g.go_back()
    g.wait_for_selector(".fx")
    g.go_back()
    g.wait_for_selector(".mv")
    g.click('[aria-label="Añadir a favoritas"]')
    time.sleep(0.3)
    g.go_back()
    g.wait_for_selector(".it,.c")
    assert [s["piece"] for s in a.db("sessions") if s["completed"]] == [
        "btmusicbooks:telemann-fantasia-6-1"
    ]


def taste(a):
    "a sample of the piece on its page, that stops when leaving"
    g = a.g
    g.add_init_script(
        "const P = HTMLMediaElement.prototype, o = P.play; P.play = function () { window.__snd = this; return o.call(this) }"
    )
    a.enter()
    a.open("Greensleeves", False)
    b = g.locator(".acts button >> nth=2")
    assert b.inner_text() == "Oír una muestra"
    b.click()
    a.wait("window.__snd&&__snd.currentTime>.5")
    assert (
        b.inner_text() == "Parar la muestra" and 15 < g.evaluate("__snd.duration") < 24
    )
    a.shot("taste")
    b.click()
    assert g.evaluate("__snd.paused") and b.inner_text() == "Oír una muestra"
    b.click()
    a.wait("__snd.currentTime>.3")
    g.click(".acts .main")
    a.ready()
    assert g.evaluate("__snd.paused")


NAMES = {
    x.get("title")
    for f in (CONTENT / "index.json", CONTENT / "es.json")
    if f.is_file()
    for d in [json.loads(f.read_text("utf-8"))]
    for x in (d["pieces"] if "pieces" in d else d.values())
}
SPANISH = r"[¿¡ñ«»]|\b(el|los|las|un|una|del|para|con|que|por|sin|voz|nota|notas|tocar|pieza|piezas|nivel|flauta|cuerdas?|banda|popular|tradicional|cada|todo|todas|mano|de)\b|[a-z](ción|dad)\b"
FINE = [
    "Español",
    "Language · Idioma",
    "Bodin de",
    "La Barre",
    "Barre, Michel",
    "Encina",
    "Rouget de",
    "Zequinha de",
] + [
    x
    for f in (CONTENT, FLUTE)
    if (f / "index.json").is_file()
    for p in json.loads((f / "index.json").read_text("utf-8"))["pieces"]
    for x in (p.get("title", ""), p.get("subtitle", ""))
    if len(x) > 8
]


def leftovers(a, where, left):
    time.sleep(0.4)
    a.shot("en-" + where)
    T = a.g.evaluate(
        """re => { const r = new RegExp(re, 'iu'), out = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); while (w.nextNode()) { const e = w.currentNode.parentElement; if (!e.closest('script,style,.score')) out.push(w.currentNode.textContent.trim()) }
      for (const e of document.querySelectorAll('[aria-label],[placeholder],[title]')) for (const k of ['aria-label', 'placeholder', 'title']) e.getAttribute(k) && out.push(e.getAttribute(k)); return [...new Set(out)].filter(x => r.test(x)) }""",
        SPANISH,
    )
    for x in T:
        if not any(f in x for f in FINE):
            left.setdefault(x, where)


def start(a):
    a.g.goto(URL)
    a.g.click(".about .btn")
    a.g.click(".hello footer >> text=I prefer to fill in a form")
    a.g.fill("input[type=text]", "Ana")
    a.g.click("text=Start")
    a.g.wait_for_selector(".meet" if a.lent else ".hero")


def further(a):
    "from the page of a work one can read about it and hear others play it, outside the app; never in the mode for children"
    g = a.g
    a.flute()
    a.enter()
    links = lambda: g.evaluate(
        "[...document.querySelectorAll('.fu a')].map(x => [decodeURIComponent(x.href), x.rel, x.target, x.getBoundingClientRect().height, x.innerText])"
    )
    a.open("Para Elisa", stand=False)
    g.click(".pc .seg >> text=La obra")
    g.wait_for_selector(".fu a")
    l = links()
    assert len(l) == 2 and l[0][0] == "https://es.wikipedia.org/wiki/Para_Elisa", l
    assert "Für+Elise" in l[1][0] and l[1][0].endswith("+flute"), l
    assert g.evaluate(
        "[...document.querySelectorAll('.fu img')].every(x => x.complete && x.naturalWidth)"
    ), "a logo that is not seen"
    assert all("noreferrer" in x[1] and x[2] == "_blank" and x[3] >= 40 for x in l), l
    g.locator(".fu").scroll_into_view_if_needed()
    a.shot("further")
    g.set_viewport_size({"width": 390, "height": 800})
    g.locator(".fu").scroll_into_view_if_needed()
    assert g.evaluate("document.documentElement.scrollWidth") <= 390
    a.shot("further-phone")
    g.evaluate("history.back()")
    a.open("Londonderry Air", stand=False)
    g.click(".pc .seg >> text=La obra")
    g.wait_for_selector(".fu a")
    assert "en.wikipedia" in links()[0][0] and "en inglés" in links()[0][4], links()
    kid = App(PLAYWRIGHT, locale="es-ES")
    kid.enter(kids=True)
    kid.g.locator(".k").first.click()
    kid.g.wait_for_selector(".pc h1")
    assert not kid.g.locator(".fu").count()
    kid.b.close()


def english(a):
    "a browser in German gets the app in English, with no Spanish left anywhere; Spanish can be chosen and is remembered"
    g = a.g
    left = {}
    see = lambda w: leftovers(a, w, left)
    a.flute()
    g.goto(URL)
    g.wait_for_selector(".about")
    see("start")
    assert g.evaluate("document.documentElement.lang") == "en"
    start(a)
    see("meet")
    g.click("text=30 min")
    g.wait_for_selector(".plan")
    for i in range(g.locator(".plan .it").count()):
        g.locator(".plan .it").nth(i).click()
        see(f"class{i}")
    for i in range(8):
        g.click(".te .who")
        see(f"tip{i}")
    g.click(".doors .btn >> nth=1")
    see("alone")
    g.keyboard.press("Escape")
    time.sleep(0.3)
    for x in (
        "How long I have today",
        "The days I can",
        "Where the course goes",
        "Your level",
    ):
        g.click(".doors .btn >> nth=0")
        see("talk")
        g.click(f"dialog >> text={x}")
        see(x)
        g.keyboard.press("Escape")
        time.sleep(0.3)
    g.click("text=Leave the class")
    see("hall")
    g.click(".office >> text=Leave a class")
    see("desk")
    g.click(".desk .one")
    see("sure")
    g.click("text=Yes, take me off the list")
    g.click("nav >> text=Library")
    g.wait_for_selector(".hero")
    see("home")
    g.click(".two button >> nth=1")
    see("all")
    for i in range(g.locator(".chips .chip").count()):
        g.locator(".chips .chip").nth(i).click()
        see(f"sort{i}")
    g.click(".two button >> nth=2")
    for i in range(5):
        g.locator(".stages button").nth(i).click()
        see(f"exercises{i}")
    g.locator(".do").nth(0).click()
    g.wait_for_selector(".sheet svg")
    for i in range(5):
        g.locator(".fam button").nth(i).click()
        see(f"bench{i}")
    g.click(".bench [aria-label=Back]")
    g.click(".two button >> nth=1")
    g.fill("input[type=search]", "für elise")
    assert g.locator(".it").count() == 1
    g.fill("input[type=search]", "")
    g.set_viewport_size({"width": 390, "height": 844})
    g.click('[aria-label^="Filters"]')
    see("filters")
    g.keyboard.press("Escape")
    g.set_viewport_size({"width": 1180, "height": 820})
    g.click(".two button >> nth=0")
    a.open("Happy Birthday")
    g.evaluate("__stand.setRate(1.3)")
    g.click(".go")
    a.wait('document.querySelector(".res")', 60)
    see("result")
    g.click(".res .quiet >> nth=-1")
    g.wait_for_selector(".pc")
    g.click("[aria-label=Back]")
    g.wait_for_selector("nav")
    for n in ("Progress", "Tuner", "Settings"):
        g.click(f"nav >> text={n}")
        see(n)
        for i in range(1, 3) if n == "Progress" else ():
            g.click(f".seg.top button >> nth={i}")
            see(f"{n}{i}")
    g.click("nav >> text=Library")
    g.click('[aria-label="Add my own"]')
    see("own")
    g.go_back()
    g.wait_for_selector("nav")
    g.click("nav >> text=Settings")
    g.click('.chip:has-text("Español")')
    g.wait_for_selector("nav >> text=Biblioteca")
    time.sleep(0.6)
    g.reload()
    g.wait_for_selector(".hero")
    assert (
        "Biblioteca" in g.inner_text("nav")
        and g.evaluate("document.documentElement.lang") == "es"
    )
    a.open("Las mañanitas", False)
    assert not left, left


def panels(a):
    "no Spanish left in the page of a piece nor in any panel of the stand"
    g = a.g
    left = {}
    a.flute()
    start(a)
    a.alone()
    a.open("Fantasia No. 6", False)
    leftovers(a, "work", left)
    g.goto(URL)
    g.wait_for_selector(".hero")
    for name in ("Greensleeves", "Andantino lamentoso", "Flute for Hugo"):
        k = name[:5]
        a.open(name, False)
        leftovers(a, "piece-" + k, left)
        g.click(".acts .main")
        a.ready()
        leftovers(a, "stand-" + k, left)
        for bar in (".top", ".ctl"):
            for i, b in enumerate(g.locator(bar + " button:visible").element_handles()):
                if (
                    not b.is_visible()
                    or not b.is_enabled()
                    or b.get_attribute("aria-label") == "Back"
                    or "go" in (b.get_attribute("class") or "").split()
                ):
                    continue
                b.click()
                time.sleep(0.2)
                e = g.locator("dialog .exp")
                e.count() and e.first.click()
                leftovers(a, f"{bar[1:]}{i}-{k}", left)
                if g.locator(".tray").count():
                    for n in range(g.locator(".tray .tools button").count()):
                        g.click(f".tray .tools button >> nth={n}")
                        leftovers(a, f"tray{n}-{k}", left)
                    g.click(".tray .ok")
                g.locator("dialog[open]").count() and g.keyboard.press("Escape")
                time.sleep(0.2)
        g.goto(URL)
        g.wait_for_selector(".hero")
    assert not left, left


MARKS = """(() => { const evs = __stand.parsed().events, R = e => e.getBoundingClientRect(), heads = [...document.querySelectorAll('.score .notehead')].map(R)
  return [...document.querySelectorAll('.jot .m')].map(g => { const q = +g.dataset.q, i = evs.findIndex(e => Math.abs(e.q - q) < .003), n = document.getElementById(evs[i].ids[0]), h = R(n.querySelector('.notehead') ?? n), m = R(g), l = [...n.closest('.sys').querySelector('g.staff').querySelectorAll(':scope>path')].map(R), k = (l[4].top - l[0].top) / 4, x = m.left + m.width / 2
    return { id: g.dataset.m, kind: [...g.classList].find(c => ['breath', 'finger', 'ring', 'sign', 'dynamic', 'look', 'text', 'star'].includes(c)), q, off: (x - h.left - h.width / 2) / k, below: (m.bottom - h.top) / k, high: (h.top - m.bottom) / k, hits: heads.filter(b => b.left < m.right && b.right > m.left && b.top < m.bottom - 1 && b.bottom > m.top + 1).length, color: getComputedStyle(g).color } }) })()"""


def head(a, i):
    "the middle of the i-th note"
    return a.g.evaluate(
        "i => { const e = __stand.parsed().events.filter(e => !e.rest)[i], b = document.getElementById(e.ids[0]).querySelector('.notehead').getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2, e.q] }",
        i,
    )


def paper(a):
    "a score on paper: as a PDF and to the printer, from its page and from the stand, with the marks and the names of the notes if they are wanted"
    g = a.g
    ASK = '[aria-label="Imprimir o guardar en PDF"], button:has-text("Imprimir o guardar en PDF")'

    def made():
        g.wait_for_selector(
            '.acts button:has-text("Guardar el PDF"):not([disabled])', timeout=20000
        )
        time.sleep(0.2)
        assert not g.locator("dialog [role=alert]").count()
        return g.locator(".pp img").count()

    def saved(name):
        with g.expect_download() as d:
            g.click("text=Guardar el PDF")
        b = Path(d.value.path()).read_bytes()
        assert d.value.suggested_filename == name, d.value.suggested_filename
        at = int(b.rsplit(b"startxref", 1)[1].split()[0])
        assert b.startswith(b"%PDF-1.4") and b[at : at + 4] == b"xref"
        # each object is where the table says
        rows = b[at:].split(b"\n")
        for i, r in enumerate(rows[3 : 2 + int(rows[1].split()[1])], 1):
            assert b[int(r[:10]) :].startswith(b"%d 0 obj" % i), (i, r)
        assert b"RGB" not in b, "black and white, for any printer"
        return b.count(b"/Type/Page/"), len(b)

    a.flute()
    a.enter()
    a.open("Vals del adiós", stand=False)
    # Where files cannot be shared the button is not there
    g.evaluate("navigator.canShare = undefined")
    g.click(ASK)
    n = made()
    assert not g.locator("text=Compartir el PDF").count()
    g.keyboard.press("Escape")
    g.wait_for_selector("dialog", state="detached")
    g.evaluate("""() => {
        navigator.canShare = () => true;
        navigator.share = async ({files: [f]}) => { window.sent = [f.name, f.type, f.size, navigator.userActivation.isActive]; };
    }""")
    g.click(ASK)
    n = made()
    name = "Vals del adiós - Frédéric Chopin.pdf"
    pages, size = saved(name)
    assert n > 1 and pages == n
    g.click("text=Compartir el PDF")
    a.wait("window.sent")
    assert g.evaluate("sent") == [name, "application/pdf", size, True]
    fits(a, "paper")
    g.click("dialog >> text=Grandes")
    time.sleep(0.1)
    more = made()
    assert more > n, (n, more)
    g.click("dialog >> text=Pequeñas")
    time.sleep(0.1)
    assert made() < more
    # to the printer: a page for each sheet, of its size, and nothing else
    g.evaluate("""() => {
        window.printed = [];
        const was = document.body.append.bind(document.body);
        document.body.append = (f) => { was(f); if (f.localName === 'iframe') f.contentWindow.print = () => printed.push([...f.contentDocument.images].map((i) => [i.naturalWidth > 0, i.getBoundingClientRect().height])) };
    }""")
    n = g.locator(".pp img").count()
    g.click("dialog >> text=Imprimirlo")
    g.wait_for_function("printed.length")
    l = g.evaluate("printed[0]")
    assert len(l) == n and all(ok and 1120 < h < 1123 for ok, h in l), l
    g.keyboard.press("Escape")
    time.sleep(0.4)
    g.click('.pc [aria-label="Volver"]')
    # From the stand, with what the player wrote; and the score that is open goes on being the same
    a.open("Greensleeves")
    option(g, "pencil")
    time.sleep(0.4)
    g.mouse.click(*head(a, 4)[:2])
    time.sleep(0.2)
    g.click('.tray [aria-label="Ojo"]')
    time.sleep(0.2)
    g.click(".tray .ok")
    time.sleep(0.3)
    ids = "__stand.parsed().events.map((e) => !!document.getElementById(e.ids[0])).every(Boolean)"
    assert g.evaluate(ids)
    option(g, "print")
    ink = "() => document.querySelectorAll('.proof .jot .m').length"
    assert made() == 1 and g.evaluate(ink) == 1, g.evaluate(ink)
    whole = saved("Greensleeves - Tradicional inglesa.pdf")[1]
    g.click("dialog >> text=Mis marcas")
    time.sleep(0.1)
    made()
    assert g.evaluate(ink) == 0
    bare = saved("Greensleeves - Tradicional inglesa.pdf")[1]
    assert bare < whole, (bare, whole)
    g.click("dialog >> text=Nombres de las notas")
    time.sleep(0.1)
    made()
    assert saved("Greensleeves - Tradicional inglesa.pdf")[1] > bare + 2000
    g.keyboard.press("Escape")
    time.sleep(0.4)
    assert g.evaluate(ids), "the stand lost its notes"
    assert not g.locator(".proof").count()


def marks(a):
    "writes on the score: marks stay on their notes when it is laid out again, are kept, undone, hidden, copied, and belong to one person"
    g = a.g
    put = lambda i: g.mouse.click(*head(a, i)[:2])
    tray = lambda n: g.click(f'.tray [aria-label="{n}"]')
    seen = lambda: {m["kind"]: m for m in g.evaluate(MARKS)}

    def kept(n, person=0):
        "how many marks are in the database"
        time.sleep(0.15)
        l = sorted(a.db("marks"), key=lambda s: s["profile"])
        return (
            len([m for m in l[person]["marks"] if "gone" not in m]) == n
            if l
            else n == 0
        )

    def placed(where):
        time.sleep(0.2)
        for k, m in seen().items():
            assert k == "breath" or abs(m["off"]) < 1, (where, m)
            assert k == "ring" or not m["hits"], (where, "written over a note", m)
            assert k in ("ring", "breath") or m["high"] > -0.1, (
                where,
                "it goes over its note",
                m,
            )

    a.flute()  # the fingerings come with the teacher
    a.enter()
    a.open("Greensleeves")
    put(4)
    time.sleep(0.6)
    assert not a.db("marks") and not g.locator(".jot").count(), (
        "outside the mode a tap writes nothing"
    )
    gap = "(() => { const s = document.querySelectorAll('.sys'); return s[1].getBoundingClientRect().top - s[0].getBoundingClientRect().bottom })()"
    was = g.evaluate(gap)
    option(g, "pencil")
    time.sleep(0.4)
    assert (
        g.locator(".tray").count() == 1
        and g.locator(".ctl").count() == 0
        and g.evaluate(gap) > was + 20
    )
    put(4)
    tray("Ojo")
    put(8)
    tray("Matiz")
    put(12)
    tray("p")
    tray("Alteración")
    put(6)
    tray("Gafas")
    put(10)
    f = g.evaluate(
        "__stand.parsed().events.filter(e => !e.rest).findIndex(e => __stand.parsed().notes.some(n => n[0] == e.q && [66, 78].includes(n[2])))"
    )
    tray("Digitación")
    put(f)
    tray("anular")
    tray("Texto")
    put(15)
    g.keyboard.type("más lento")
    g.keyboard.press("Enter")
    a.shot("marks1")
    s = seen()
    assert len(s) == 7 and abs(s["dynamic"]["q"] - head(a, 12)[2]) < 0.01, s
    assert s["breath"]["off"] > 0.5, "one breathes after the note"
    placed("as written")
    assert kept(7)
    # the arrows, undo and redo, and the keys
    tray("Llevar a la nota siguiente")
    assert abs(seen()["text"]["q"] - head(a, 16)[2]) < 0.01
    tray("Deshacer")
    assert abs(seen()["text"]["q"] - head(a, 15)[2]) < 0.01
    g.keyboard.press("Control+Shift+z")
    assert abs(seen()["text"]["q"] - head(a, 16)[2]) < 0.01
    g.keyboard.press("Delete")
    assert "text" not in seen() and kept(6)
    g.keyboard.press("Control+z")
    assert "text" in seen() and kept(7)
    # touching a mark takes it, whatever the tool
    b = g.locator(".jot .look").bounding_box()
    g.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
    tray("Violeta")
    assert len(seen()) == 7 and seen()["look"]["color"] != seen()["breath"]["color"]
    # Escape leaves the mode and not the stand
    g.keyboard.press("Escape")
    g.wait_for_selector(".ctl")
    placed("out of the mode")
    a.shot("marks2")
    # laid out again
    ids = {m["id"]: m["q"] for m in g.evaluate(MARKS)}
    for w, h in ((390, 844), (820, 1180), (1180, 820)):
        g.set_viewport_size({"width": w, "height": h})
        time.sleep(1.2)
        assert {m["id"]: m["q"] for m in g.evaluate(MARKS)} == ids
        placed(w)
        a.shot(f"marks-{w}")
    option(g, "view")
    g.fill('dialog [aria-label="Tamaño"]', "150")
    time.sleep(1.2)
    placed("bigger")
    # hidden, and seen again
    g.click('dialog >> text="Mis marcas"')
    time.sleep(0.5)
    assert not seen() and abs(g.evaluate(gap) - was) < 3, (g.evaluate(gap), was)
    g.click('dialog >> text="Mis marcas"')
    time.sleep(0.5)
    assert len(seen()) == 7
    g.fill('dialog [aria-label="Tamaño"]', "100")
    # all of them out, and back
    g.click("text=Borrar todas mis marcas")
    time.sleep(0.6)
    assert not seen() and kept(0)
    g.click(".toast >> text=Deshacer")
    time.sleep(0.5)
    assert len(seen()) == 7 and kept(7)
    # the pedal leaves the mode and plays, with the marks in sight
    option(g, "pencil")
    g.keyboard.press("PageDown")
    a.wait('__stand.s.where&&__stand.s.where.state=="play"')
    assert g.locator(".tray").count() == 0 and len(seen()) == 7
    g.evaluate("__stand.pause()")
    g.reload()
    g.wait_for_selector(".hero")
    a.open("Greensleeves")
    time.sleep(0.4)
    assert {m["id"]: m["q"] for m in g.evaluate(MARKS)} == ids
    placed("another day")
    # somebody else writes on a page of their own
    home = lambda: (
        g.goto(URL),
        g.wait_for_selector("nav"),
        g.click("nav >> text=Ajustes"),
    )
    home()
    with g.expect_download() as d:
        g.click("text=Guardar una copia de tu progreso")
    copy = json.loads(Path(d.value.path()).read_text(encoding="utf8"))
    assert copy["version"] == 1 and len(copy["marks"][0]["marks"]) == 7
    g.click("text=Otra persona")
    g.fill("dialog input[type=text]", "Zoe")
    g.click("dialog >> text=Empezar")
    a.alone()
    a.open("Greensleeves")
    assert not seen()
    option(g, "pencil")
    time.sleep(0.4)
    put(3)
    time.sleep(0.3)
    l = a.db("marks")
    one, two = l if len(l[0]["marks"]) > 1 else l[::-1]
    assert len(two["marks"]) == 1 and one["basis"] == two["basis"], (
        "a mark hangs from what sounds"
    )
    # a copy on another device; and on this one, it does not bring back what was deleted since
    home()
    a.g.locator("input[type=file]").set_input_files(
        {
            "name": "c.json",
            "mimeType": "application/json",
            "buffer": json.dumps(copy).encode(),
        }
    )
    g.wait_for_selector("dialog >> text=lo escrito en 1 partitura")
    g.click("dialog .main")
    g.wait_for_selector("text=Copia recuperada")
    assert sorted(len(s["marks"]) for s in a.db("marks")) == [1, 7]
    g.goto(URL.rstrip("/") + "/icons/icon-192.png")
    g.evaluate(
        "new Promise((ok, no) => { const r = indexedDB.deleteDatabase('backingtrainer'); r.onsuccess = ok; r.onerror = r.onblocked = no })"
    )
    a.errors.clear()  # a page without an icon
    a.enter("Nuevo")
    g.click("nav >> text=Ajustes")
    g.locator("input[type=file]").set_input_files(
        {
            "name": "c.json",
            "mimeType": "application/json",
            "buffer": json.dumps(copy).encode(),
        }
    )
    g.wait_for_selector("dialog >> text=lo escrito en 1 partitura")
    g.click("dialog .main")
    g.wait_for_selector("text=Copia recuperada")
    assert len(a.db("marks")[0]["marks"]) == 7
    # the score was corrected: a bar more at the start, and the note with the fingering is another
    g.evaluate(
        """new Promise(ok => { const r = indexedDB.open('backingtrainer'); r.onsuccess = () => { const o = r.result.transaction('marks', 'readwrite').objectStore('marks'), q = o.getAll(); q.onsuccess = () => { const s = q.result[0], f = s.marks.find(m => m.kind == 'finger'), old = x => x + 6
          s.basis = [[0, 60], [3, 62], ...s.basis.map(([q, m]) => [old(q), q == f.at.q ? m - 1 : m])]; for (const m of s.marks) m.at = { q: old(m.at.q), midi: m === f ? m.at.midi - 1 : m.at.midi }; o.put(s).onsuccess = () => { r.result.close(); ok() } } } })"""
    )
    g.click(".p:has-text('Ana')")
    time.sleep(0.5)
    g.goto(URL)
    g.wait_for_selector("nav")
    if g.locator(".meet").count():
        a.alone()
    a.open("Greensleeves")
    g.wait_for_selector("text=revisa una de tus marcas")
    assert {m["id"]: m["q"] for m in g.evaluate(MARKS)} == ids and g.locator(
        ".jot .check"
    ).count() == 1
    a.shot("marks3")
    # with fingers, on a phone: nothing too small, and scrolling or pinching leaves no marks
    g.set_viewport_size({"width": 360, "height": 740})
    time.sleep(1)
    option(g, "pencil")
    time.sleep(0.5)
    for n in ("Aire", "Digitación", "Ojo", "Alteración", "Matiz", "Gafas", "Texto"):
        g.click(f'.tray .tools [aria-label="{n}"]')
        r = g.evaluate(
            "[...document.querySelectorAll('.tray button,.tray input')].map(e => { const r = e.getBoundingClientRect(); return [e.ariaLabel || e.innerText, r.width, r.height, r.left, r.right] }).filter(r => r[1] < 40 || r[2] < 40 || r[3] < 0 || r[4] > innerWidth)"
        )
        assert not r, (n, r)
        a.shot("marks-tray-" + n)
    cdp = a.c.new_cdp_session(g)
    top = g.evaluate("document.querySelector('.view').scrollTop")

    def fingers(kind, *pts):
        cdp.send(
            "Input.dispatchTouchEvent",
            {
                "type": kind,
                "touchPoints": [
                    {"x": x, "y": y, "id": i} for i, (x, y) in enumerate(pts)
                ],
            },
        )

    tray("Gafas")
    fingers("touchStart", (200, 420))
    [(fingers("touchMove", (200, 420 - 25 * k)), time.sleep(0.02)) for k in range(1, 9)]
    fingers("touchEnd")
    time.sleep(0.6)
    assert g.evaluate("document.querySelector('.view').scrollTop") > top + 80, (
        "one finger must scroll"
    )
    fingers("touchStart", (150, 300))
    fingers("touchStart", (150, 300), (240, 300))
    [
        (fingers("touchMove", (150 - 5 * k, 300), (240 + 5 * k, 300)), time.sleep(0.03))
        for k in range(1, 9)
    ]
    fingers("touchEnd")
    time.sleep(1.2)
    assert len(g.evaluate(MARKS)) <= 7, "pinching has written something"
    fingers("touchStart", (180, 300))
    time.sleep(0.6)
    fingers("touchEnd")
    time.sleep(0.2)
    assert a.st()["loop"] is None and len(g.evaluate(MARKS)) <= 8, (
        "a slow finger writes one mark, or none"
    )
    placed("after pinching")
    g.go_back()
    g.wait_for_selector(".ctl")
    assert g.locator(".tray").count() == 0, (
        "the back button leaves the mode and not the stand"
    )


def pencils(a):
    "the children's pencil: three big tools, and what they write is there in the complete mode"
    g = a.g
    a.enter("Leo", True)
    a.open("Tres notas")
    g.set_viewport_size({"width": 390, "height": 844})
    time.sleep(1.2)
    g.click('.top [aria-label="Escribir en la partitura"]')
    time.sleep(0.5)
    for i, n in enumerate(("Aire", "¡Ojo!", "Estrella")):
        g.click(f".tray >> text={n}")
        g.mouse.click(*head(a, 2 * i + 1)[:2])
    time.sleep(0.2)
    a.shot("marks-kids")
    k = [m["kind"] for m in g.evaluate(MARKS)]
    assert sorted(k) == ["breath", "ring", "star"], k
    r = g.evaluate(
        "[...document.querySelectorAll('.tray button')].map(e => { const r = e.getBoundingClientRect(); return [e.innerText, r.width, r.height, r.left, r.right] }).filter(r => r[1] < 48 || r[2] < 48 || r[3] < 0 || r[4] > innerWidth)"
    )
    assert not r, r
    g.click(".tray >> text=Listo")
    g.goto(URL)
    g.wait_for_selector(".k")
    g.click("nav >> text=Ajustes")
    g.click('[role=switch]:has-text("Modo infantil")')
    a.alone()
    time.sleep(0.5)
    a.open("Tres notas")
    time.sleep(0.4)
    assert len(g.evaluate(MARKS)) == 3


def upgrade(a):
    "whoever comes from the first version of the database finds everything where it was, also what went to the library of the teacher"
    g = a.g
    a.flute()
    g.goto(URL.rstrip("/") + "/icons/icon-192.png")  # the same site, without the app
    g.evaluate(
        """new Promise((ok, no) => { const r = indexedDB.open('backingtrainer', 1); r.onerror = no
      r.onupgradeneeded = () => { const d = r.result; d.createObjectStore('kv'); d.createObjectStore('profiles', { keyPath: 'id' }); d.createObjectStore('states', { keyPath: 'key' }).createIndex('profile', 'profile')
        const s = d.createObjectStore('sessions', { keyPath: 'id', autoIncrement: true }); s.createIndex('profile', 'profile'); s.createIndex('at', 'at'); d.createObjectStore('pieces', { keyPath: 'id' }) }
      r.onsuccess = () => { const d = r.result, t = d.transaction(['kv', 'profiles', 'states', 'sessions'], 'readwrite'), o = n => t.objectStore(n)
        o('profiles').put({ id: 'p1', name: 'Eva', kids: false, level: 3, color: '#ff7a59', created: 1, instrument: 'Flute', transpose: 0, goal: 0 }); o('kv').put('p1', 'profile'); o('kv').put({ paper: 'kraft', look: 1 }, 'settings')
        o('states').put({ key: 'p1/greensleeves', profile: 'p1', piece: 'greensleeves', rate: 0.8, plays: 7, completed: 5, seconds: 900, last: 5, best: 0.9, clean: 0.8, stars: 3, fav: true, heat: { 4: 2 } })
        o('states').put({ key: 'p1/ave-maria', profile: 'p1', piece: 'ave-maria', rate: 0.7, plays: 2, completed: 1, seconds: 300, last: 6, best: 0.7, clean: 0, stars: 1, fav: false, heat: {} })
        o('sessions').add({ profile: 'p1', piece: 'ave-maria', title: 'Ave Maria', at: 2000, seconds: 60, rate: 0.7, from: 0, to: 8, completed: true, solo: false, loops: 0 })
        for (let i = 0; i < 5; i++) o('sessions').add({ profile: 'p1', piece: 'greensleeves', title: 'Greensleeves', at: 1000 + i, seconds: 60, rate: 0.8, from: 0, to: 8, completed: true, solo: false, loops: 0 })
        t.oncomplete = () => { d.close(); ok() }; t.onerror = no } })"""
    )
    a.errors.clear()  # a page without an icon
    g.goto(URL)
    assert "Eva" in g.inner_text(".te p")
    a.alone()
    a.open("Greensleeves")
    s = {x["piece"]: x for x in a.db("states")}
    hers = s["btmusicbooks:ave-maria"]
    assert (
        hers["key"] == "p1/btmusicbooks:ave-maria"
        and hers["rate"] == 0.7
        and "ave-maria" not in s
        and any(x["piece"] == "btmusicbooks:ave-maria" for x in a.db("sessions"))
    ), s
    s = s["greensleeves"]
    assert (
        a.db("profiles")[0]["name"] == "Eva"
        and s["plays"] == 7
        and s["fav"]
        and s["heat"] == {"4": 2}
    ), s
    assert len(a.db("sessions")) == 6 and a.st()["rate"] == 0.8
    assert "#cdad82" in g.get_attribute(".stand", "style"), "the settings too"
    assert g.evaluate(
        "new Promise(ok => { const r = indexedDB.open('backingtrainer'); r.onsuccess = () => { const v = [r.result.version, r.result.objectStoreNames.contains('marks')]; r.result.close(); ok(v) } })"
    ) == [3, True]
    option(g, "pencil")
    time.sleep(0.4)
    g.mouse.click(*head(a, 4)[:2])
    time.sleep(0.3)
    assert len(a.db("marks")[0]["marks"]) == 1


class Site:
    "lends the libraries of the test from another address, and writes down who asks for what"

    def __init__(s, folder, port):
        import http.server
        import threading

        s.folder, s.asked, s.down, s.url = (
            folder,
            [],
            False,
            f"http://127.0.0.1:{port}/",
        )

        class Handler(http.server.SimpleHTTPRequestHandler):
            def do_GET(h):
                s.asked.append((h.path, dict(h.headers)))
                if s.down:
                    h.close_connection = True
                    return h.connection.close()
                if h.path.startswith("/moving/"):
                    h.send_response(302)
                    h.send_header("Location", h.path.replace("moving", "good"))
                    return h.end_headers()
                super().do_GET()

            def end_headers(h):
                "mute" in h.path or h.send_header("Access-Control-Allow-Origin", "*")
                super().end_headers()

            def log_message(h, *_):
                pass

        class Server(http.server.ThreadingHTTPServer):
            allow_reuse_address = False  # Windows would let two runs share the port, and answer from either

        s.server = Server(
            ("127.0.0.1", port), lambda *x: Handler(*x, directory=str(folder))
        )
        threading.Thread(target=s.server.serve_forever, daemon=True).start()

    def since(s, n):
        return [x for x, _ in s.asked[n:]]


MEI = """<?xml version="1.0"?><mei xmlns="http://www.music-encoding.org/ns/mei"><music><body><mdiv><score><scoreDef><staffGrp><staffDef n="1" lines="5" clef.shape="G" clef.line="2"/></staffGrp></scoreDef><section><measure><staff n="1"><layer n="1"><note pname="c" oct="5" dur="1"/><symbol><svg xmlns="http://www.w3.org/2000/svg"><image href="x" onerror="window.__hit=1"/></svg></symbol></layer></staff></measure></section></score></mdiv></body></music></mei>"""


# Six thousand notes in a single bar: the engraver would be at it for more than a minute
ENDLESS = (
    '<?xml version="1.0"?><score-partwise version="3.1"><part-list><score-part id="P1"><part-name>x</part-name></score-part></part-list><part id="P1"><measure number="1"><attributes><divisions>4</divisions><time><beats>4</beats><beat-type>4</beat-type></time><clef><sign>G</sign><line>2</line></clef></attributes>'
    + "<note><pitch><step>C</step><octave>5</octave></pitch><duration>1</duration><type>16th</type></note>"
    * 6_000
    + "</measure></part></score-partwise>"
)


def shelves(folder):
    "a good library, made with the program that others use; and from it, a broken one and one that wishes us ill"
    import shutil
    import subprocess

    repo = ROOT.parent
    shutil.copytree(
        repo / "docs/example-library",
        folder / "src",
        ignore=shutil.ignore_patterns("site*"),
    )
    subprocess.run(
        [sys.executable, repo / "tools/bt/library.py", "build", folder / "src"],
        check=True,
        capture_output=True,
    )
    (folder / "src/site").rename(folder / "good")
    for x in ("broken", "mute", "hostile"):
        shutil.copytree(folder / "good", folder / x)
    f = folder / "broken/index.json"
    f.write_bytes(f.read_bytes()[:400])
    bad = folder / "hostile"
    evil = "<img src=x onerror=window.__hit=1>"
    head = json.loads((bad / "library.json").read_text("utf8"))
    head |= {
        "id": "h2h2h2h2h2h2",
        "name": "Christmas",
        "about": evil,
        "by": evil + "\u202e",
        "languages": ["en"],
    }
    index = json.loads((bad / "index.json").read_text("utf8"))
    duet = next(p for p in index["pieces"] if p.get("duo"))
    song = next(p for p in index["pieces"] if not p.get("duo"))
    pieces = []

    def piece(id, like, title, score=None, card=(), grow=0, sound=None):
        d = bad / id
        shutil.copytree(bad / like["id"], d)
        if score:
            (d / "score.musicxml").write_text(score, "utf8")
        if sound:
            (d / "backing.mp3").write_bytes(sound)
        files = {k: (d / k).stat().st_size for k in like["files"]}
        files["score.musicxml"] -= grow
        pieces.append({**like, "id": id, "title": title, "files": files, **dict(card)})

    text = (bad / duet["id"] / "score.musicxml").read_text("utf8")
    sung = text.replace(
        "<type>quarter</type>",
        "<type>quarter</type><lyric><text>&lt;script&gt;window.__hit=1&lt;/script&gt;</text></lyric>",
        1,
    )
    piece("mei", duet, "Disguised", MEI)
    piece("words", duet, evil, sung)
    piece(
        "paint",
        duet,
        "Painted",
        text.replace("<note>", '<note color="url(https://example.org/spy)">', 1),
    )
    piece("fat", duet, "Fatter than it says", grow=1000)
    piece("flac", song, "Not an mp3", sound=b"fLaC" + bytes(300_000))
    piece("endless", duet, "Endless", ENDLESS)
    piece(
        "spy",
        duet,
        "A colour that calls home",
        card={"palette": ["url(https://example.org)"] * 3},
    )
    piece("ours", duet, "Another way out", card={"id": "../../greensleeves"})
    (bad / "index.json").write_text(json.dumps({"pieces": pieces}), "utf8")
    (bad / "library.json").write_text(json.dumps(head), "utf8")


def lend(port):
    import tempfile

    folder = Path(tempfile.mkdtemp(prefix="bt-libraries-"))
    shelves(folder)
    return Site(folder, port)


def to_settings(g):
    g.click("nav >> text=Ajustes")
    g.wait_for_selector("text=Añadir una biblioteca")


def ask(g, url):
    g.click("text=Añadir una biblioteca")
    g.fill("dialog input", url)
    g.click("dialog .main")


def second(a):
    "our second library: it comes by itself and its pieces are among ours; it can be turned off, and once removed it is only offered"
    g = a.g
    site = lend(4187)
    home = "https://tutti-academy.github.io/tutti-flute/"

    def answer(r):
        f = site.folder / "good" / (r.request.url[len(home) :].split("?")[0])
        body = f.read_bytes() if f.is_file() else b""
        if f.name == "library.json":
            body = body.replace(b"e5xamp7elibr", b"btmusicbooks").replace(
                b"The example library", b"Tutti Flute"
            )
        r.fulfill(
            status=200 if body else 404,
            body=body,
            headers={"Access-Control-Allow-Origin": "*"},
        )

    row = '.one:has-text("Tutti Flute")'
    has = "[role=switch], " + row + " input"
    a.enter()  # the first time there is no connection to it: nothing is said
    to_settings(g)
    assert g.locator(row + " >> text=Añadir").count() == 1
    a.c.route(home + "**", answer)
    g.reload()
    g.wait_for_selector(".hero")
    to_settings(g)
    g.wait_for_selector(row + " " + has)
    a.shot("second-comes")
    g.click("nav >> text=Biblioteca")
    time.sleep(0.5)
    assert not g.locator('h2:has-text("Tutti Flute")').count(), "they are among ours"
    many = lambda: g.evaluate("document.querySelector('.screen').innerText")  # noqa: E731
    on = many()
    to_settings(g)
    g.locator(row + " " + has).first.click()
    g.click("nav >> text=Biblioteca")
    time.sleep(0.5)
    assert many() != on, "it is off"
    to_settings(g)
    g.click(row + " .round")
    g.click("dialog >> text=Quitar esta biblioteca")
    g.click("dialog .main")
    g.wait_for_selector(row + " >> text=Añadir")
    g.reload()
    g.wait_for_selector(".hero")
    time.sleep(1.5)
    to_settings(g)
    a.shot("second-offered")
    r = g.locator(row + " button").bounding_box()
    assert r["height"] >= 40 and r["x"] + r["width"] <= g.viewport_size["width"], r
    g.click(row + " >> text=Añadir")
    g.wait_for_selector("dialog >> text=Añadir esta biblioteca")
    assert "no Tutti Academy" not in g.inner_text("dialog"), "it is ours"
    a.shot("second-found")
    g.click("dialog .main")
    g.wait_for_selector(row + " " + has)
    time.sleep(0.4)
    a.shot("second-added")
    assert g.locator(
        row
    ).count() == 1 and "tutti-academy.github.io" not in g.inner_text(row)
    g.click(row + " .round")
    g.click("dialog >> text=Quitar esta biblioteca")
    g.click("dialog .main")
    g.wait_for_selector(row + " >> text=Añadir")
    # without a connection it says so, and nothing is broken
    a.c.unroute(home + "**")
    a.c.route(home + "**", lambda r: r.abort())
    g.click(row + " >> text=Añadir")
    g.wait_for_selector(row + " [role=alert]")
    a.shot("second-no")
    a.errors[:] = [e for e in a.errors if "ERR_FAILED" not in e]


def discreet(site):
    "nobody is told where we come from"
    for path, h in site.asked:
        h = {k.lower(): v for k, v in h.items()}
        assert "referer" not in h and "cookie" not in h, (path, h)


def libraries(a):
    "a library of other people: added, off, down and removed without losing anything, and in the children's mode only if somebody says so"
    g = a.g
    site = lend(4195)
    NAME = "The example library"
    row = f'.one:has-text("{NAME}")'
    TITLE = "Andante en Do"
    kept = "caches.open('bt-library-e5xamp7elibr').then(c => c.keys()).then(l => l.map(r => r.url))"

    def home():
        g.click("nav >> text=Biblioteca")
        g.wait_for_selector(".hero")

    def shown():
        return g.locator(f'section:has(h2:has-text("{NAME}")) .c').count()

    def play(seconds=1):
        g.locator(f'section:has(h2:has-text("{NAME}")) .c:has-text("{TITLE}")').click()
        g.click(".pc .seg >> text=La obra")
        g.wait_for_selector(".lib")
        a.shot("lib-piece")
        g.click(".acts .main")
        a.ready()
        g.click(".go")
        a.wait("__stand.s.phase=='playing' && __stand.s.q > 0.5", 12)
        time.sleep(seconds)
        g.evaluate("__stand.pause()")
        for x in (".pc", ".hero"):
            g.go_back()
            g.wait_for_selector(x)

    a.enter()
    to_settings(g)
    a.shot("lib-empty")
    ask(g, site.url + "good")
    g.wait_for_selector("dialog >> text=Añadir esta biblioteca")
    time.sleep(0.5)
    a.shot("lib-found")
    assert "example-library" not in g.inner_text(
        "dialog"
    ) and "2 piezas" in g.inner_text("dialog")
    assert g.locator(row).count() == 0, "nothing is added before saying yes"
    g.click("dialog .main")
    g.wait_for_selector(row)
    time.sleep(0.5)
    a.shot("lib-settings")
    small = g.evaluate(
        "[...document.querySelectorAll('.one button, .plus')].filter(e => e.getBoundingClientRect().height < 40).length"
    )
    assert not small
    home()
    assert shown() == 2
    g.fill("input[type=search]", "dónde estás")
    a.wait("document.querySelectorAll('.it').length == 2")  # ours and theirs
    g.fill("input[type=search]", "")
    # A sample, through the same door
    g.locator(f'section:has(h2:has-text("{NAME}")) .c:has-text("Estrellita")').click()
    n = len(site.asked)
    g.click("text=Oír una muestra")
    g.wait_for_selector("text=Parar la muestra")
    time.sleep(1)
    assert (
        any("sample.mp3" in x for x in site.since(n))
        and g.locator("text=Parar la muestra").count() == 1
    )
    g.go_back()
    g.wait_for_selector(".hero")
    play(9)  # less than eight seconds is not practising
    assert len(g.evaluate(kept)) >= 3
    # With its site down, and without a connection
    a.errors.clear()
    site.down = True
    g.reload()
    g.wait_for_selector(".hero")
    play()
    to_settings(g)
    # Off: nothing is asked, nothing is seen, nothing is lost
    before = sorted(g.evaluate(kept))
    g.click(row + " [role=switch]")
    a.wait("document.querySelector('.one.off')")
    n = len(site.asked)
    time.sleep(0.5)  # it is written down
    g.reload()
    g.wait_for_selector(".hero")
    time.sleep(1.5)
    now = shown(), site.since(n), sorted(g.evaluate(kept))
    assert now == (0, [], before), (now, before)
    g.click("nav >> text=Progreso")
    g.click(".seg.top >> text=Obras")
    g.wait_for_selector(f'.it:has-text("{TITLE}")')
    assert "apagada" in g.inner_text(f'.it:has-text("{TITLE}")')
    a.shot("lib-progress")
    to_settings(g)
    g.click(row + " [role=switch]")
    home()
    play()
    # Children: only if somebody says so
    to_settings(g)
    site.down = False
    n = len(site.asked)
    g.click("text=Modo infantil >> nth=0")
    g.wait_for_selector(".k")
    ours = g.locator(".k").count()
    g.click("nav >> text=Ajustes")
    time.sleep(0.4)
    assert g.locator("text=Añadir una biblioteca").count() == 0 and site.since(n) == []
    g.click("text=Modo infantil >> nth=0")
    g.wait_for_selector(".hero")
    to_settings(g)
    g.click(row + " .btn.round")
    g.wait_for_selector("dialog >> text=También en el modo infantil")
    time.sleep(0.4)
    a.shot("lib-one")
    g.click("dialog >> text=También en el modo infantil")
    g.click("dialog >> text=Buscar piezas nuevas")
    g.wait_for_selector("text=Está al día")
    g.click("dialog >> text=Ver sus piezas")
    g.wait_for_selector(".it")
    assert g.inner_text(".sum b") == "2"
    time.sleep(0.4)
    a.shot("lib-all")
    g.click("text=Quitar todos")
    g.click('.two button:has-text("Para ti")')
    to_settings(g)
    g.click(row + " .btn.round")
    g.keyboard.press("Escape")
    g.wait_for_selector("dialog", state="detached")
    g.click("text=Modo infantil >> nth=0")
    g.wait_for_selector(".k")
    assert g.locator(".k").count() == ours + 1
    g.click("nav >> text=Ajustes")
    g.click("text=Modo infantil >> nth=0")
    g.wait_for_selector(".hero")
    # Removed and added again
    to_settings(g)
    g.click(row + " .btn.round")
    g.click("dialog >> text=Quitar esta biblioteca")
    g.wait_for_selector("dialog >> text=Lo que has practicado se conserva")
    time.sleep(0.4)
    a.shot("lib-remove")
    g.click("dialog .main")
    a.wait("!document.querySelector('.one [role=switch]')")
    time.sleep(0.6)  # its files go after it
    assert "bt-library-e5xamp7elibr" not in g.evaluate("caches.keys()")
    ask(g, site.url + "good")
    g.click("dialog >> text=Añadir esta biblioteca")
    g.wait_for_selector(row)
    home()
    g.locator(f'section:has(h2:has-text("{NAME}")) .c:has-text("{TITLE}")').click()
    g.click(".pc .seg >> text=Tu avance")
    g.wait_for_selector("text=Has practicado")
    g.go_back()
    g.wait_for_selector(".hero")
    site.server.shutdown()
    discreet(site)


def hostile(a):
    "libraries that are broken, do not answer or wish us ill: it is said, and nothing of them gets in"
    g = a.g
    site = lend(4186)
    a.enter()
    to_settings(g)
    for which, why in (
        ("broken/", "No está bien hecha"),
        ("mute/", "No responde"),
        ("moving/", "No responde"),
        ("nothing/", "no hay ninguna biblioteca"),
    ):
        ask(g, site.url + which)
        g.wait_for_selector(f'dialog [role=alert]:has-text("{why}")')
        a.shot("lib-" + which.strip("/"))
        g.keyboard.press("Escape")
        g.wait_for_selector("dialog", state="detached")
    ask(g, site.url + "hostile/")
    g.wait_for_selector("dialog >> text=Añadir esta biblioteca")
    time.sleep(0.5)
    a.shot("lib-hostile")
    said = g.inner_text("dialog")
    assert "6 piezas" in said and "(2 se han quedado fuera" in said, said
    g.click("dialog .main")
    g.wait_for_selector('.one:has-text("Christmas")')
    g.click("nav >> text=Biblioteca")
    g.wait_for_selector(".hero")
    theirs = 'section:has(h2:has-text("Christmas (127.0.0.1")) .c'
    assert g.locator(theirs).count() == 6, "it does not pass for our Christmas songs"

    def tries(title, why=None, t=15):
        g.locator(f'{theirs}:has-text("{title}")').click()
        g.wait_for_selector(".pc h1")
        g.click(".acts .main")
        if why:
            g.wait_for_selector(f"text={why}", timeout=t * 1000)
        else:
            a.ready()
            assert g.locator(".score image, .score script").count() == 0
        for x in (".pc", ".hero"):
            g.go_back()
            g.wait_for_selector(x)

    tries("Disguised", "La partitura no tiene notas")
    tries("Fatter", "No está bien hecha")
    tries("Not an mp3", "No está bien hecha")
    tries("onerror")
    tries("Painted", "No se entiende la partitura")
    tries("Endless", "tarda demasiado", 30)
    g.locator(
        '.c:has-text("Cumpleaños")'
    ).first.click()  # and the engraver is ready for the next one
    g.click(".acts .main")
    a.ready()
    assert g.evaluate("window.__hit") is None
    discreet(site)
    fine = ("Failed to load resource", "CORS policy", "net::ERR")
    a.errors[:] = [e for e in a.errors if not any(f in e for f in fine)]
    site.server.shutdown()


def option(g, id):
    "one of the options of the stand, by its name in the code; a switch leaves the panel open, and it is closed"
    if not g.locator("dialog .groups").count():
        g.locator('.mn1, .live [aria-label="Opciones"], .top [aria-label="Opciones"]').first.click()
    g.click(f"dialog .{id}")
    time.sleep(0.1)
    if g.locator("dialog .groups").count():
        g.keyboard.press("Escape")
        g.wait_for_selector("dialog .groups", state="detached")


def chip(g, id):
    "whether it says on the score that it is on"
    return g.locator(f".chips .{id}").count() == 1


def fits(a, where):
    "nothing wider than the screen, and nothing smaller than a finger"
    time.sleep(0.35)
    a.shot("fits-" + where)
    r = a.g.evaluate(
        """() => { const top = document.querySelector('dialog[open]') ?? document.querySelector('main, .stand'), box = top.querySelector('.screen') ?? top;
      const small = [...top.querySelectorAll('button,input,select,textarea,[role=slider],[role=switch]')].filter(e => e.type !== 'file' && e.checkVisibility()).map(e => [e, e.getBoundingClientRect()])
        .filter(([, b]) => b.width && Math.min(b.width, b.height) < 39.5).map(([e, b]) => `${e.className} ${e.textContent.trim().slice(0, 20)} ${Math.round(b.width)}x${Math.round(b.height)}`);
      const out = [...top.querySelectorAll('*')].filter(e => !e.closest('.hs,.roll,.belt,svg') && e.checkVisibility() && e.getBoundingClientRect().right > innerWidth + 1).map(e => e.className || e.tagName);
      return { small, out: out.slice(0, 5), wide: box.scrollWidth > box.clientWidth + 1 } }"""
    )
    assert not r["small"] and not r["out"] and not r["wide"], (where, r)


def talk(g, what):
    "what one tells the teacher, behind the first door of the class"
    g.click(".doors .btn >> nth=0")
    g.click(f"dialog .row:has-text('{what}'), dialog .btn:has-text('{what}')")


def by_oneself(g, what):
    "what one does without her, behind the second one"
    g.click(".doors .btn >> nth=1")
    g.click(f"dialog .row:has-text('{what}')")


def unit_of(g):
    "where the course goes, as the teacher says it"
    g.click(".doors .btn >> nth=0")
    x = g.inner_text("dialog .row:has-text('Por dónde va el curso') small")
    g.keyboard.press("Escape")
    g.wait_for_selector("dialog[open]", state="detached")
    return x


def only_hers(a):
    "the class without the part of the head of the academy: everything is for the instrument"
    g = a.g
    talk(g, "El tiempo que tengo hoy")
    g.click("dialog [role=switch]:has-text('Una parte, con Maestro Tutti')")
    g.keyboard.press("Escape")
    a.wait("!document.querySelector('dialog[open]')")


def lesson_of(g):
    "the lesson that is the next thing to be done"
    return g.inner_text(".plan li.now.lesson b").split(": ", 1)[1]


def known(g):
    "that lesson, passed over"
    was = lesson_of(g)
    if not g.locator(".plan li.now.open").count():
        g.click(".plan li.now .it")
    g.click(".plan li.now >> text=Esto ya lo sé")
    a_different_one = lambda: (
        not g.locator(".plan li.now.lesson").count() or lesson_of(g) != was
    )
    for _ in range(60):
        if a_different_one():
            return
        time.sleep(0.1)
    raise AssertionError(f"{was} is still there")


def all_known(g):
    "every lesson of the unit, passed over"
    for _ in range(20):
        l = g.locator(".plan li.lesson:not(.ok)")
        if not l.count():
            return
        was = l.first.locator("b").inner_text()
        if "open" not in l.first.get_attribute("class"):
            l.first.locator(".it").click()
        g.click(".plan li.lesson.open >> text=Esto ya lo sé")
        g.wait_for_selector(
            f'.plan li.lesson:not(.ok) b:text-is("{was}")', state="detached"
        )
    raise AssertionError("there is no end to its lessons")


PUT = """([sessions, states]) => new Promise((ok, no) => { const r = indexedDB.open('backingtrainer'); r.onerror = no;
  r.onsuccess = () => { const d = r.result, t = d.transaction(['profiles', 'sessions', 'states'], 'readwrite'); t.objectStore('profiles').getAll().onsuccess = e => { const profile = e.target.result[0].id;
    for (const s of sessions) t.objectStore('sessions').add({ ...s, profile }); for (const s of states) t.objectStore('states').put({ ...s, profile, key: `${profile}/${s.piece}` }) }; t.oncomplete = () => { d.close(); ok() } } })"""


def teaching(a):
    "a teacher who says how the class is shared out: its parts, with exercises made on the day; and the year that is closed by playing, with lots, marks and a certificate"
    g = a.g
    f = FLUTE / "teacher/teacher.json"
    mine = json.loads(f.read_text("utf-8"))
    first = {
        **mine["course"][0],
        "lessons": ["first-b", "b-a-g"],
        "sound": [],
        "technique": [],
        "studies": [],
        "works": ["tres-notas"],
        "practice": {
            "sound": ["x.hold.G4-A4-B4.long"],
            "fingers": ["x.change.A4-B4.legato"],
        },
        "trial": [
            {
                "title": "Two exercises",
                "says": "The change of fingers, even.",
                "of": ["x.hold.G4-A4-B4.long", "x.change.A4-B4.legato"],
                "draw": 2,
                "marks": 40,
            },
            {"title": "A tune", "says": "Whole.", "of": ["tres-notas"], "marks": 40},
            {
                "title": "At sight",
                "says": "Once, and without stopping.",
                "of": ["x.tune.known.1"],
                "marks": 20,
                "once": True,
            },
        ],
    }
    first.pop("duet", None)
    mine["course"][0] = first
    mine["plan"] = {
        "strands": [
            {"id": "sound", "title": "Sound", "why": "Before anything else."},
            {"id": "fingers", "title": "Fingers", "why": "Slowly."},
        ]
    }
    body = json.dumps(mine).encode()
    lib = json.loads((FLUTE / "library.json").read_text("utf-8"))
    lib["teacher"]["files"]["teacher.json"] = len(body)
    a.flute(
        change={"teacher/teacher.json": body, "library.json": json.dumps(lib).encode()}
    )
    g.set_viewport_size({"width": 360, "height": 740})
    a.enter(teacher=True)
    g.wait_for_selector(".plan")
    only_hers(a)
    plan = g.inner_text(".plan")
    # Nobody begins in the first unit here: a strand that is not named goes on with what the last one said
    assert -1 < plan.find("Before anything else.") < plan.find("Slowly."), plan
    assert "Notas largas" in plan and "De una nota a otra" in plan, plan
    fits(a, "teaching-class")

    def played(*ids, mark=9.2, ago=0):
        "as if they had been played, and heard"
        now = time.time() * 1000 - ago
        g.evaluate(
            PUT,
            [
                [
                    {
                        "piece": i,
                        "title": i,
                        "at": now + k,
                        "seconds": 40,
                        "rate": 1,
                        "from": 0,
                        "to": 7,
                        "completed": True,
                        "solo": False,
                        "loops": 0,
                        "rating": "clean" if mark > 8 else "lost",
                    }
                    for k, i in enumerate(ids)
                ],
                [],
            ],
        )
        g.reload()

    # The exam is in the hall, and its parts are said before one sits it
    by_oneself(g, "Exámenes")
    g.click("text=Examen de tocar, curso 1")
    g.wait_for_selector("text=Sortear lo que toco")
    fits(a, "teaching-before")
    g.click("text=Sortear lo que toco")
    g.wait_for_selector(".panel .row >> nth=3")
    assert g.locator(".panel .row").count() == 4
    fits(a, "teaching-drawn")
    # What was made on the day has its notes from now on, and it is played at the stand
    g.click(".panel:has-text('At sight') .row")
    g.wait_for_selector(".stand .sheet svg, .stand svg", timeout=30000)
    a.shot("teaching-stand")
    g.go_back()
    g.wait_for_selector(".panel .row")
    sight = next(x["trial"]["picks"][2][0] for x in a.db("kv") if x.get("trial"))
    assert sight.startswith("x.tune.") and "known" not in sight, sight
    played("x.hold.G4-A4-B4.long", "x.change.A4-B4.legato", "tres-notas", sight)
    by_oneself(g, "Exámenes")
    g.click("text=Examen de tocar, curso 1")
    g.wait_for_selector("text=Examen aprobado")
    fits(a, "teaching-passed")
    g.click("text=Tu certificado")
    g.wait_for_selector("dialog[open]")
    fits(a, "teaching-paper")
    assert g.locator("dialog[open] img, dialog[open] canvas, dialog[open] svg").count()


def past(a, days, pieces):
    "practice of other days, stored as the versions before the tutor did: without names, laps or anything new"
    now = time.time() * 1000
    ss = []
    for d in range(days, 0, -1):
        p = pieces[d % len(pieces)]
        ss.append(
            {
                "piece": p["id"],
                "title": p["title"],
                "at": now - d * 864e5,
                "seconds": 60 * (5 + d % 40),
                "rate": 0.8 + 0.2 * (d % 2),
                "from": 0,
                "to": 7,
                "completed": d % 5 != 0,
                "solo": False,
                "loops": 0,
                **({"rating": ["some", "clean"][d % 2]} if d % 5 else {}),
            }
        )
    st = []
    for p in pieces:
        l = [s for s in ss if s["piece"] == p["id"]]
        w = [s for s in l if s["completed"]]
        st.append(
            {
                "piece": p["id"],
                "rate": 0.8,
                "plays": len(l),
                "completed": len(w),
                "seconds": sum(s["seconds"] for s in l),
                "best": max(s["rate"] for s in w),
                "clean": max(
                    (s["rate"] for s in w if s["rating"] == "clean"), default=0
                ),
                "stars": 2,
                "last": l[-1]["at"],
                "fav": False,
                "heat": {"3": 4, "4": 5},
            }
        )
    a.g.evaluate(PUT, [ss, st])
    a.g.reload()
    a.g.wait_for_selector(".hero,.k")
    return ss


def teacher(a):
    "the head of the academy enrols, she prepares a class for the minutes there are, goes from one step to the next, and the course moves on; without her, the library"
    g = a.g
    a.flute()
    g.set_viewport_size({"width": 360, "height": 740})
    g.goto(URL)
    fits(a, "about")
    g.click(".about .btn")
    fits(a, "hello")
    g.fill("input[type=text]", "Ana")
    g.click("text=Siguiente")
    fits(a, "how")
    g.click(".op.two >> nth=0")
    g.click("text=20 min")
    fits(a, "instrument")
    assert g.locator(".card1").count() == 1 and g.locator(".soon figure").count() == 3
    g.click(".card1")
    fits(a, "card")
    g.click(".prof")
    assert "Ana" in g.inner_text(".te p")
    fits(a, "how-read")
    g.click("text=Conozco las notas")
    g.click("text=Conocer a Aurelia")
    fits(a, "how-far")
    g.click("text=Piezas enteras")
    # In which course one is, of each thing, and it can be another one
    courses = lambda: [x.split("\n")[-1] for x in g.locator(".pl h2").all_inner_texts()]
    a.wait("document.querySelectorAll('.pl').length === 2")
    assert courses() == ["Curso 2 de 5", "Curso 3 de 5"], courses()
    fits(a, "place")
    g.click("[aria-label='Teoría: un curso menos']")
    assert courses() == ["Curso 1 de 5", "Curso 3 de 5"], courses()
    g.click("[aria-label='Teoría: un curso más']")
    g.click("text=Este es mi sitio")
    g.click("text=De momento no")
    fits(a, "ready")
    # One can go back to any question, and what was said is kept
    for _ in range(4):
        g.click(".hello footer >> text=Volver")
    assert g.locator("text=Conocer a Aurelia").count()
    g.click("text=Conocer a Aurelia")
    g.click("text=Piezas enteras")
    g.click("text=Este es mi sitio")
    g.click("text=De momento no")
    g.click(".btn:has-text('Empezamos')")
    g.wait_for_selector(".plan")
    seats = lambda: [
        x.inner_text().split("\n")[1] for x in g.locator(".seats .st").all()
    ]
    assert seats() == ["Curso 2", "Curso 3"], seats()
    # Another course, from the syllabus
    g.click(".seats .st >> nth=0")
    g.click("text=Estás en el curso 2")
    g.click(".ask .op >> nth=2")
    g.click("text=Este es mi curso")
    g.wait_for_selector(".now .kick:has-text('Curso 3')")
    fits(a, "syllabus")
    g.go_back()
    a.wait("document.querySelector('.seats .st b')?.innerText === 'Curso 3'")
    assert "20 min" in g.text_content(".tea .now")
    # A third of it is for the head of the academy, and the rest, for the instrument
    assert "Maestro Tutti" in g.inner_text(".plan li.theory .it")
    assert g.inner_text(".plan li.theory .num") == "7 min"
    # What is new of the unit comes first; once it is known, there is time to play
    assert g.locator(".plan li.lesson").count()
    all_known(g)
    assert g.locator(".plan li.work").count()
    assert g.locator(".plan li.sound, .plan li.technique").count()
    fits(a, "class")
    # More time, more things; and no clock
    talk(g, "El tiempo que tengo hoy")
    fits(a, "class-minutes")
    g.click("dialog >> text=45 min")
    a.wait("!document.querySelector('dialog[open]')")
    mins = [int(x.split()[0]) for x in g.locator(".plan .it .num").all_inner_texts()]
    assert sum(mins) == 45, mins
    kinds = ("theory", "technique", "study", "work")
    there = {x: g.locator(f".plan li.{x}").count() for x in kinds}
    assert all(there.values()) and there["work"] == 1, there
    # Unless one does not want it
    only_hers(a)
    assert not g.locator(".plan li.theory").count()
    mins = [int(x.split()[0]) for x in g.locator(".plan .it .num").all_inner_texts()]
    assert sum(mins) == 45, mins
    # She has something else to say each time
    said = g.inner_text(".te p")
    g.click(".te .who")
    assert g.inner_text(".te p") != said
    # Another work, chosen among those of the unit
    g.click(".plan li.work .it")
    title = lambda: g.inner_text(".plan li.work .it b").split(", la ")[0]
    was = title()
    g.click(".plan li.work >> text=Elegir otra")
    g.wait_for_selector("dialog .pick")
    fits(a, "works")
    other = next(x for x in g.locator("dialog .pick b").all_inner_texts() if x != was)
    g.click(f'dialog .pick .row:has(b:text-is("{other}")) >> nth=0')
    a.wait("!document.querySelector('dialog[open]')")
    assert title() == other, (title(), other)
    # One step after another without going back to the class
    first = g.inner_text(".plan li.technique >> nth=0 >> .it b")
    g.click(".plan li.technique >> nth=0 >> .it")
    g.click(".plan li.technique >> nth=0 >> .more .btn >> nth=0")
    a.ready()
    if g.locator(".tips").count():
        g.click(".tips .btn")
    assert g.locator(".ad p").inner_text()
    a.shot("advice")
    for _ in range(6):
        g.keyboard.press("+")
    g.click(".ctl .go")
    a.wait("__stand.s.phase == 'playing'")
    assert not g.locator(".ad").count()
    g.wait_for_selector(".res", timeout=150000)
    a.shot("ask")
    g.click(".res >> text=Con algún fallo")
    a.shot("remark")
    assert g.evaluate("(r => r.left >= 0 && r.right <= innerWidth)(document.querySelector('.res .box').getBoundingClientRect())"), "it is wider than the screen"
    # An exercise with slips is played again just the same; and one can always go on
    assert "Casi" in g.inner_text(".tch"), g.inner_text(".tch")
    assert "Otra vez al" in g.inner_text(".res .main")
    g.click(".res >> text=Seguir con la clase")
    a.wait("!document.querySelector('.res')")
    a.ready()
    g.click(".top [aria-label=Volver]")
    g.wait_for_selector(".plan")
    assert g.locator(".plan .ok").count() == 1, first
    s = a.db("sessions")
    assert s[0]["slot"] == "warm" and s[0]["completed"], s
    # It is all there on coming back, and one can pass over things
    g.reload()
    g.wait_for_selector(".plan")
    assert g.locator(".plan .ok").count() == 1
    n = g.locator(".plan li").count()
    for _ in range(n + 8):
        if not g.locator(".plan li.now").count():
            break
        g.click(".plan li.now .it")
        g.click(".plan li.now >> text=/Hoy no|Esto ya lo sé/")
        time.sleep(0.25)
    assert not g.locator(".plan li.now").count()
    # What did not come out is homework, and it opens where it has to be played
    assert "deberes" in g.inner_text(".te p"), g.inner_text(".te p")
    assert "Hacer los deberes" in g.inner_text(".tea .now")
    fits(a, "homework")
    # A day off, and back at once if one changes one's mind
    talk(g, "Hoy no puedo")
    g.wait_for_selector("text=tiene el día libre")
    fits(a, "day-off")
    g.click("text=Llamar a Aurelia ya")
    g.wait_for_selector(".te")
    # The road: the unit is known, or one goes to another
    unit = lambda: unit_of(g)
    was = unit()
    talk(g, "Es demasiado fácil")
    time.sleep(0.3)
    assert unit() != was
    talk(g, "Por dónde va el curso")
    fits(a, "road")
    g.click(f'.road button:has-text("{was}")')
    g.click("dialog >> text=/Ir a esta unidad|Volver a repasarla/")
    a.wait("!document.querySelector('dialog[open]')")
    assert unit() == was, (unit(), was)
    # From the library to the class
    g.click("nav >> text=Biblioteca")
    a.open("Cumpleaños", stand=False)
    name = g.inner_text(".pc h1")
    g.click("text=Estudiarla en clase")
    g.click(".toast >> text=A clase")
    g.wait_for_selector(".plan")
    g.click(".plan li.work .it")
    assert title() == name
    # Off the list, which is for the head of the academy to do; and nobody says anything more
    talk(g, "Darme de baja con Aurelia")
    assert "Aurelia" in g.inner_text(".desk .te p")
    fits(a, "sure")
    g.click("text=No, me quedo")
    fits(a, "hall")
    g.click(".door")
    g.wait_for_selector(".plan")
    talk(g, "Darme de baja con Aurelia")
    g.click("text=Sí, darme de baja")
    # The head of the academy is always there
    g.wait_for_selector(".th .te:has-text('Ana'), .ask")
    g.click("nav >> text=Biblioteca")
    g.reload()
    g.wait_for_selector(".hero")
    # Children have a class of their own, and their friends among the songs
    g.click("nav >> text=Ajustes")
    g.click('[role=switch]:has-text("Con profe")')
    g.click('[role=switch]:has-text("Modo infantil")')
    g.wait_for_selector(".kc")
    g.click("nav >> text=Canciones")
    g.wait_for_selector(".ks .f")
    who = lambda: g.locator(".ks .f > b").all_inner_texts()
    l = who()
    assert len(set(l)) == 3, l
    a.shot("friends")
    g.click("text=Llamar a otros")
    assert who() != l and len(set(who())) == 3, who()
    fits(a, "kids")


def leads(a):
    "in class there is always somebody who says what comes now: after stopping, after listening to oneself, after a passage; and the buttons are told one by one, and the metronome clicks as one likes"
    g = a.g
    a.flute()
    a.c.add_init_script("addEventListener('DOMContentLoaded', () => { " + MIC + " })")
    g.set_viewport_size({"width": 390, "height": 800})
    a.enter(teacher=True)
    g.wait_for_selector(".plan")

    def stand():
        if not g.locator(".plan").count():
            g.click(".top [aria-label=Volver]")
            g.wait_for_selector(".plan")
            time.sleep(0.3)
        if not g.locator(".plan li.work.open").count():
            g.click(".plan li.work .it")
        g.click(".plan .more .btn >> nth=0")
        a.ready()

    stand()
    if g.locator(".tips li").count():
        g.click(".tips .btn")
        stand()
    # The first time, what one button does; the next time, another one
    g.wait_for_selector(".tour:has-text('Aquí está todo lo demás')")
    assert g.locator(".ring").count() == 1
    a.shot("leads-tour")
    g.click(".tour >> text=Entendido")
    g.wait_for_selector(".ad")
    stand()
    g.wait_for_selector(".tour:has-text('Velocidad')")
    g.click(".tour >> text=Entendido")
    option(g, "help")
    names = g.locator("dialog .hlp b").all_inner_texts()
    assert len(names) >= 8 and "Repetir" in names, names
    fits(a, "leads-help")
    g.keyboard.press("Escape")
    a.wait("!document.querySelector('dialog[open]')")
    # The clicks of the metronome
    option(g, "mix")
    chips = g.locator("dialog .tk")
    full = g.evaluate("(p => p.meter[0] * 4 / p.meter[1])(__stand.parsed())")
    assert chips.count() >= 3, chips.count()
    fits(a, "leads-clicks")
    chips.first.click()
    n = int(chips.first.inner_text())
    assert n == round(full * 2), (n, full)
    g.keyboard.press("Escape")
    a.wait("!document.querySelector('dialog[open]')")
    # The guide is a way of having a flute here: it is off again when the microphone is turned on
    option(g, "guide")
    a.wait("__stand.e.hasSolo", 30)
    # The whole work, and not the part of it that is for today
    if g.evaluate("!!__stand.s.loop"):
        option(g, "loop")
        g.click("dialog >> text=Tocar entera")
        a.wait("!document.querySelector('dialog[open]')")
    # With the microphone, a passage with slips
    option(g, "ear")
    g.click("dialog [role=switch] >> nth=0")
    g.wait_for_selector("text=La guía se calla")
    assert not chip(g, "guide")
    time.sleep(0.8)
    g.keyboard.press("Escape")
    a.wait("!document.querySelector('dialog[open]')")
    g.evaluate("__stand.play()")
    g.evaluate("x => __flute(x)", {"2": 2, "3": 2, "4": -2})
    ticks = g.evaluate(
        "(() => { const c = __stand.e.passes[0].clicks, b = __stand.parsed().bars[1]; return c.filter(x => x.at >= __stand.sec(b.q) - .001 && x.at < __stand.sec(b.end) - .001).map(x => [x.strong, !!x.soft]) })()"
    )
    assert len(ticks) == n and ticks[0] == [True, False] and any(x[1] for x in ticks), (
        ticks
    )
    a.wait(
        "__stand.s.q >= __stand.parsed().bars[Math.min(8, __stand.parsed().bars.length - 2)].q",
        60,
    )
    g.evaluate("__stand.pause()")
    g.wait_for_selector(".ld", timeout=15000)
    a.wait("__stand.report()", 15)
    time.sleep(0.5)
    a.shot("leads-paused")
    assert "Repetir" in g.inner_text(".ld .main"), g.inner_text(".ld")
    # Having listened to oneself, she goes on
    g.click(".ld >> text=Escucharme")
    a.wait('__stand.s.where && __stand.s.where.state == "play"')
    g.evaluate("__stand.pause()")
    g.wait_for_selector(".ld:has-text('Escúchate')")
    time.sleep(0.5)
    a.shot("leads-listening")
    g.click(".ld .main")
    a.wait("document.querySelector('.ld .main')?.innerText.includes('Repetir')")
    g.click(".ld .main")
    a.wait(
        "__stand.s.phase == 'playing' && __stand.s.loop && __app.log[0]?.play > __app.ctx.currentTime - .4"
    )
    g.evaluate("x => __flute(x)", {})
    g.wait_for_selector(".live:has-text('Vuelta 2')", timeout=60000)
    time.sleep(1)
    g.evaluate("__stand.pause()")
    a.wait("/entera|Otra vez/.test(document.querySelector('.ld .main')?.innerText)", 15)
    a.shot("leads-passage")
    assert not a.errors, a.errors


SHIFT = """{ const D = Date, k = () => +(localStorage.shift ?? 0) * 864e5
window.Date = class extends D { constructor(...x) { x.length ? super(...x) : super(D.now() + k()) } static now() { return D.now() + k() } } }"""


def week(a):
    "the class is led: a week with its days, a class that could not be and goes to another day, a day without one, one more because one feels like it, and other days to choose"
    g = a.g
    a.flute()
    a.c.add_init_script(SHIFT)
    g.set_viewport_size({"width": 360, "height": 740})
    g.goto(URL)

    def on(day):
        "that day of the first week there is, from Monday (0) on; the first one is a Tuesday"
        now = (time.localtime().tm_wday, day)
        g.evaluate(f"localStorage.shift = {now[1] - now[0]}")
        g.reload()

    on(1)
    a.enter(teacher=True)
    g.wait_for_selector(".plan")
    says, head = (
        lambda: g.inner_text(".tea .say p >> nth=0"),
        lambda: g.inner_text(".wh"),
    )
    kinds = lambda: [
        x.split(": ")[1].split(",")[0]
        for x in g.locator(".wek svg title, .wek [aria-label*=': ']").evaluate_all(
            "l => l.map(e => e.getAttribute('aria-label') ?? e.textContent)"
        )
    ]
    # Whoever comes on a Tuesday has a class on that Tuesday, and three that week: the one of the next day waits
    assert head() == "Martes · clase 1 de 3", head()
    assert kinds() == [
        "descanso",
        "clase",
        "descanso",
        "descanso",
        "clase",
        "descanso",
        "clase",
    ], kinds()
    fits(a, "week-first")
    # Its time, from one thing to the next: what is done is done, and the button is always the same
    n = g.locator(".plan li").count()
    assert "Empezar la clase" in g.inner_text(".tea .go")
    for _ in range(n + 8):  # a lesson that is known leaves its place to another
        if not g.locator(".plan li.now").count():
            break
        g.click(".plan li.now .it")
        g.click(".plan li.now >> text=/Hoy no|Esto ya lo sé/")
        time.sleep(0.25)
    assert "Lo que hemos hecho hoy" in g.inner_text(".plan"), g.inner_text(".plan")
    # Things passed over are not a class: the day is still to be used
    on(2)
    g.wait_for_selector(".tea")
    assert head().startswith("Miércoles · clase 1 de"), head()
    # Not today: it goes to another day, and she says which one
    talk(g, "Hoy no puedo")
    g.wait_for_selector("text=tiene el día libre")
    assert "Tu clase pasa al" in g.inner_text(".off"), g.inner_text(".off")
    fits(a, "week-moved")
    g.click("text=Llamar a Aurelia ya")
    g.wait_for_selector(".plan")
    # Other days
    talk(g, "Los días que puedo")
    fits(a, "week-days")
    for x in ("martes", "sábado", "lunes", "miércoles", "viernes", "domingo"):
        b = g.locator(f"dialog .btn:text-is('{x}')")
        if (b.get_attribute("aria-pressed") == "true") != (x in ("martes", "sábado")):
            b.click()
    g.keyboard.press("Escape")
    a.wait("!document.querySelector('dialog[open]')")
    on(3)
    g.wait_for_selector(".tea")
    fits(a, "week-off")
    if "clase" not in head():
        assert "Tener clase hoy" in g.inner_text(".tea .now"), says()
        g.click("text=Tener clase hoy")
    g.wait_for_selector(".plan .now")
    assert "Jueves · clase" in head(), head()
    # The two doors
    for k in (0, 1):
        g.click(f".doors .btn >> nth={k}")
        fits(a, f"week-door{k}")
        g.keyboard.press("Escape")
        a.wait("!document.querySelector('dialog[open]')")
    # The next week begins afresh, with nothing owed
    on(8)
    g.wait_for_selector(".tea")
    assert head() == "Martes · clase 1 de 2", head()
    assert not a.errors, a.errors


def remind(a):
    "the classes in the calendar, and the notice of the app: neither of them without asking, and once a day at the most"
    g = a.g
    a.flute()
    a.c.grant_permissions(["notifications"])
    g.set_viewport_size({"width": 360, "height": 740})
    a.enter(teacher=True)
    g.wait_for_selector(".plan")
    talk(g, "Los días que puedo")
    g.fill("dialog input[type=time]", "17:15")
    g.keyboard.press("Tab")
    fits(a, "remind")
    with g.expect_download() as d:
        g.click("dialog >> text=A mi calendario")
    s = Path(d.value.path()).read_text("utf-8")
    assert "T171500" in s and "BYDAY=MO,WE,FR,SU" in s and "Aurelia" in s, s
    assert a.db("profiles")[0].get("tutor", {}).get("remind", {"at": "17:15"}) == {
        "at": "17:15"
    }
    # The worker that would wake up: today, once; and nothing on a day without a class
    a.wait("navigator.serviceWorker.ready.then(() => true)", 60)
    w = a.c.service_workers[0]
    plan = "(d) => caches.open('tutti-remind').then(c => c.put('remind-plan', new Response(JSON.stringify({ title: 'Hoy', body: '', days: [d] }))))"
    told = "caches.open('tutti-remind').then(c => c.match('remind-plan')).then(r => r.json()).then(p => p.told ?? null)"
    now = int(
        (time.time() - time.timezone + (3600 if time.localtime().tm_isdst else 0))
        // 86400
    )
    g.goto("about:blank")
    w.evaluate("Date.prototype.getHours = () => 12")
    w.evaluate(plan, now + 1)
    w.evaluate("remind()")
    assert w.evaluate(told) is None
    w.evaluate(plan, now)
    w.evaluate("remind()")
    assert w.evaluate(told) == now
    assert (
        len(
            w.evaluate("registration.getNotifications().then(l => l.map(x => x.title))")
        )
        == 1
    )
    assert not a.errors, a.errors


def goals(a):
    "progress of one's own: what the teacher proposes beside the course, with its reason; the class works on it, a day without a class too; and one leaves it, or does without all of it"
    g = a.g
    a.flute()
    a.c.add_init_script(SHIFT)
    g.goto(URL)

    def on(day):
        "that day of the week, from Monday (0) on"
        g.evaluate(f"localStorage.shift = {day - time.localtime().tm_wday}")
        g.reload()

    on(1)
    a.enter(teacher=True)
    g.wait_for_selector(".plan")
    g.set_viewport_size({"width": 360, "height": 740})
    talk(g, "Lo que trabajamos además del curso")
    g.wait_for_selector("dialog .gr .card")
    fits(a, "goals")
    assert g.locator("dialog .gr .line").count() > 4
    first = g.inner_text("dialog .gr .card >> nth=0 >> b")
    g.click("dialog .gr .card >> nth=0 >> text=Vamos a trabajarlo")
    g.wait_for_selector("dialog h3:has-text('Lo que trabajamos estas semanas')")
    assert g.inner_text("dialog .gr .card >> nth=0 >> b") == first
    # A thread opens, and says how one knows
    g.click("dialog .gr .line .row >> nth=0")
    assert "Cómo saberlo" in g.inner_text("dialog .gr .line .in")
    fits(a, "goals-chosen")
    g.keyboard.press("Escape")
    a.wait("!document.querySelector('dialog[open]')")
    # It is in the class of today, and says so
    rows = g.locator(".plan li.technique .it")
    for i in range(rows.count()):
        rows.nth(i).click()
        if g.locator(".plan .why:has-text('Tu objetivo de estas semanas')").count():
            break
    assert first in g.inner_text(".plan .why"), g.inner_text(".plan")
    fits(a, "goals-class")
    # On the day after a class, ten minutes if one feels like it
    g.evaluate(
        """() => new Promise((ok) => { const r = indexedDB.open('backingtrainer'); r.onsuccess = () => { const t = r.result.transaction(['kv', 'profiles'], 'readwrite'), kv = t.objectStore('kv');
          t.objectStore('profiles').getAll().onsuccess = (e) => { const key = `tutor/${e.target.result[0].id}`; kv.get(key).onsuccess = (e) => {
            const d = new Date(), day = Math.round(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5); kv.put({ ...e.target.result, week: { from: day - 1, since: day, held: [day] } }, key) } };
          t.oncomplete = () => { r.result.close(); ok() } } })"""
    )
    on(2)
    g.wait_for_selector(".plan[aria-label='Diez minutos, si te apetece'] li")
    assert first in g.inner_text(".plan[aria-label='Diez minutos, si te apetece']")
    fits(a, "goals-day-off")
    g.click(".plan[aria-label='Diez minutos, si te apetece'] .it >> nth=0")
    a.ready()
    g.go_back()
    g.wait_for_selector(".doors")
    # It is left, and another one is proposed; or nothing at all
    talk(g, "Lo que trabajamos además del curso")
    g.click("dialog >> text=Dejarlo por ahora")
    a.wait("!document.querySelector('dialog .dots')")
    g.click("dialog [role=switch]:has-text('Objetivos además del curso')")
    a.wait("!document.querySelector('dialog .gr .card')")
    assert not a.errors, a.errors


def look_back(a):
    "once a month, a note, a scale and some bars recorded, and a month later heard beside those of before; they stay, they can be deleted, and there is a switch"
    g = a.g
    a.flute()
    a.c.add_init_script(SHIFT)
    a.c.add_init_script(SOMEBODY)
    g.goto(URL)
    g.set_viewport_size({"width": 360, "height": 740})
    a.enter(teacher=True)
    g.wait_for_selector(".plan")
    WHAT = "Lo que trabajamos además del curso"
    talk(g, WHAT)
    g.wait_for_selector("dialog .gr .line")
    # Nobody knows anybody yet
    assert not g.locator("dialog >> text=¿Miramos atrás?").count()
    work = next(p["id"] for p in spanish() if p["level"] == 1)
    g.evaluate(
        """([work, scale]) => new Promise((ok) => { const r = indexedDB.open('backingtrainer'); r.onsuccess = () => { const t = r.result.transaction(['sessions', 'profiles'], 'readwrite');
          t.objectStore('profiles').getAll().onsuccess = (e) => { const profile = e.target.result[0].id;
            for (const [ago, piece] of [[4, work], [3, work], [2, work], [1, work], [1, scale]]) { const at = Date.now() - ago * 864e5;
              t.objectStore('sessions').add({ uid: `${piece}-${ago}`, profile, piece, title: piece, at, seconds: 60, rate: 1, from: 0, to: 7, completed: true, solo: false, loops: 0, accuracy: 0.9, rating: 'clean', takes: [] }) } };
          t.oncomplete = () => { r.result.close(); ok() } } })""",
        [work, "x.scale.G.major.1.legato"],
    )

    def three():
        "the three things, one after the other"
        g.click("dialog >> text=Empezar")
        for i in range(3):
            g.wait_for_selector(f"dialog >> text={i + 1}/3")
            if i:
                g.wait_for_selector("dialog .sys svg")
            fits(a, f"look-{i}")
            g.click("dialog .acts .btn.main:has-text('Grabar')")
            g.wait_for_selector("dialog .on")
            g.wait_for_timeout(300)
            g.evaluate("__play(71)")
            g.wait_for_selector("dialog .on .hot")
            g.wait_for_timeout(2600)
            g.evaluate("__play(0)")
            # The note ends by itself; the others too, a little later
            g.wait_for_selector("dialog .take", timeout=9000)
            assert "segundos" in g.inner_text("dialog .take")
            g.click("dialog >> text=Me quedo con esta")

    g.reload()
    g.wait_for_selector(".doors")
    talk(g, WHAT)
    g.click("dialog >> text=Vamos >> nth=0")
    fits(a, "look-intro")
    three()
    g.wait_for_selector("dialog >> text=Estas son las primeras")
    # It is heard
    g.click("dialog .take >> nth=0")
    g.wait_for_selector("dialog .take[aria-pressed=true]")
    a.wait("!document.querySelector('dialog .take[aria-pressed=true]')")
    g.fill("dialog textarea", "El principio")
    fits(a, "look-first")
    g.click("dialog >> text=Listo")
    g.wait_for_selector("dialog .gr >> text=Tú, antes")
    assert not g.locator("dialog >> text=¿Miramos atrás?").count()
    # A month later, beside each other
    g.evaluate("localStorage.shift = 29")
    g.reload()
    g.wait_for_selector(".doors")
    talk(g, WHAT)
    g.click("dialog .ask:has-text('¿Miramos atrás?') .btn")
    three()
    g.wait_for_selector("dialog >> text=¿Cuáles te gustan más?")
    assert g.locator("dialog .take").count() == 6
    g.click("dialog >> text=Se parecen")
    fits(a, "look-beside")
    g.click("dialog >> text=Listo")
    g.click("dialog >> text=Tú, antes")
    g.wait_for_selector("dialog .card >> nth=1")
    assert "El principio" in g.inner_text("dialog .card >> nth=1")
    fits(a, "look-past")
    g.click("dialog .card >> nth=1 >> .del")
    g.click("dialog .card >> nth=1 >> .del")
    a.wait("document.querySelectorAll('dialog .card').length === 1")
    g.click("dialog >> text=Listo")
    # And one may do without it
    g.evaluate("localStorage.shift = 60")
    g.reload()
    g.wait_for_selector(".doors")
    talk(g, WHAT)
    g.wait_for_selector("dialog >> text=¿Miramos atrás?")
    g.click("dialog [role=switch]:has-text('Mirar atrás cada mes')")
    a.wait("!document.querySelector('dialog .ask')")
    assert not a.errors, a.errors


def memory(a):
    "what went wrong on several days is remembered: a step of the class goes back to it, the teacher says how it went, and there is a notebook with what resists, what gets better and what is over"
    g = a.g
    a.flute()
    a.c.add_init_script("addEventListener('DOMContentLoaded', () => { " + MIC + " })")
    a.enter(teacher=True)
    g.wait_for_selector(".plan")
    g.set_viewport_size({"width": 360, "height": 740})
    assert not g.locator(".plan li.recall").count()
    talk(g, "¿Qué recuerdas de mí?")
    g.wait_for_selector("dialog .none")
    fits(a, "memory-empty")
    names = {p["id"]: p["title"] for p in spanish()}

    def day(ago, piece, bad, high=(9, 10)):
        "a time through, whole, some days ago"
        return {
            "piece": piece,
            "title": names[piece],
            "at": time.time() * 1000 - ago * 864e5,
            "seconds": 90,
            "rate": 0.8,
            "from": 0,
            "to": 7,
            "completed": True,
            "solo": False,
            "loops": 0,
            "accuracy": 0.85,
            "rating": "some",
            "takes": [
                {
                    "rate": 0.8,
                    "from": 0,
                    "to": 7,
                    "whole": True,
                    "at": 0,
                    "heard": {
                        "ok": 30 - len(bad),
                        "wrong": len(bad),
                        "missing": 0,
                        "doubt": 0,
                        "bad": {str(b): 1 for b in bad},
                        "at": {"high": [3]},
                        "by": {"high": list(high)},
                    },
                }
            ],
        }

    g.evaluate(
        PUT,
        [
            [
                *[day(d, "cumpleanos", [3, 4], (5, 10)) for d in (4, 3, 2)],
                day(9, "greensleeves", [1]),
                day(8, "greensleeves", [1]),
                day(7, "greensleeves", []),
                day(6, "greensleeves", []),
            ],
            [],
        ],
    )
    g.reload()
    g.wait_for_selector(".plan")
    assert g.locator(".plan li.recall").count() == 1
    talk(g, "¿Qué recuerdas de mí?")
    g.wait_for_selector("dialog .stuck .row")
    fits(a, "memory-notebook")
    said = g.inner_text("dialog .nb")
    assert "Cumpleaños" in said and "compases 4–5" in said, said
    assert "otas agudas" in said, said
    assert "Greensleeves" in g.inner_text("dialog .over"), said
    # Forgotten, and remembered again
    g.click("dialog .stuck >> text=Olvidar")
    a.wait("!document.querySelector('dialog .stuck .pl')")
    g.click("dialog .gone >> text=Deshacer")
    g.wait_for_selector("dialog .stuck .pl")
    g.keyboard.press("Escape")
    a.wait("!document.querySelector('dialog[open]')")
    # The step of the class goes to those bars, from the one before
    g.click(".plan li.recall .it")
    said = g.inner_text(".plan li.recall")
    assert "compases 3–5" in said and "Cumpleaños" in said, said
    time.sleep(0.4)
    a.shot("memory-class")
    g.click(".plan li.recall .more .btn >> nth=0")
    a.ready()
    if g.locator(".tips li").count():
        g.click(".tips .btn")
    while g.locator(".tour").count():
        g.click(".tour >> text=Entendido")
    assert g.evaluate("[...__stand.s.loop]") == [2, 4]
    # Whoever plays here is the guide, by the microphone: it has to be made first
    option(g, "guide")
    a.wait("__stand.e.hasSolo", 30)
    option(g, "ear")
    g.click("dialog [role=switch] >> nth=0")
    time.sleep(0.8)
    g.keyboard.press("Escape")
    a.wait("!document.querySelector('dialog[open]')")

    def lap(wrong):
        g.evaluate("__stand.play()")
        a.wait(
            "__stand.s.phase == 'playing' && __app.log[0]?.play > __app.ctx.currentTime - .4"
        )
        g.evaluate("x => __flute(x)", wrong)
        g.wait_for_selector(".live:has-text('Vuelta 2')", timeout=60000)
        time.sleep(0.8)
        g.evaluate("__stand.pause()")
        g.wait_for_selector(".ld", timeout=15000)
        a.wait("__stand.report()", 15)
        time.sleep(0.6)

    # Two of its five notes, a tone higher: slower. And then as it should be.
    lap({"2": 2, "4": 2})
    a.shot("memory-still")
    assert "Otra vez al" in g.inner_text(".ld .main"), g.inner_text(".ld")
    lap({})
    a.shot("memory-out")
    said = g.inner_text(".ld")
    assert "Ahí está" in said and "compases 4–5" in said, said
    assert "Seguir" in g.inner_text(".ld .main"), said
    g.click(".top [aria-label=Volver]")
    g.wait_for_selector(".plan")
    g.click("nav >> text=Progreso")
    g.click(".seg.top >> text=Memoria")
    g.wait_for_selector(".nb .better:has-text('Cumpleaños')")
    fits(a, "memory-progress")
    assert not a.errors, a.errors


def nursery(a):
    "children have a teacher too: large, aloud, and with one thing at a time; what comes next appears by itself, the notes are a game, and at the end there is a sticker"
    g = a.g
    # It begins two lessons before the first notes, which have their songs
    course, es = whole(FLUTE)
    ours = ["two-sounds", "hold-the-sound", "b-a-g"]
    for u in course["course"]:
        u["lessons"] = [i for i in u.get("lessons", ()) if i not in ours]
    unit = next(u for u in course["course"] if u["id"] == "three-notes")
    unit["lessons"] = ours
    course["course"].remove(unit)
    course["course"].insert(0, unit)
    a.flute(change=instead(course, es))
    g.set_viewport_size({"width": 360, "height": 740})
    g.goto(URL)
    g.click(".about .btn")
    g.fill("input[type=text]", "Leo")
    g.click("text=Siguiente")
    g.click(".op.two >> nth=1")
    g.click(".card1")
    g.wait_for_selector(".kc")
    says = lambda: g.inner_text(".kc .te p")
    assert "Leo" in says() and "Aurelia" in says(), says()
    assert g.locator("nav button").count() == 5
    fits(a, "nursery-home")
    own = {x["id"]: x for x in course["lessons"]}
    todo = unit["lessons"]

    def lesson():
        "one of them, page after page"
        g.click(".do")
        g.wait_for_selector(".ln .bar")
        for _ in range(30):
            if g.locator("footer.col").count():
                break
            g.click("footer .btn >> nth=-1")
            time.sleep(0.12)
        a.shot("nursery-lesson")
        g.click("footer .btn >> nth=-1")
        g.wait_for_selector(".kc")

    # Two things to be shown, and a game: there is no song until its notes have been taught
    n = g.locator(".way li").count()
    assert n == 3, n
    for k in range(2):
        assert g.locator(".way .ok").count() == k
        lesson()
    assert g.locator(".way .ok").count() == 2
    g.wait_for_selector(".do:has-text('Jugar')")
    a.shot("nursery-game")
    g.click("text=Otra cosa")
    g.wait_for_selector(".stk")
    time.sleep(1)
    fits(a, "nursery-sticker")
    first = g.get_attribute(".stk", "src")
    # Another class, at once, and as many as there are until the notes, and a song with them
    notes = todo.index(next(i for i in todo if own[i].get("notes")))
    classes = 1
    for k in range(2, notes + 1):
        if k % 2 == 0:
            if k > 2:
                g.wait_for_selector(".do:has-text('Jugar')")
                g.click("text=Otra cosa")
            g.click("text=¡Otra clase!")
            g.wait_for_selector(".do")
            classes += 1
        assert ("Hoy aprendemos" in says()) == (k == notes), (k, says())
        lesson()
    g.wait_for_selector(".do:has-text('A tocar')")
    fits(a, "nursery-song")
    g.click(".do")
    a.ready()
    assert a.st()["rate"] == 0.7
    assert "Tocar" in g.inner_text(".ad p")
    g.click(".ctl .main")
    a.wait("__stand.s.where && __stand.s.where.state == 'play'")
    time.sleep(1.5)
    g.evaluate("__stand.pause()")
    g.wait_for_selector(".ld:has-text('¿Seguimos?')")
    a.shot("nursery-stopped")
    g.evaluate("__stand.play(__stand.parsed().bars.at(-2).q)")
    g.wait_for_selector(".res", timeout=60000)
    time.sleep(1.4)
    a.shot("nursery-stars")
    assert "%" not in g.inner_text(".res"), "children get no figures"
    g.click(".res >> text=Seguir")
    g.wait_for_selector(".kc")
    # The game of the notes: a wrong one only goes pale
    g.wait_for_selector(".do")
    g.click(".do")
    g.wait_for_selector(".kq")
    by = {
        n: m for p in course["instrument"]["positions"] for n in p["notes"] for m in [p]
    }
    names = {71: "Si", 69: "La", 67: "Sol"}
    fits(a, "nursery-quiz")
    for k in range(5):
        a.wait(
            f"document.querySelectorAll('.row5 .on').length == {k} && !document.querySelector('.as .yes')",
            5,
        )
        kind = "fingers" if g.locator(".as.fingers").count() else "name"
        if k < 2:
            a.shot(f"nursery-quiz-{kind}")
        for i in range(g.locator(".as button").count()):
            g.locator(".as button").nth(i).click()
            # On a busy computer the next one is already there
            if g.evaluate(
                f"!!document.querySelector('.as .yes') || document.querySelectorAll('.row5 .on').length > {k}"
            ):
                break
    a.wait("document.querySelectorAll('.row5 .on').length == 5")
    g.click(".kq .main")
    g.wait_for_selector(".do:has-text('Jugar')")
    time.sleep(0.5)  # nobody reloads before it is written down
    g.reload()
    g.wait_for_selector(".do:has-text('Jugar')")
    g.click("text=Otra cosa")
    g.wait_for_selector(".stk")
    assert g.get_attribute(".stk", "src") != first
    g.click("text=Mis pegatinas")
    g.wait_for_selector(".al img")
    assert g.locator(".al img").count() == classes
    fits(a, "nursery-album")
    # She can be left out, as with grown-ups, and then there are the songs
    g.click("nav >> text=Ajustes")
    g.click("[role=switch]:has-text('Con profe')")
    g.click("nav >> text=Clase")
    g.wait_for_selector(".now .main")
    g.click("nav >> text=Canciones")
    g.wait_for_selector(".k")
    assert not a.errors, a.errors


def recorder():
    "another teacher, for another instrument, with hardly anything of their own: the drawings of Aurelia, two words and one unit"
    t = whole(FLUTE)[0]
    own = {
        "name": "Bruno",
        "says": "Easy tunes to play in class.",
        "voice": {"who": "man"},
        "instrument": {
            "id": "recorder",
            "name": "Recorder",
            "title": "Recorder",
            "low": 72,
            "high": 88,
        },
        "places": t["places"],
        "course": [
            {
                "id": "first-notes",
                "level": 1,
                "title": "The first notes",
                "aim": "You will play a whole tune.",
                "sound": ["x.long.G.major.5.tongued"],
                "technique": ["x.scale.G.major.5.legato"],
                "studies": [],
                "works": ["cumpleanos"],
            }
        ],
        "words": {"first": ["Good morning. Shall we play?"]},
    }
    es = {
        "Easy tunes to play in class.": "Melodías fáciles para tocar en clase.",
        "Recorder": "Flauta dulce",
        "The first notes": "Las primeras notas",
        "You will play a whole tune.": "Tocarás una melodía entera.",
        "Good morning. Shall we play?": "Buenos días. ¿Tocamos?",
    }
    out = {
        f"teacher/{k}": json.dumps(x).encode()
        for k, x in {"teacher.json": own, "es.json": es}.items()
    }
    drawn = ("face", "a", "e", "o", "lids", "hold", "hold2")
    for f in drawn:
        out[f"teacher/{f}.webp"] = (FLUTE / f"teacher/{f}.webp").read_bytes()
    lib = json.loads((FLUTE / "library.json").read_text("utf-8"))
    lib |= {
        "id": "brunorecorde",
        "name": "Bruno’s recorder",
        "revision": "b1",
        "teacher": {
            "name": "Bruno",
            "revision": "b1",
            "files": {k.split("/")[1]: len(x) for k, x in out.items()},
        },
    }
    index = json.loads((FLUTE / "index.json").read_text("utf-8"))
    index = {"pieces": index["pieces"][:1], "works": {}}
    lib["pieces"] = 1
    return out | {
        "library.json": json.dumps(lib).encode(),
        "index.json": json.dumps(index).encode(),
        "es.json": b"{}",
        "teacher/voice.mp3": b"",
    }


# Somebody who plays one note: __play(midi), or nothing
SOMEBODY = """addEventListener('DOMContentLoaded', () => { navigator.mediaDevices.getUserMedia = async () => { const c = __app.ctx, d = c.createMediaStreamDestination(), o = c.createOscillator(), v = c.createGain()
      o.type = 'triangle'; v.gain.value = 0; o.connect(v).connect(d); o.start(); const r = c.createOscillator(), y = c.createGain(); y.gain.value = 2e-4; r.connect(y).connect(d); r.start(); window.__play = m => { v.gain.value = m ? .3 : 0; if (m) o.frequency.value = 440 * 2 ** ((m - 69) / 12) }; window.__loud = (a, b, s) => { v.gain.setValueAtTime(a, c.currentTime); v.gain.exponentialRampToValueAtTime(b, c.currentTime + s) }; window.__track = d.stream.getTracks()[0]; return d.stream } })"""


def whole_class(a):
    "a subject explained from the beginning (6/8): real works, bars that are right or wrong, bars of one's own, and the way back to what was not understood"
    home = ROOT / "src/core/academy"
    course, said_in = (
        json.loads((home / f"{x}.json").read_text("utf-8")) for x in ("course", "es")
    )
    own = next(x for x in course["lessons"] if x["id"] == "two-big-beats")
    unit = {**course["units"][0], "lessons": [own["id"]]}
    a.academy({"units": [unit], "lessons": [own]}, said_in)
    es = said_in | {
        k.split("|", 1)[1]: v
        for k, v in said_in.items()
        if k.startswith(own["id"] + "|")
    }
    a.enter()
    g = a.g
    g.click("nav >> text=Clase")
    g.click(".ask .op")
    g.click("text=Este es mi curso")
    g.click(".now .main")
    said = lambda: g.inner_text(".pg .te .say p")
    answer = lambda x: g.click(f".ops button:has(span:text-is('{es[x]}'))")
    seen = set()
    for i, s in enumerate(own["steps"], 1):
        g.wait_for_function(
            "([n, s]) => document.querySelectorAll('.ln .bar .ok').length === n && document.querySelector('.pg .te p')?.textContent === s",
            arg=[i, es[s["says"]]],
        )
        kind = next(
            (k for k in ("work", "sort", "write", "recap") if k in s and k not in seen),
            None,
        )
        if kind == "sort" and "work" in s["sort"]["of"][0]:
            kind = None
        seen.add(kind)
        if kind:
            fits(a, f"class-{kind}")
        if kind == "work":
            g.click(".wk .btn")
            g.wait_for_selector(".li .on")
            g.wait_for_selector(".lf g.now")
        elif kind == "sort":
            q = s["sort"]
            for k, o in enumerate(q["of"]):
                right = q["say"][o["is"]]
                answer(next(x for x in q["say"] if x != right) if k == 1 else right)
                assert es[o["why"]] in said(), said()
                g.wait_for_selector(".fi b")
                g.click(".dg .acts .main")
            # The one that went wrong comes back
            answer(q["say"][q["of"][1]["is"]])
            g.click(".dg .acts .main")
            g.wait_for_selector("footer .main")
        elif kind == "write":
            put = lambda n: g.click(f".cells button >> nth={n}")
            put(1)
            put(1)
            assert "no se vería dónde cae el pie" in said(), said()
            put(0)
            put(4)
            assert "Sitio habría" in said() or "No cabe" in said(), said()
            put(2)
            put(4)
            assert "bien escrito" in said(), said()
            g.click(".acts .main")
            g.wait_for_selector("footer .main", timeout=30000)
        elif kind == "recap":
            for k, q in enumerate(s["recap"]):
                if not k:
                    answer(q["say"][1])
                    g.click("text=Volver a ver la explicación")
                    want = next(x for x in own["steps"] if x.get("id") == q["back"])
                    a.wait(
                        f"document.querySelector('.pg .te p')?.textContent == {json.dumps(es[want['says']])}"
                    )
                    g.click("text=Volver a la pregunta")
                answer(q["say"][0])
                g.click(".dg > .main")
            g.wait_for_selector("footer .main")
        g.click("footer .btn >> nth=-1")
    g.wait_for_selector("footer.col")
    assert seen >= {"work", "sort", "write", "recap"}, seen


def lesson(a):
    "the instrument itself: a lesson before the class, page after page; the notes that one plays into the microphone; the map of all of them, and the position from the score"
    g = a.g
    # Two lessons without notes, and the one of the first three
    course, es = whole(FLUTE)
    ours = ["two-sounds", "hold-the-sound", "b-a-g"]
    for u in course["course"]:
        u["lessons"] = [i for i in u.get("lessons", ()) if i not in ours]
    course["course"][0]["lessons"] = ours
    a.flute(change=instead(course, es))
    a.c.add_init_script(SOMEBODY)
    g.set_viewport_size({"width": 360, "height": 740})
    g.goto(URL)
    g.click(".about .btn")
    g.fill("input[type=text]", "Ana")
    g.click("text=Siguiente")
    g.click(".op.two >> nth=0")
    g.click("text=20 min")
    g.click(".card1")
    g.click(".prof")
    g.click("text=Todavía no sé leer")
    g.click("text=Conocer a Aurelia")
    g.click("text=Estoy empezando")
    g.click("text=Este es mi sitio")
    g.click("text=De momento no")
    g.click(".btn:has-text('Empezamos')")
    g.wait_for_selector(".plan li.lesson")
    own = {x["id"]: x for x in course["lessons"]}
    first = [own[i] for i in course["course"][0]["lessons"]]
    only_hers(a)
    title = lambda: lesson_of(g)
    assert title() == es[first[0]["title"]], title()
    fits(a, "lesson-class")
    ahead = "footer .btn >> nth=-1"

    # A lesson without notes: what she says, and the end. One goes to the next from there, or goes out
    g.click(".tea .go")
    for i, s in enumerate(first[0]["steps"]):
        a.wait(
            f"document.querySelector('.pg .te p')?.innerText == {json.dumps(es[s['says']])}"
        )
        if not i:
            fits(a, "lesson-step")
        # What may go wrong has its button there, and she answers
        for h in s.get("help", ()):
            fits(a, "lesson-help")
            g.click(f".pg .help >> text={es[h['if']]}")
            a.wait(
                f"document.querySelector('.pg .te p')?.innerText == {json.dumps(es[h['do']])}"
            )
        g.click(ahead)
    fits(a, "lesson-end")
    g.click("footer .main")
    a.wait(
        f"document.querySelector('h1').innerText == {json.dumps(es[first[1]['title']])}"
    )
    g.click("header .btn")
    g.wait_for_selector(".plan li.lesson")
    assert title() == es[first[1]["title"]], (
        "the first one is done, the second one was left half way"
    )
    # What one knows already is not told
    while "notes" not in (now := next(x for x in first if es[x["title"]] == title())):
        known(g)

    # The first three notes: the position, how it sounds, and whether it comes out
    g.click(".tea .go")
    for _ in now["steps"]:
        g.click(ahead)
    names = ["Si", "La", "Sol"]
    for k, n in enumerate(names):
        a.wait(f"document.querySelector('.nc h2')?.innerText == '{n}'")
        assert g.locator(".nc svg").count() >= 2 and "Mano izquierda" in g.inner_text(
            ".nc"
        )
        if not k:
            fits(a, "lesson-note")
            g.click("text=Oírla")
            g.click("text=Probarla")
            g.wait_for_selector(".hear")
            time.sleep(2.4)  # while it sounds, it is not listening
        g.evaluate(f"__play({now['notes'][k] + (2 if not k else 0)})")
        if not k:
            a.wait(
                "document.querySelector('.hear').innerText.includes('Do')"
            )  # another one
            assert not g.locator(".hear.got").count()
            g.evaluate(f"__play({now['notes'][k] + 12})")
            a.wait("document.querySelector('.hear').innerText.includes('octava')")
            g.evaluate(f"__play({now['notes'][k]})")
        g.wait_for_selector(".hear.got")
        g.evaluate("__play(0)")
        g.click(ahead)
    # And without looking: the ones that come out go by themselves
    total = int(g.inner_text(".kick").split()[-1])
    assert total >= 6
    back = {n: m for n, m in zip(names, now["notes"])}
    fits(a, "lesson-quiz")
    g.click("text=Ver la posición")
    g.wait_for_selector(".nc .tip")
    for i in range(total):
        a.wait(f"document.querySelector('.kick')?.innerText.includes(': {i + 1} ')", 6)
        g.evaluate(f"__play({back[g.inner_text('.nc h2')]})")
        g.wait_for_selector(".hear.got")
        g.evaluate("__play(0)")
    g.wait_for_selector("footer.col")
    assert g.evaluate("__track.readyState") == "live"
    g.click("footer .btn >> nth=-1")
    g.wait_for_selector(".plan")
    a.wait("__track.readyState == 'ended'")

    # The map: three notes known. The lesson of another one is there, and nothing is closed
    by_oneself(g, "Sus notas, una")
    g.wait_for_selector(".oct")
    notes = {n for p in course["instrument"]["positions"] for n in p["notes"]}
    assert (g.locator(".oct button").count(), g.locator(".oct .ok").count()) == (
        len(notes),
        3,
    )
    fits(a, "lesson-map")
    g.click(".oct button[aria-label^='Fa♯5']")
    a.wait("document.querySelector('.ex h2')?.innerText == 'Fa♯5'")
    fits(a, "lesson-explorer")
    # In three dimensions: it is turned, seen from behind, and its keys are pressed as those of the drawing
    if (Path(FLUTE) / "teacher/model.glb").exists():
        g.click("text=Verlo en 3D")
        g.wait_for_selector(".cv.here", timeout=20000)
        # Two hands hold it, if one wants them
        a.wait(
            "performance.getEntriesByType('resource').some((x) => /hand-.*glb/.test(x.name))"
        )
        time.sleep(1)
        fits(a, "lesson-solid")
        held = g.locator(".cv canvas").screenshot()
        g.click(".ex .chips >> text=Con manos")
        time.sleep(0.5)
        assert g.locator(".cv canvas").screenshot() != held, "the hands do not go"
        g.click(".ex .chips >> text=Con manos")
        time.sleep(0.5)
        g.click("text=Por detrás")
        g.click(".zoom")
        g.click("text=Desde arriba")
        g.click(".zoom")
        time.sleep(0.8)
        x, y, w, h = (
            g.locator(".cv canvas").bounding_box()[k]
            for k in ("x", "y", "width", "height")
        )
        said = "document.querySelector('.ex .nt').innerText"
        was = g.evaluate(said)
        for k in range(12):  # along the tube, until a key answers
            g.mouse.click(x + w * (0.2 + 0.05 * k), y + h * (0.8 - 0.05 * k))
            if g.evaluate(said) != was:
                break
        assert g.evaluate(said) != was, "no key of the model answers"
        g.click(".ex .chips >> text=Dibujo")
        g.click(".oct button[aria-label^='Fa♯5']")
        a.wait("document.querySelector('.ex h2')?.innerText == 'Fa♯5'")
    down = "[...document.querySelectorAll('.ex [data-part].on')].map(x => x.dataset.part).sort().join()"
    chips = g.locator(".ex .chips >> nth=0 >> .chip")
    assert chips.count() == 2, "two fingerings"
    was = g.evaluate(down)
    chips.nth(1).click()
    a.wait(f"{down} != {json.dumps(was)}")
    # And the other way round: the keys say which note it is
    chips.nth(0).click()
    a.wait(f"{down} == {json.dumps(was)}")
    key = was.split(",")[-1]
    for shown in ("?", "Fa♯5"):
        g.click(f".ex [data-part='{key}']", force=True)
        a.wait(
            f"document.querySelector('.ex .nt').innerText.trim().replace(/\\s/g, '') {'!=' if shown == '?' else '=='} 'Fa♯5'"
        )
    g.click(".ex >> text=/^Lección: /")
    a.wait("!document.querySelector('.ex') && document.querySelector('.bar')")
    g.click("header .btn")
    g.wait_for_selector(".plan")
    g.reload()
    g.wait_for_selector(".plan")
    assert g.locator(".plan li.lesson.ok").count() == 2, "they are kept"

    # From the score, with the pencil of the fingers
    g.click("nav >> text=Biblioteca")
    g.set_viewport_size({"width": 820, "height": 1180})
    a.open("Cumpleaños")
    option(g, "pencil")
    g.click('.tray [aria-label="Digitación"]')
    x, y, _ = head(a, 0)
    g.mouse.click(x, y)
    g.click(".tray >> text=Ver la posición")
    g.wait_for_selector("dialog .nc .tip")
    fits(a, "lesson-pencil")
    assert not a.errors, a.errors


def byear(a):
    "the games by ear: the teacher plays a little tune and it comes back, with a microphone or without; and an invented answer that comes home"
    g = a.g
    a.flute()
    a.c.add_init_script(SOMEBODY)
    a.c.add_init_script("Math.random = () => .3")  # always the same tune
    g.set_viewport_size({"width": 360, "height": 740})
    a.enter(teacher=True)
    g.wait_for_selector(".plan")
    by_oneself(g, "El eco")
    g.wait_for_selector(".be")
    fits(a, "echo-ready")
    turn = lambda: g.wait_for_selector(".hear:has-text('Te toca')", timeout=15000)
    said = lambda x: a.wait(
        f"document.querySelector('.be .te p').innerText.includes({json.dumps(x)})", 8
    )

    # Without a microphone: it plays, it can be shown, and one says that it came out
    g.click(".be .main")
    g.wait_for_selector(".row1 .lit")
    fits(a, "echo-hers")
    turn()
    assert g.locator(".row1 i").count() == 3 and not g.inner_text(".row1").strip()
    g.click("text=Enséñamela")
    names = g.locator(".row1 i").all_inner_texts()
    assert all(names)
    fits(a, "echo-shown")
    g.click("text=Me ha salido")
    said("Eso es")

    # With it: what comes back is painted; what does not is only higher or lower, and in another octave it counts
    g.click("text=Escúchame")
    step = {"Do": 0, "Re": 2, "Mi": 4, "Fa": 5, "Sol": 7, "La": 9, "Si": 11}
    height = lambda n: (
        60 + step[n[:-1] if n[-1] in "♯♭" else n] + (n[-1] == "♯") - (n[-1] == "♭")
    )

    def play(l, off=0):
        for i, n in enumerate(l):
            g.evaluate(f"__play({height(n) + 12 + off})")
            time.sleep(0.32)
            g.evaluate("__play(0)")
            time.sleep(0.12)

    g.click("text=Otro eco")
    turn()
    g.evaluate(f"__play({height(names[0]) + 11})")
    g.wait_for_selector(".hear:has-text('Un poco más arriba')")
    g.evaluate("__play(0)")
    play(names)
    said("la has encontrado")
    assert g.locator(".row1 .on").count() == 3
    fits(a, "echo-done")
    for words in ("Igual que la mía", "Dos seguidas"):
        g.click("text=Otro eco")
        turn()
        play(names)
        said(words)
    assert "4 notas" in g.inner_text(".len")
    g.click('[aria-label="Más corta"]')
    a.wait("document.querySelector('.len').innerText.includes('3 notas')")

    # The notes of the game have their card, and what is played there is not an echo
    turn()
    g.click(".nt >> nth=0")
    g.wait_for_selector("dialog .nc")
    g.keyboard.press("Escape")
    a.wait("!document.querySelector('dialog[open]')")
    g.click("header .btn")
    a.wait("__track.readyState == 'ended'")

    # A question, and an answer that does not end until it comes home
    by_oneself(g, "Sus notas, una")
    fits(a, "echo-map")
    g.click("text=Pregunta y respuesta")
    g.click("text=Escúchame")
    g.click(".be .main")
    turn()
    home = g.inner_text(".nt.home")
    other = next(x for x in g.locator(".nt:not(.home)").all_inner_texts() if x != home)
    play([other, home, other])
    g.wait_for_selector(f".hear:has-text('La nota de reposo es {home}')")
    fits(a, "answer-air")
    play([other, home])
    said("Ha vuelto a la nota de reposo")
    assert g.locator(".mine .on").count() == 5
    fits(a, "answer-done")
    g.click("text=Oírnos a los dos")
    g.wait_for_selector(".mine .lit", timeout=15000)
    assert not a.errors, a.errors


def theory(a):
    "the class of the head of the academy, for whoever has no teacher: where to begin, a lesson on the keyboard, the road, the exam of the grade, and a copy"
    g = a.g
    step = lambda n: {"says": f"Page {n}.", "show": {"press": ["k60"]}}
    lesson = lambda id: {"id": id, "title": f"The {id}", "steps": [step(1)]}
    unit = lambda id, grade, *l: {
        "id": id,
        "grade": grade,
        "title": f"Unit {id}",
        "aim": "An aim.",
        "lessons": l,
        "drill": {"subject": "rhythm", "grade": grade},
    }
    course = {
        "units": [
            unit("a", 1, "one", "two"),
            unit("b", 2, "three"),
            {**unit("c", 3, "four"), "needs": ["a", "b"]},
        ],
        "lessons": [lesson(x) for x in ("one", "two", "three", "four")],
    }
    course["lessons"][0]["steps"] = [
        {"says": "Find the C.", "find": {"notes": [60]}},
        {"says": "Now read it.", "place": {"notes": [64], "on": "keys"}},
        {"says": "Look.", "staff": {"music": "C4 E4 G4", "names": True}},
    ]
    a.academy(course, {"Find the C.": "Busca el Do.", "The one": "La primera"})
    g.set_viewport_size({"width": 360, "height": 740})
    a.enter()
    g.click("nav >> text=Clase")
    g.wait_for_selector(".ask .op")
    assert g.locator(".ask .op").count() == 5
    g.click(".ask .op >> nth=0")
    fits(a, "theory-start")
    g.click("text=Este es mi curso")
    a.wait("document.querySelector('.now h2')?.innerText == 'Unit a'")
    fits(a, "theory")
    g.click(".now .main")
    says = lambda x: a.wait(f"document.querySelector('.pg .te p')?.innerText == '{x}'")

    def key(n):
        k = g.locator(f".touch [data-part=k{n}]").first
        k.dispatch_event("focus")
        k.press("Enter")

    def on():
        a.wait(
            "document.querySelector('footer .btn:last-child').innerText == 'Siguiente'"
        )
        g.click("footer .btn >> nth=-1")

    says("Busca el Do.")
    fits(a, "theory-find")
    key(62)
    says("Eso es Re. Busca Do.")
    key(60)
    on()
    says("Now read it.")
    key(64)
    on()
    says("Look.")
    fits(a, "theory-staff")
    g.click("footer .btn >> nth=-1")
    g.click(".btn:has-text('Siguiente: The two')")
    says("Page 1.")
    g.click("footer .btn >> nth=-1")
    # The course is over: what comes next, and its exam
    g.wait_for_selector(".btn:has-text('Siguiente: The three')")
    g.click("footer >> text=Terminar")
    a.wait("document.querySelector('.now h2')?.innerText == 'Unit b'")
    g.click(".btn:has-text('Vamos a ver')")
    g.wait_for_selector("h1:has-text('El examen del curso 1')")
    g.go_back()
    g.click(".btn:has-text('Otro día')")
    # Straight to what one wants: a unit from the road, passed by hand, and another one to go on from
    g.click(".road .seg button >> nth=2")
    g.click(".road .row:has-text('Unit c')")
    # What it needs: the one that was seen here is ticked, and the other one is asked about
    g.wait_for_selector(".tk[aria-checked=true][disabled]:has-text('Unit a')")
    fits(a, "theory-unit")
    g.click(".tk[aria-checked=false]:has-text('Unit b')")
    g.wait_for_selector(".tk[aria-checked=true]:has-text('Me dijiste que lo sabes')")
    g.click(".btn.main:has-text('Empezar')")
    says("Page 1.")
    g.go_back()
    g.click(".nd >> nth=1 >> .btn")
    g.wait_for_selector("h1:has-text('Unit b')")
    g.click("text=The three")
    says("Page 1.")
    g.go_back()
    g.wait_for_selector("h1:has-text('Unit b')")  # back to the topic it was opened from
    g.go_back()
    g.go_back()
    a.wait("document.querySelector('.now h2')?.innerText == 'Unit c'")
    g.click("text=Preguntas de esta unidad")
    g.wait_for_selector("h1:has-text('Grado 3')")
    # It is there the next day
    g.reload()
    g.click("nav >> text=Clase")
    a.wait("document.querySelector('.now h2')?.innerText == 'Unit c'")
    kept = g.evaluate(
        """() => new Promise(ok => { const r = indexedDB.open('backingtrainer'); r.onsuccess = () => {
          const q = r.result.transaction('profiles').objectStore('profiles').getAll(); q.onsuccess = () => ok(q.result[0].academy) } })"""
    )
    assert kept.pop("day") > 20000
    assert kept == {"from": "a", "lessons": ["one", "two"], "known": ["b"]}, kept
    # A child is not asked, and has fewer things
    g.click("nav >> text=Ajustes")
    g.click('[role=switch]:has-text("Modo infantil")')
    g.click("nav >> text=Clase")
    g.wait_for_selector(".now .main")
    assert not g.locator(".kick svg, .now .dim").count()
    fits(a, "theory-kids")
    # In English, with the words of the course as they were written
    assert not a.errors, a.errors


def score(a):
    "a score that is read with a finger is open, and waits"
    a.wait("window.__stand && __stand.s.phase === 'ready' && !__stand.result()")


def key(g, pc):
    "a key of the small keyboard"
    g.evaluate(
        """pc => {
          const white = [0, 2, 4, 5, 7, 9, 11].indexOf(pc), black = [1, 3, 6, 8, 10].indexOf(pc),
            el = white < 0 ? document.querySelectorAll('.ok .b')[black] : document.querySelectorAll('.ok .w')[white];
          el.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }));
        }""",
        pc % 12,
    )


def tap(a, miss=0):
    """The rhythm of the score, in time; one of each `miss` notes is left out"""
    g = a.g
    g.click(".desk .pad")
    a.wait("!!__stand.want()")
    g.evaluate(
        """miss => {
          const t = __stand.want(), el = document.querySelector('.desk .pad'), box = el.getBoundingClientRect();
          const go = (type, at) => setTimeout(() => el.dispatchEvent(new PointerEvent(type, { bubbles: true, pointerId: 1, clientX: box.left + 40, clientY: box.top + 40 })), at - performance.now());
          t.want.forEach(([at, long], i) => {
            if (miss && i % miss === miss - 1) return;
            go('pointerdown', t.from + at * 1000); go('pointerup', t.from + (at + long * 0.8) * 1000);
          });
        }""",
        miss,
    )


def training(a):
    "the training of reading and rhythm: a whole score read on the keyboard, what resisted, and what a rung opens on the instrument"
    g = a.g
    g.set_viewport_size({"width": 360, "height": 740})
    a.enter()
    g.click("nav >> text=Clase")
    g.click(".ask .op >> nth=0")
    g.click("text=Este es mi curso")
    g.click("text=Lectura y ritmo, cada día")
    g.wait_for_selector(".tr .cl")
    fits(a, "training")

    def read(slips=0):
        """All the notes of the score, as whoever knows how to read, but for some at the beginning"""
        score(a)
        for i, n in enumerate(
            g.evaluate(
                "[...new Map(__stand.info().solo.map(n => [n[0], n[2]])).values()]"
            )
        ):
            if i < slips:
                key(g, n + 1)
                g.wait_for_selector(".ok button.no .x")
                key(g, n + 1)
                g.wait_for_selector(".ok .lit")
            key(g, n)
            if not i:
                a.wait("__stand.s.phase === 'playing'")
            if i < slips:
                # Put right: green on the keyboard, and on the page
                g.wait_for_selector(".ok button.yes")
                assert not g.locator(".stand g.h-no").count()
                assert g.locator(".stand g.h-good").count(), i
        g.wait_for_selector(".td")

    # What is new, and then a whole score, that waits for each note and does not say its name
    g.click(".now >> nth=1 >> text=Practicar")
    g.wait_for_selector(".fr .mu svg.definition-scale")
    fits(a, "training-new")
    g.click("text=A la partitura")
    g.wait_for_selector(".desk .ok .w")
    score(a)
    assert not g.locator(".stand .tag").count()
    fits(a, "training-read")
    read(5)
    fits(a, "training-told")
    r = g.evaluate("__stand.result()")
    assert (r["ok"], len(r["bad"])) == (r["of"] - 5, 5), r
    assert g.locator(".stand g.h-no").count() == 5
    g.click(".td .btn:has-text('Los compases que se resistieron')")
    a.wait("__stand.s.phase === 'playing' && __stand.s.loop")
    for n in g.evaluate(
        "(([a, z]) => __stand.info().solo.filter(n => n[0] >= __stand.parsed().bars[a].q && n[0] < __stand.parsed().bars[z].end).map(n => n[2]))(__stand.s.loop)"
    ):
        key(g, n)
    g.wait_for_selector("text=Ahora sí salen")
    g.click(".td .btn:has-text('La partitura entera')")
    a.wait("__stand.s.phase === 'playing' && !__stand.s.loop")
    for n in g.evaluate("__stand.info().solo.map(n => n[2])"):
        key(g, n)
    g.wait_for_selector("text=Una página limpia")
    kept = a.db("profiles")[0]["academy"]["climbs"]["reading"]
    assert (kept["at"], kept["clean"], kept["days"], kept["today"]) == (1, 2, 1, 2), (
        kept
    )
    first = g.evaluate("__stand.info().id")
    g.click(".td .btn:has-text('Otra partitura')")
    a.wait(f"window.__stand && __stand.info() && __stand.info().id !== '{first}'")
    score(a)
    g.go_back()
    # Whoever knows it already goes up with one page
    g.wait_for_selector(".fr, .rg, .tr")
    for _ in range(5):
        if g.locator(".tr").count():
            break
        g.go_back()
        time.sleep(1)
    g.click(".now >> nth=1 >> text=Ver el escalón")
    g.click("text=ponme a prueba")
    g.wait_for_selector(".desk .ok .w")
    read()
    g.wait_for_selector("text=Te lo sabías")
    g.click("text=Siguiente: Hasta el re")
    g.wait_for_selector("h1:has-text('Hasta el re')")
    # The same thing, on the instrument
    g.click("text=El estudio de hoy")
    g.wait_for_selector("h1:has-text('Hasta el re')")
    g.click(".btn.main >> nth=0")
    g.wait_for_selector(".stand svg.definition-scale", timeout=20000)
    assert not g.locator(".desk").count()
    g.go_back()
    g.go_back()
    while not g.locator(".tr").count():
        g.go_back()
        time.sleep(0.4)
    assert not a.errors, a.errors


def course(a):
    "the exam that gives a whole course to whoever knows it already: what is written, what is heard, whole scores, the questions, and its certificate"
    g = a.g
    a.c.add_init_script(
        """const r = Math.random; let a = 0
        window.__dice = (x) => { a = x; Math.random = x ? () => (a = (a * 16807) % 2147483647) / 2147483647 : r }"""
    )
    g.set_viewport_size({"width": 360, "height": 740})
    a.enter()
    g.click("nav >> text=Clase")
    g.click(".ask .op >> nth=1")
    fits(a, "course-choose")
    g.click("text=Prefiero demostrarlo")
    g.wait_for_selector("h1:has-text('El examen del curso 1')")
    fits(a, "course-door")
    part = lambda i: g.click(f".ls .row >> nth={i}")
    exams = lambda: a.db("profiles")[0]["exams"]

    def paper(what, wrong=False):
        """Everything as it was asked, but for what is wrong on purpose"""
        g.click(".btn:has-text('Empezar'), .btn:has-text('Repetirlo')")
        i = 0
        while not g.locator(".tot").count():
            i += 1
            if i < 3 and not wrong:
                fits(a, f"course-{what}-{i}")
            t = g.evaluate("__paper.task()")
            g.evaluate(
                "x => __paper.write(x)",
                t["rhythm"]["bars"]
                if t["is"] == "beat"
                else ["A4"] * len(t["notes"])
                if wrong
                else t["notes"],
            )
            g.click("footer .main")
            time.sleep(0.1)

    # With the finger on the stave, and with the buttons
    part(1)
    g.click(".btn:has-text('Empezar')")
    box = g.locator(".sp svg").first.bounding_box()
    g.mouse.click(box["x"] + box["width"] * 0.45, box["y"] + box["height"] * 0.5)
    a.wait("document.querySelectorAll('.sp ellipse').length === 1")
    g.click("[aria-label='La nota siguiente']")
    g.click("[aria-label='Un sitio más arriba']")
    a.wait("document.querySelectorAll('.sp ellipse').length === 2")
    g.go_back()
    part(1)
    paper("writing", wrong=True)
    fits(a, "course-failed")
    assert not exams()["course.1.writing"].get("at")
    paper("writing")
    g.wait_for_selector("text=¡Aprobada!")
    g.click(".btn.main:has-text('Seguir')")
    part(2)
    paper("dictation")
    g.wait_for_selector("text=¡Aprobada!")
    g.click(".btn.main:has-text('Seguir')")
    kept = exams()
    assert all(kept[f"course.1.{x}"]["at"] for x in ("writing", "dictation")), kept

    # Whole scores: one is failed, and it is another one the next time
    def read(slips=0):
        score(a)
        g.click(".mn1")
        assert not g.locator("dialog .loop").count()
        g.keyboard.press("Escape")
        g.wait_for_selector("dialog", state="detached")
        for i, n in enumerate(g.evaluate("__stand.info().solo.map(n => n[2])")):
            if i < slips:
                key(g, n + 1)
            key(g, n)
            if not i:
                a.wait("__stand.s.phase === 'playing'")
        g.wait_for_selector(".td")

    part(3)
    read(20)
    fits(a, "course-read")
    first = g.evaluate("__stand.info().id")
    g.click(".td .btn.main")
    a.wait(f"window.__stand && __stand.info() && __stand.info().id !== '{first}'")
    read()
    g.click(".td .btn.main")
    part(4)
    read()
    g.click(".td .btn.main")
    part(5)
    g.wait_for_selector(".desk .pad")
    score(a)
    tap(a)
    g.wait_for_selector(".td", timeout=110000)
    fits(a, "course-rhythm")
    r = g.evaluate("__stand.result()")
    assert r["ok"] / r["of"] > 0.9, r
    g.click(".td .btn.main")
    g.wait_for_selector("text=Llevas 5 de 7 partes")
    # The other rhythm is the same thing again: it is taken as done
    g.evaluate(
        """() => new Promise(ok => { const r = indexedDB.open('backingtrainer'); r.onsuccess = () => {
          const s = r.result.transaction('profiles', 'readwrite').objectStore('profiles'), q = s.getAll();
          q.onsuccess = () => { const p = q.result[0]; p.exams['course.1.rhythm.2'] = p.exams['course.1.rhythm.1']; s.put(p).onsuccess = ok } } })"""
    )
    g.reload()
    g.click("nav >> text=Clase")
    g.click(".ask .op >> nth=1")
    g.click("text=Prefiero demostrarlo")
    g.wait_for_selector("text=Llevas 6 de 7 partes")

    def questions(answers=None):
        # In one go, or whatever moves on the page would throw the dice in between
        g.evaluate(
            """x => { const b = [...document.querySelectorAll('.acts .btn')].find(b => b.innerText.includes(x));
            __dice(7); b.click(); __dice(0) }""",
            "Repetirlo" if answers else "Empezar",
        )
        i = 0
        while not g.locator(".mark").count():
            i += 1
            a.wait(
                f"document.querySelector('.mark') || document.querySelector('.cnt')?.innerText.startsWith('{i}/')"
            )
            if g.locator(".mark").count():
                break
            if answers and i <= len(answers) and answers[i - 1] is not None:
                g.click(f".op >> nth={answers[i - 1]}")
            g.click("footer .btn:visible >> nth=-1")
        return i - 1

    part(0)
    fits(a, "course-questions")
    n = questions()
    assert n >= 22, n
    right = g.evaluate(
        "[...document.querySelectorAll('.qu')].map(q => { const i = [...q.querySelectorAll('.op')].findIndex(o => o.matches('.ok')); return i < 0 ? null : i })"
    )
    questions(right)
    g.wait_for_selector("text=el curso 1 es tuyo")
    fits(a, "course-over")
    kept = a.db("profiles")[0]
    assert kept["exams"]["course.1.theory"].get("at"), (
        g.inner_text(".mark"),
        right,
    )
    assert kept["academy"]["climbs"]["reading"]["at"] > 1, kept["academy"]
    # The course is given: its certificate, and the class goes on with the next one
    g.go_back()
    g.click("text=Tu certificado")
    g.wait_for_selector(".ce img")
    fits(a, "course-certificate")
    g.reload()
    g.click("nav >> text=Clase")
    g.wait_for_selector(".now .kick:has-text('Curso 2')")
    fits(a, "course-class")
    assert not a.errors, a.errors


def drumming(a):
    "the rhythm of a whole score on the drum: what resisted goes round until it comes out; and a work of the catalogue with its band, that is read and not played"
    g = a.g
    g.set_viewport_size({"width": 360, "height": 740})
    a.enter()
    g.click("nav >> text=Clase")
    g.click(".ask .op >> nth=0")
    g.click("text=Este es mi curso")
    g.click("text=Lectura y ritmo, cada día")
    # On the drum, with the metronome, and the bars that resisted go round until they come out
    g.click(".now >> nth=0 >> text=Practicar")
    g.wait_for_selector(".ws b")
    fits(a, "training-figure")
    g.click("text=A la partitura")
    g.wait_for_selector(".desk .pad")
    score(a)
    fits(a, "training-drum")
    tap(a, 3)
    g.wait_for_selector(
        ".td", timeout=200000
    )  # which score it is changes with the day, and some are long
    r = g.evaluate("__stand.result()")
    assert abs(r["ok"] / r["of"] - 2 / 3) < 0.08 and not r["extra"], r
    kept = a.db("profiles")[0]["academy"]["climbs"]["rhythm"]
    assert (kept["clean"], kept["today"]) == (0, 1), kept
    g.click(".td .btn:has-text('Los compases que se resistieron')")
    a.wait("__stand.s.phase === 'playing' && __stand.s.loop && !!__stand.want()")
    g.click(".live button")
    a.wait("__stand.s.phase === 'ready'")
    # A work of the catalogue, from its page: with its band, left in the middle
    g.goto(URL)
    g.wait_for_selector("nav")
    a.open("Greensleeves", stand=False)
    g.click("text=Su ritmo, en el tambor")
    g.wait_for_selector(".desk .pad")
    score(a)
    tap(a)
    a.wait("__stand.s.q > 20", 40000)
    g.click(".live button")
    g.wait_for_selector(".td")
    r = g.evaluate("__stand.result()")
    assert r["of"] > 8 and r["ok"] / r["of"] > 0.9, r
    assert g.evaluate("__stand.s.rate") <= 1
    g.click(".td .btn:has-text('Ahora sus notas')")
    g.wait_for_selector(".desk .ok .w")
    g.go_back()
    g.go_back()
    assert not a.db("sessions"), "reading is not playing"
    assert not a.errors, a.errors


def doing(a):
    "a lesson that is done and not read: hands, keys to touch, a tune in three times, air, rhythm, questions, cards, a list, and the stave"
    g = a.g
    site = FLUTE.parent.parent / "tutti-melodica/site"
    script = whole(site)[0]
    hand = {"right": ["g4", "a4", "b4", "c5", "d5"]}
    steps = [
        {"says": "Look.", "show": {"press": ["g4"]}},
        {"says": "Which one is it?", "finger": {"hand": "right", "ask": [1, 3, 1]}},
        {"says": "Find them.", "find": {"notes": [67, 69]}},
        {"says": "Two of them.", "find": {"parts": ["fs4", "gs4"], "any": True}},
        {"says": "Alone.", "find": {"notes": [71], "hidden": True}},
        {"says": "By oneself.", "blow": {"seconds": 1, "times": 1}},
        {"says": "A tune.", "tune": {"music": "G4 A4 B4:2", "bpm": 160}},
        {"says": "Blow.", "blow": {"seconds": 1, "times": 2}},
        {"says": "Clap.", "clap": {"music": "C5 C5:0.5 C5:0.5 C5:2", "bpm": 120}},
        {
            "says": "Say.",
            "ask": {
                "ask": "Which one?",
                "say": ["This one", "That one"],
                "why": "Because.",
            },
        },
        {
            "says": "Put them in order.",
            "order": [
                {"says": "Card one"},
                {"says": "Card two"},
                {"says": "Card three"},
            ],
        },
        {"says": "Look at yourself.", "check": ["My back", "My hand"]},
        {"says": "Read.", "staff": {"music": "G4 A4 B4", "names": True}},
        {"says": "Where do they live?", "place": {"notes": [67, 74]}},
        {"says": "Read and touch.", "place": {"notes": [67], "on": "keys"}},
        {"says": "Questions.", "drill": {"subject": "theory", "grade": 1, "long": 2}},
        {
            "says": "Which bar?",
            "spot": {
                "of": [
                    {
                        "music": "G4 A4 | B4 G4",
                        "heard": "G4 A4 | B4 A4",
                        "meter": [2, 4],
                        "bpm": 200,
                        "why": "It ends higher.",
                    },
                    {
                        "music": "G4 A4 B4 | G4 G4",
                        "bars": [1],
                        "meter": [2, 4],
                        "why": "Three.",
                    },
                ]
            },
        },
        {
            "says": "Where do they go?",
            "lines": {
                "music": "G4 A4 | B4:0.5 A4:0.5 r | G4:2",
                "meter": [2, 4],
                "bpm": 200,
            },
        },
        {
            "says": "Both.",
            "both": {
                "music": "G4 G4:0.5 G4:0.5 | G4 G4",
                "meter": [2, 4],
                "bpm": 100,
            },
        },
        {"says": "Louder.", "blow": {"seconds": 2, "times": 2, "shape": "grow"}},
        {
            "says": "In its place.",
            "blow": {"seconds": 1, "times": 2, "note": 67, "tuned": True},
        },
        {"says": "At sight.", "tune": {"music": "G4 A4", "unheard": True}},
        {"says": "By ear.", "tune": {"music": "A4 G4", "bpm": 200, "copy": True}},
    ]
    first = script["course"][0]["lessons"][0]
    next(x for x in script["lessons"] if x["id"] == first).update(
        steps=steps, hands=hand
    )
    body = json.dumps(script).encode()
    lib = json.loads((site / "library.json").read_text("utf-8"))
    lib["teacher"]["files"]["teacher.json"] = len(body)
    a.flute()
    a.flute(
        "https://tutti-academy.github.io/tutti-melodica/",
        {"teacher/teacher.json": body, "library.json": json.dumps(lib).encode()},
        site,
    )
    a.c.add_init_script(SOMEBODY)
    g.set_viewport_size({"width": 360, "height": 740})
    g.goto(URL)
    g.click(".about .btn")
    g.fill("input[type=text]", "Leo")
    g.click("text=Siguiente")
    g.click(".op.two >> nth=0")
    g.click("text=20 min")
    g.click(".card1:has-text('Melódica')")
    g.click(".prof")
    g.click("text=Todavía no sé leer")
    g.click("text=Conocer a Lía")
    g.click("text=Estoy empezando")
    g.click("text=Este es mi sitio")
    g.click("text=De momento no")
    g.click(".btn:has-text('Empezamos')")
    g.wait_for_selector(".plan li.lesson")
    only_hers(a)
    g.click(".tea .go")

    def key(id):
        g.dispatch_event(f".touch [data-part={id}]", "focus")
        g.locator(f".touch [data-part={id}]").first.press("Enter")

    def page(k, left=True):
        a.wait(
            f"document.querySelector('.pg .te p')?.innerText == {json.dumps(steps[k]['says'])}"
        )
        assert g.inner_text("footer .btn >> nth=-1") == (
            "Saltar" if left else "Siguiente"
        )
        time.sleep(0.4)
        fits(a, f"doing-{k}")

    def done():
        a.wait(
            "document.querySelector('footer .btn:last-child').innerText == 'Siguiente'"
        )
        g.click("footer .btn >> nth=-1")

    page(0, False)
    assert g.locator(".kh.right .on").count() == 1, "the thumb is on its key"
    done()
    page(1)
    finger = lambda k: g.locator(".oh g.touch").nth(k).dispatch_event("pointerdown")
    finger(2)
    a.wait("document.querySelector('.te p').innerText.includes('Ese es el 3')")
    for k in (0, 2):
        finger(k)
        a.wait("!document.querySelector('.wave')")
    assert not g.locator(".oh text").count(), "the second time, without its number"
    finger(0)
    done()
    page(2)
    assert g.locator(".lit").get_attribute("data-part") == "g4"
    key("b4")
    a.wait("document.querySelector('.te p').innerText == 'Eso es Si. Busca Sol.'")
    key("g4")
    a.wait("document.querySelector('.lit')?.dataset.part == 'a4'")
    key("a4")
    done()
    page(3)
    assert g.locator(".lit").count() == 2
    key("gs4")
    a.wait("document.querySelectorAll('.lit').length == 1")
    key("fs4")
    done()
    page(4)
    assert not g.locator(".lit").count()
    key("g4")
    a.wait("document.querySelector('.lit')?.dataset.part == 'b4'")  # now it is
    key("b4")
    done()
    page(5)
    # Without a microphone it goes by itself: the hands are on the instrument
    for answer in ("Todavía no", "Ha durado hasta el final"):
        g.click(".pad:has-text('Toca aquí')")
        g.wait_for_selector(".pad.held", timeout=5000)
        g.click(f"text={answer}")
    done()
    page(6)
    g.click(".acts .main:has-text('Ahora tú')")
    for k in ("g4", "a4", "b4"):
        a.wait(f"document.querySelector('.lit')?.dataset.part == '{k}'")
        key(k)
    a.shot("doing-tune")
    g.click(".acts .main:has-text('Ahora tú')")
    g.click("text=Escúchame")
    g.wait_for_selector(".ls1")
    for k, n in enumerate((67, 69, 71)):
        g.evaluate(f"__play({n})")
        a.wait(f"document.querySelectorAll('.ws .ok').length == {k + 1}")
    done()
    page(7)
    for k in range(2):
        g.evaluate("__play(67)")
        a.wait(f"document.querySelectorAll('.ct .on').length == {k + 1}")
        g.evaluate("__play(0)")
        time.sleep(1.8 if not k else 0.1)
    done()
    page(8)
    g.click(".pad")
    a.wait("document.querySelector('.pad.on')")
    g.evaluate(
        "() => { const pad = document.querySelector('.pad'); }"
    )  # the tapping itself is measured by the scenario of the exams
    g.click("footer .btn >> nth=-1")
    page(9)
    g.click(".ops >> text=That one")
    a.wait("document.querySelector('.te p').innerText.includes('Casi')")
    g.click(".ops >> text=This one")
    a.wait("document.querySelector('.te p').innerText.includes('Because.')")
    done()
    page(10)
    g.click(".cs >> text=Card three")
    a.wait("document.querySelector('.te p').innerText.includes('primero')")
    for x in ("Card one", "Card two", "Card three"):
        g.click(f".cs >> text={x}")
    done()
    page(11)
    g.click("text=Ya me he fijado")
    done()
    page(12)
    g.click(".ns button >> nth=0")
    g.click(".ns button >> nth=1")
    done()
    page(13)
    g.click("text=Aquí")  # it is on the line of the B
    a.wait("document.querySelector('.te p').innerText.includes('Ahí vive Si')")
    for _ in range(2):
        g.click("[aria-label='Un sitio más abajo']")
    g.click("text=Aquí")
    a.wait(
        "document.querySelectorAll('.ct .on').length == 1 && !document.querySelector('.nt.won')"
    )
    for _ in range(2):
        g.click("[aria-label='Un sitio más arriba']")
    g.click("text=Aquí")
    done()
    page(14)
    key("g4")
    done()
    page(15)
    g.click("footer .btn >> nth=-1")
    page(16)

    def bar(k):
        b = g.locator(".lf g.measure").nth(k).bounding_box()
        g.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)

    g.wait_for_selector(".lf g.measure >> nth=1")
    bar(0)
    g.wait_for_selector(".lf g.measure.no")
    bar(1)
    a.wait("document.querySelector('.te p').innerText.includes('It ends higher.')")
    a.shot("doing-spot")
    g.click("text=El siguiente")
    a.wait("document.querySelectorAll('.lf g.measure.ok').length == 0")
    a.wait("document.querySelectorAll('.lf g.note').length == 5")
    bar(0)
    g.click("text=Era el último")
    done()
    page(17)

    def sign(k):
        b = g.locator(".mu g.note, .mu g.rest").nth(k).bounding_box()
        g.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
        time.sleep(0.4)

    g.wait_for_selector(".mu g.note >> nth=4")
    sign(3)
    g.click("text=¿Está bien?")
    a.wait("document.querySelector('.te p').innerText.includes('2½')")
    for k in (3, 2, 5):
        sign(k)
    a.shot("doing-lines")
    g.click("text=¿Está bien?")
    done()
    page(18)
    g.evaluate("window.__both = null")
    g.click(".acts >> text=Empezar")
    a.wait("window.__both")
    g.evaluate("""() => {
        const { from, want } = window.__both,
            pad = (k) => document.querySelectorAll('.two button')[k];
        for (const [k, l] of [[0, want.foot], [1, want.hand]])
            for (const s of l)
                setTimeout(() => pad(k).dispatchEvent(new PointerEvent('pointerdown', { cancelable: true })), from + s * 1000 - performance.now());
    }""")
    done()
    # The note that is seen: how loud it goes, and whether it is high or low
    said = lambda x: a.wait(
        f"document.querySelector('.te p').innerText.includes({json.dumps(x)})"
    )
    page(19)
    g.evaluate("__play(67)")
    said("casi toda igual")
    g.evaluate("__play(0)")
    time.sleep(1.9)
    g.evaluate("() => { __play(67); __loud(.05, .4, 2) }")
    said("Así es")
    a.shot("doing-grow")
    g.evaluate("__play(0)")
    done()
    page(20)
    g.evaluate("__play(66.7)")
    said("estaba baja")
    g.evaluate("__play(0)")
    a.shot("doing-low")
    time.sleep(1.9)
    g.evaluate("__play(67)")
    said("Afinada")
    done()
    page(21)
    assert not g.locator("text=Oírla").count(), "at first sight, it is not heard"
    for k, n in enumerate((67, 69)):
        g.evaluate(f"__play({n})")
        a.wait(f"document.querySelectorAll('.ws .ok').length == {k + 1}")
    g.evaluate("__play(0)")
    g.wait_for_selector("text=Oírla")
    done()
    page(22)
    assert not g.locator(".dg .lf, .dg .mu").count(), "by ear, it is not seen"
    g.click(".acts .main:has-text('Ahora tú')")
    for k, n in enumerate((69, 67)):
        g.evaluate(f"__play({n})")
        a.wait(f"document.querySelectorAll('.ws .ok').length == {k + 1}")
    g.evaluate("__play(0)")
    g.wait_for_selector(".dg .lf, .dg .mu")
    done()
    g.wait_for_selector("footer.col")
    # On a tablet, lying down
    g.set_viewport_size({"width": 1180, "height": 820})
    g.click("header .btn")


def school(a):
    "the recorder and the melodica of school: each with their teacher, their fingers and their octave, and the tunes of the app"
    g = a.g
    away = "https://tutti-academy.github.io/tutti-"
    beside = {
        n: FLUTE.parent.parent / f"tutti-{n}/site" for n in ("recorder", "melodica")
    }
    a.flute()
    for n, site in beside.items():
        a.flute(f"{away}{n}/", site=site)
    g.set_viewport_size({"width": 360, "height": 740})
    g.goto(URL)
    g.click(".about .btn")
    g.fill("input[type=text]", "Leo")
    g.click("text=Siguiente")
    g.click(".op.two >> nth=0")
    g.click("text=20 min")
    a.wait("document.querySelectorAll('.card1').length == 3")
    fits(a, "school-instrument")
    g.click(".card1:has-text('Flauta dulce')")
    fits(a, "school-card")
    g.click(".prof")
    g.click("text=Todavía no sé leer")
    g.click("text=Conocer a Bruno")
    g.click("text=Estoy empezando")
    g.click("text=Este es mi sitio")
    g.click("text=De momento no")
    fits(a, "school-ready")
    g.click(".btn:has-text('Empezamos')")
    g.wait_for_selector(".plan li.lesson")
    fits(a, "school-class")
    course, es = whole(beside["recorder"])
    assert es[course["course"][0]["title"]] in unit_of(g), unit_of(g)

    # The first time with notes, which recorder one has. The F is not the same in the two of them
    own = {x["id"]: x for x in course["lessons"]}
    before = [bool(own[i].get("notes")) for i in course["course"][0]["lessons"]]
    only_hers(a)
    for _ in range(before.index(True)):
        known(g)
    g.click(".tea .go")
    g.wait_for_selector("text=¿Cuál es la tuya?")
    fits(a, "school-kind")
    assert g.inner_text(".chip[aria-pressed=true]") == "Alemana"
    # What is done comes first, and then its notes, one by one
    for _ in range(20):
        g.click("footer .btn >> nth=-1")
        if g.locator(".nc").count():
            break
    a.wait("document.querySelector('.nc h2')?.innerText == 'Si'")
    fits(a, "school-note")
    a.wait("document.querySelector('.nc .gp')")
    on = g.locator(".gp .left.on text").all_text_contents()
    assert on == ["0", "1"], f"the fingers of B on the real hands: {on}"
    g.click("header .btn")
    g.wait_for_selector(".plan")
    by_oneself(g, "Sus notas, una")
    low_f = ".oct button[aria-label^='Fa4']"
    fingers = {}
    for kind in ("Alemana", "Barroca"):
        g.click(f".chip:has-text('{kind}')")
        g.click(low_f)
        a.wait("document.querySelector('.ex h2')?.innerText == 'Fa4'")
        fingers[kind] = g.locator(".ex [data-part].on").count()
    assert fingers["Barroca"] > fingers["Alemana"], fingers
    g.click("header .btn")
    g.wait_for_selector(".plan")

    # A tune of the app is the same page for a recorder, and sounds an octave higher
    g.click("nav >> text=Biblioteca")
    a.open("María tenía un corderito")
    heard = g.evaluate("[...new Set(__stand.info().solo.map(n => n[2]))].sort()")
    page = g.evaluate("[...new Set(__stand.parsed().notes.map(n => n[2]))].sort()")
    assert (heard, page) == ([79, 81, 83, 86], [67, 69, 71, 74]), (heard, page)
    a.shot("school-stand")

    # And the melodica, on its keyboard and where it is written
    g.goto(URL)
    g.click("text=Salir de clase")
    g.click(".office .main")
    g.click(".desk .one:has-text('Melódica')")
    g.click(".desk .one:has-text('Lía')")
    g.click("text=20 min")
    g.click("text=Conocer a Lía")
    fits(a, "school-lia")
    g.click("text=Estoy empezando")
    g.wait_for_selector(".plan")
    by_oneself(g, "Sus notas, una")
    g.click(".oct button[aria-label^='Si♭4']")
    g.wait_for_selector(".ex [data-part].on")
    assert g.locator(".ex [data-part].on.black").count() == 1
    fits(a, "school-keys")
    # A key sounds at once: from the finger to the sound card, and with nothing before the sound
    g.evaluate("""() => {
        window.__late = [];
        let at = 0;
        addEventListener('pointerdown', (e) => (at = e.timeStamp), true);
        const start = AudioBufferSourceNode.prototype.start;
        AudioBufferSourceNode.prototype.start = function (...x) {
            __late.push([performance.now() - at, this.context.baseLatency * 1000]);
            return start.apply(this, x);
        };
    }""")
    for k in ("c5", "e5", "g5"):
        g.locator(f".ex [data-part={k}]").tap(force=True)
        time.sleep(0.2)
    late = g.evaluate("__late")
    print("   from the finger to the sound:", [round(x) for x, _ in late], "ms")
    assert len(late) == 3 and sorted(x for x, _ in late)[1] < 60, late
    assert all(x < 60 for _, x in late), late
    g.click(".oct button[aria-label^='Si♭4']")
    # In three dimensions its keys are touched too, and have their names if there is room for them
    g.click("text=Verlo en 3D")
    g.wait_for_selector(".cv.here", timeout=20000)
    assert g.locator(".cv .mk:visible").count() == 0
    g.click(".cv .zoom")
    time.sleep(1)
    names = g.locator(".cv .mk:visible")
    assert 8 < names.count() < 32, names.count()
    at = g.locator(".cv .mk.white[data-of=d5]").bounding_box()
    g.touchscreen.tap(at["x"] + at["width"] / 2, at["y"] + at["height"] / 2)
    a.wait("document.querySelector('.ex h2').innerText.startsWith('Re')")
    fits(a, "school-solid")
    g.click(".cv .zoom")
    g.click("text=/^Dibujo$/")
    g.click("header .btn")
    g.click("nav >> text=Biblioteca")
    a.open("María tenía un corderito")
    assert g.evaluate("Math.min(...__stand.info().solo.map(n => n[2]))") == 67
    assert not a.errors, a.errors


def classes(a):
    "as many classes as one likes: the head of the academy enrols and takes off the list, and in the hall one chooses whose class to go into. Each teacher has their own course, level and homework"
    g = a.g
    g.set_viewport_size({"width": 360, "height": 740})
    a.flute()
    a.enter(teacher=True)
    g.wait_for_selector(".plan")
    unit = unit_of(g)
    to_settings(g)
    away = "https://bruno.example/recorder/"
    a.flute(away, recorder())
    ask(g, away)
    g.wait_for_selector("dialog >> text=Añadir esta biblioteca")
    assert "Bruno" in g.inner_text("dialog dl")
    g.click("dialog .main")
    g.wait_for_selector(".toast")
    # With only one class there is nothing to choose: one goes straight in, and out to the hall
    g.click("nav >> text=Clase")
    g.wait_for_selector(".plan")
    g.click("text=Salir de clase")
    g.wait_for_selector(".door")
    assert g.locator(".door").count() == 1
    fits(a, "hall1")
    g.click(".office .main")
    fits(a, "desk")
    g.click(".desk .one:has-text('Flauta dulce')")
    fits(a, "desk-who")
    g.click(".desk .one:has-text('Bruno')")
    g.click("text=20 min")
    assert "Bruno" in g.inner_text(".desk .te p")
    # Nothing has changed until the end
    assert a.db("profiles")[0].get("instrument") == "Flute"
    g.click("text=Conocer a Bruno")
    fits(a, "desk-level")
    g.click("text=Estoy empezando")
    g.wait_for_selector(".plan")
    assert "Buenos días" in g.inner_text(".te p") or g.inner_text(".te p"), "he speaks"
    assert unit_of(g) == "Las primeras notas"
    assert "20 min" in g.text_content(".tea .now")
    assert a.db("profiles")[0]["instrument"] == "Recorder"
    fits(a, "class-bruno")
    # On opening the app again, one chooses
    g.reload()
    g.wait_for_selector(".door")
    assert g.locator(".door").count() == 2
    fits(a, "hall2")
    g.click(".door:has-text('Aurelia')")
    g.wait_for_selector(".plan")
    assert unit_of(g) == unit and "30 min" in g.text_content(".tea .now")
    g.click("nav >> text=Biblioteca")
    g.click("nav >> text=Clase")
    g.wait_for_selector(".plan")  # still inside
    # Off the list of one of them, seen from the hall
    g.click("text=Salir de clase")
    g.click("text=Darme de baja")
    g.click(".desk .one:has-text('Bruno')")
    g.click("text=Sí, darme de baja")
    g.wait_for_selector(".door")
    assert g.locator(".door").count() == 1
    g.click(".toast >> text=Deshacer")
    g.wait_for_selector(".plan")
    assert unit_of(g) == "Las primeras notas"
    # If the library goes, so does whoever teaches with it, and there is still a class
    to_settings(g)
    g.click(".one:has-text('Bruno’s recorder') .round")
    g.click("dialog >> text=Quitar esta biblioteca")
    assert "Bruno" in g.inner_text("dialog .note")
    g.click("dialog .main")
    g.click("nav >> text=Clase")
    g.click(".door")
    g.wait_for_selector(".plan")
    assert unit_of(g) == unit


def stats(a):
    "statistics on a small phone: every view fits; a session is changed, deleted, brought back and added; the table; a copy doubles nothing"
    g = a.g
    a.enter()
    ids = ("greensleeves", "cumpleanos", "arirang")
    pieces = [p for p in spanish() if p["id"] in ids]
    assert len(pieces) == len(ids)
    old = past(a, 70, pieces)
    g.set_viewport_size({"width": 360, "height": 740})
    fits(a, "home")
    g.click("nav >> text=Progreso")
    g.wait_for_selector(".ms")
    fits(a, "summary")
    total = lambda: g.locator(".tiles strong").nth(3).inner_text()
    before = total()
    # The month before has all its days with music
    g.click("[aria-label='Mes anterior']")
    assert not g.locator(".ms .idle").count()
    g.locator(".ms .day:not(.out)").first.tap()
    assert g.locator(".day .sr").count() == 1
    for x in ("7 días", "12 meses", "5 semanas"):
        g.click(f".seg >> text={x}")
        fits(a, x)
    b = g.locator(".bars").bounding_box()
    line = g.inner_text(".line")
    g.touchscreen.tap(b["x"] + 12, b["y"] + 90)
    assert g.inner_text(".line") != line
    # Works
    g.click(".seg.top >> text=Obras")
    fits(a, "works")
    assert g.locator(".two > section .it").count() == 3
    g.locator(".sh").first.click()
    n = g.locator(".two > section .it").count()
    assert 0 < n < 3
    g.locator(".two > section .it").first.click()
    g.wait_for_selector("dialog .tr")
    fits(a, "work")
    g.click("dialog .sr >> nth=0")
    g.wait_for_selector("dialog form")
    g.keyboard.press("Escape")
    # History
    g.click(".seg.top >> text=Historial")
    fits(a, "history")
    g.click(".sr >> nth=0")
    fits(a, "session")
    piece = old[-1]["piece"]
    state = lambda: next(s for s in a.db("states") if s["piece"] == piece)
    was = state()
    g.fill("dialog input[type=number]", "50")
    g.fill("dialog textarea", "por fin")
    g.click("dialog >> text=Guardar")
    time.sleep(0.4)
    assert "por fin" in g.locator(".sr").first.inner_text()
    now = state()
    assert (
        now["seconds"] == was["seconds"] - old[-1]["seconds"] + 3000
        and now["heat"] == was["heat"]
    ), (
        was,
        now,
    )
    g.click(".sr >> nth=0")
    g.click("dialog >> text=Borrar")
    time.sleep(0.4)
    assert len(a.db("sessions")) == 69 and state()["plays"] == was["plays"] - 1
    g.click("text=Deshacer")
    time.sleep(0.4)
    assert len(a.db("sessions")) == 70 and state() == now, (state(), now)
    g.click("text=Apuntar a mano")
    fits(a, "add")
    g.click("dialog [aria-label='5 minutos más']")
    g.click("dialog .main")
    time.sleep(0.4)
    l = a.db("sessions")
    assert len(l) == 71 and l[-1]["manual"] and l[-1]["seconds"] == 35 * 60, l[-1]
    with g.expect_download() as d:
        g.evaluate("navigator.canShare = undefined")
        g.click("[aria-label='Guardar como hoja de cálculo']")
    t = Path(d.value.path()).read_bytes().decode("utf-8-sig")
    assert (
        t.startswith("Día;Hora;Minutos;Obra")
        and t.count("\r\n") == 72
        and "por fin" in t
    ), t[:200]
    # A copy, over what is already here
    g.click("nav >> text=Ajustes")
    with g.expect_download() as d:
        g.click("text=Guardar una copia de tu progreso")
    copy = d.value.path()
    g.set_input_files("input[type=file]", copy)
    g.wait_for_selector("dialog >> text=Ninguna sesión nueva")
    fits(a, "copy")
    g.click("dialog .main")
    g.wait_for_selector("text=Copia recuperada")
    assert len(a.db("sessions")) == 71 and state() == now, state()
    g.click("nav >> text=Progreso")
    g.wait_for_selector(".tiles")
    assert total() != before
    g.click("nav >> text=Ajustes")
    g.click('[role=switch]:has-text("Modo infantil")')
    g.click("nav >> text=Mis premios")
    g.wait_for_selector(".mw .f")
    assert g.locator(".mw .f").count() == 3
    fits(a, "prizes")


def private(a):
    "without a database it still plays, and says that nothing will be remembered"
    a.c.add_init_script(
        "for (const k of ['indexedDB', 'caches', 'localStorage']) Object.defineProperty(window, k, { get() { throw new DOMException('no', 'SecurityError') } }); navigator.serviceWorker.register = async () => { throw new DOMException('no', 'SecurityError') }"
    )
    a.flute()
    a.enter()
    a.open("Nana")
    a.g.click(".go")
    time.sleep(2)
    assert a.st()["phase"] == "playing"
    a.g.evaluate("__stand.pause()")
    option(a.g, "pencil")
    time.sleep(0.4)
    a.g.mouse.click(*head(a, 4)[:2])
    a.g.click(".tray >> text=Listo")
    a.g.click(".top [aria-label=Volver]")
    a.g.wait_for_selector(".pc .fx")
    a.g.click(".acts .main")
    a.ready()
    time.sleep(0.4)
    assert len(a.g.evaluate(MARKS)) == 1, "until it is closed, what is written stays"
    a.g.go_back()
    a.g.wait_for_selector(".pc")
    a.g.go_back()
    a.g.click('.two button:has-text("Ejercicios")')
    a.g.click(".ex .hero")
    a.g.click(".acts .main")
    a.ready()
    a.g.click(".go")
    a.wait('__stand.s.where&&__stand.s.where.state=="play"')
    a.g.evaluate("__stand.pause()")
    a.errors.clear()


def shelf(a, k=2):
    "one of the three shelves of the library"
    a.g.wait_for_selector(".two")
    a.g.locator(".two button").nth(k).click()
    k == 2 and a.g.wait_for_selector(".ex .st")


def sounding(a):
    "how much comes out of the app, from the beginning of the piece"
    a.g.evaluate("__stand.play(0)")
    a.wait('__stand.s.where&&__stand.s.where.state=="play"')
    time.sleep(0.6)
    v = a.g.evaluate(LEVEL.replace("e.soloGain", "e.output"))
    a.g.evaluate("__stand.pause()")
    return v


def drills(a):
    "the exercises: the path, and the stand with all that it does for a piece; they never mix with the works"
    g = a.g
    a.flute()
    a.enter()
    n = len(gathered(True))
    shelf(a)
    done, every = zip(
        *(map(int, x.split(" de ")) for x in g.locator(".fa small").all_inner_texts())
    )
    print("   in the path:", dict(zip(g.locator(".fa b").all_inner_texts(), every)))
    assert sum(done) == 0 and sum(every) >= 80 and len(every) == 5
    for w, h in ((360, 740), (820, 1180), (1180, 820)):
        g.set_viewport_size({"width": w, "height": h})
        time.sleep(0.4)
        a.shot(f"drills{w}")
        r = g.evaluate(
            "(() => { const b = [...document.querySelectorAll('.screen button')].map(e => [e, e.getBoundingClientRect()]); return { small: b.filter(([, r]) => r.height < 40 || r.width < 40).length, out: b.filter(([e, r]) => !e.closest('.fams') && (r.left < 0 || r.right > innerWidth + 1)).length, wide: document.querySelector('.screen').scrollWidth > innerWidth } })()"
        )
        assert not r["small"] and not r["out"] and not r["wide"], (w, r)
    for k in range(5):
        g.locator(".stages button").nth(k).click()
        assert g.locator(".st").count() >= 10
    g.locator(".fa").nth(3).click()
    assert g.locator(".st").count() == every[3] and not g.locator(".stages").count()
    g.locator(".fa").nth(3).click()
    # The next step of the path, on the stand
    first = g.inner_text(".ex .hero strong")
    g.click(".ex .hero")
    g.wait_for_selector(".pc h1")
    a.shot("drills-page")
    assert g.inner_text(".pc h1") == first and "undefined" not in g.inner_text(".pc")
    g.click(".acts .main")
    a.ready()
    g.set_viewport_size({"width": 360, "height": 740})
    time.sleep(0.5)
    a.shot("drills-stand")
    r = g.evaluate(
        "[...document.querySelectorAll('.solo button')].map(e => e.getBoundingClientRect()).every(r => r.left >= 0 && r.right <= innerWidth && r.height >= 40)"
    )
    assert r, "the switches do not fit"
    g.set_viewport_size({"width": 1180, "height": 820})
    time.sleep(0.5)
    assert chip(g, "drone")
    v = [sounding(a)]
    option(g, "drone")
    v.append(sounding(a))
    option(g, "guide")
    a.wait("__stand.e.hasSolo", 30)
    v.append(sounding(a))
    g.evaluate("__stand.setRate(.7)")
    v.append(sounding(a))
    option(g, "guide")
    option(g, "drone")
    v.append(sounding(a))
    print(
        "   drone, nothing, guide, guide at 70 %, drone at 70 %:",
        [round(x, 3) for x in v],
    )
    assert v[1] < 0.003 and min(v[0], v[2], v[3], v[4]) > 0.02
    option(g, "click")
    option(g, "mix")
    assert "Bordón" in g.inner_text("dialog") and "Banda" not in g.inner_text("dialog")
    a.shot("drills-mix")
    g.keyboard.press("Escape")
    g.wait_for_selector("dialog", state="detached")
    g.evaluate("__stand.setRate(1.3); __stand.setLoop([0, 0]); __stand.play()")
    a.wait("__stand.s.where&&__stand.s.where.pass>=2", 30)
    g.evaluate("__stand.pause(); __stand.setLoop(null)")
    g.click(".go")
    a.wait('document.querySelector(".res")', 60)
    g.click("text=Limpia")
    time.sleep(0.5)
    a.shot("drills-result")
    assert g.locator('.res button:has-text("Siguiente")').count(), (
        "there is a next step"
    )
    st = a.db("states")[0]
    assert (
        st["piece"].startswith("x.") and st["completed"] == 1 and st["clean"] == 1.3
    ), st
    assert sum(x["seconds"] for x in a.db("sessions")) > 25
    g.locator('.res button:has-text("Siguiente")').click()
    g.wait_for_selector(".pc h1")
    second = g.inner_text(".pc h1")
    assert second != first
    g.click('[aria-label="Volver"]')
    g.wait_for_selector(".ex .st.press")
    assert (
        g.inner_text(".ex .hero strong") == second and g.locator("li.done").count() == 1
    )
    # Neither the works nor their counts know about it, and the time counts
    shelf(a, 1)
    assert g.inner_text(".two button >> nth=1").split()[-1] == str(n)
    g.fill("input[type=search]", first)
    time.sleep(0.4)
    assert first not in g.locator(".it b").all_inner_texts()
    g.fill("input[type=search]", "")
    shelf(a, 0)
    assert first not in g.inner_text(".hero")
    g.click('nav button:has-text("Progreso")')
    g.wait_for_selector("h1")
    time.sleep(0.5)
    a.shot("drills-progress")
    assert re.search(r"\b1\s*min", g.inner_text(".screen")), g.inner_text(".screen")[
        :300
    ]
    g.click(".seg.top >> text=Obras")
    g.wait_for_selector("text=Tus obras")
    assert first not in g.inner_text(".screen")
    g.click(".seg.top >> text=Historial")
    g.wait_for_selector(f'.sr b:has-text("{first}")')
    g.click('nav button:has-text("Biblioteca")')


def bench(a):
    "an exercise of one's own: kind, key, range, articulation and speed; the key left aside, and all of it without a connection"
    g = a.g
    a.flute()
    a.enter()
    shelf(a)
    g.locator(".do").nth(0).click()
    g.wait_for_selector(".sheet svg")
    title = lambda: g.inner_text(".bench h1")
    g.click('.wh g[aria-label="Fa♯ menor"]')
    g.click('.fam button:has-text("Patrones")')
    g.click('.chip:has-text("Sextas")')
    g.click('.chip:has-text("Menor armónica")')
    g.click('.chip:has-text("Dos octavas")')
    g.click('.chip:has-text("Ligado de dos en dos")')
    assert title() == "Sextas en Fa♯ menor armónica", title()
    for _ in range(4):
        g.click('.bench [aria-label="Más lento"]')
    time.sleep(0.6)
    a.shot("drills-bench")
    g.click(".bench footer .main")
    a.ready()
    s = a.st()
    assert (
        abs(s["rate"] - 0.8) < 1e-6
        and g.evaluate("__stand.info().id") == "x.sixths.Fs.harmonic.2.slur2"
    ), s
    assert g.evaluate("Object.values(__stand.parsed().signs).includes('♯')")
    g.go_back()
    g.wait_for_selector(".bench")
    assert title() == "Sextas en Fa♯ menor armónica"
    g.click('.wh g[aria-label="Fa♯ mayor"], .wh g[aria-label="Sol♭ mayor"]')
    before = title()
    g.click(".wh .mid button")
    assert title() != before and {before, title()} == {
        "Sextas en Sol♭ mayor",
        "Sextas en Fa♯ mayor",
    }
    g.click(".rare")
    assert "♯ mayor" not in title() and "♭ mayor" not in title(), title()
    # Without a connection, from the beginning
    g.evaluate("navigator.serviceWorker.ready.then(() => 1)")
    time.sleep(4)
    a.c.set_offline(True)
    g.reload()
    g.wait_for_selector(".ex .st", timeout=15000)
    g.locator(".do").nth(1).click()
    g.wait_for_selector(".sheet svg")
    g.click(".bench footer .main")
    a.ready()
    assert sounding(a) > 0.02
    a.errors.clear()


def tuning(a):
    "the A that is chosen is kept, and the music follows it at any speed without leaving the score"
    g = a.g
    a.flute()
    a.enter()
    shelf(a)
    g.locator(".do").nth(0).click()
    g.wait_for_selector(".sheet svg")
    g.click(".bench footer .main")
    a.ready()

    def peak():
        "the loudest pitch of the drone, in Hz, and how much music goes by in each second"
        g.evaluate("__stand.play(0)")
        a.wait(
            '__stand.s.where && __stand.s.where.state == "play" && __stand.s.where.media > 1.2'
        )
        hz, pace = (
            g.evaluate("""new Promise(ok => { const e = __stand.e, n = e.ctx.createAnalyser(); n.fftSize = 32768; n.smoothingTimeConstant = 0; e.bandGain.connect(n)
          const w = e.where().media, t = e.ctx.currentTime
          setTimeout(() => { const d = new Float32Array(n.frequencyBinCount); n.getFloatFrequencyData(d); let k = 1; d.forEach((x, i) => { if (x > d[k]) k = i })
            const [p, q, r] = [d[k - 1], d[k], d[k + 1]]; ok([(k + (p - r) / (2 * (p - 2 * q + r))) * e.ctx.sampleRate / n.fftSize, (e.where().media - w) / (e.ctx.currentTime - t)]); e.bandGain.disconnect(n) }, 1800) })""")
        )
        g.evaluate("__stand.pause()")
        a.wait('__stand.s.phase == "ready"')
        return hz, pace

    seen = {}
    for a4 in (440, 446):
        option(g, "mix")
        while g.inner_text("dialog .row b.num") != f"{a4} Hz":
            g.click('dialog [aria-label="Subir"]')
        a.shot(f"tuning-{a4}")
        g.keyboard.press("Escape")
        for r in (1, 0.8):
            g.evaluate(f"__stand.setRate({r})")
            seen[a4, r] = peak()
    print("  ", {k: (round(h, 2), round(p, 4)) for k, (h, p) in seen.items()})
    for r in (1, 0.8):
        cents = 1200 * math.log2(seen[446, r][0] / seen[440, r][0])
        assert abs(cents - 1200 * math.log2(446 / 440)) < 3, (r, cents)
        assert abs(seen[446, r][1] - (446 / 440 if r == 1 else r)) < 0.02, seen
    # It is the same A in the tuner, and it is kept
    time.sleep(0.4)
    g.reload()
    a.g.wait_for_selector("nav")
    g.click("nav >> text=Afinador")
    g.wait_for_selector("text=446 Hz")


def tuner(a):
    "the note and how far it is, with a sound that is lost at moments and jumps an octave; and the notes that were held, on the staff"
    a.c.add_init_script(SOMEBODY)
    a.flute()
    g = a.g
    a.enter()
    g.click("nav >> text=Afinador")
    g.click(".btn.main")

    def play(m, s=2.2):
        "a note with vibrato, that is not heard for 45 ms and goes up an octave for 60 ms in each half a second"
        g.evaluate(
            """([m, s]) => new Promise(ok => { const t0 = performance.now(); const tick = () => { const t = (performance.now() - t0) / 1000
              if (t > s) return ok(); const k = t % 0.5; __play(t > 0.3 && k < 0.045 ? 0 : m + 0.04 * Math.sin(t * 33) + (t > 0.3 && k > 0.2 && k < 0.26 ? 12 : 0)); setTimeout(tick, 12) }; tick() })""",
            [m, s],
        )

    for m, name, cents in ((69.14, "La", 14), (71.02, "Si", 0), (66.8, "Sol", -20)):
        play(m)
        said = " ".join(g.inner_text(".stage").split())
        print("  ", said)
        assert said.startswith(name), (name, said)
        got = re.search(r"(\d+) cents (alta|baja)", said)
        if cents:
            assert got and got[2] == ("alta" if cents > 0 else "baja"), said
            assert abs(int(got[1]) - abs(cents)) <= 6, (cents, said)
        else:
            assert "Afinada" in said, said
    # The octave that slipped in is not among the notes that were held
    a.wait("document.querySelectorAll('.staff button').length == 3")
    a.shot("tuner")
    g.click(".stage .end")
    g.wait_for_selector(".btn.main.big")
    assert g.locator(".staff button").count() == 3, "they stay when it stops"


def mic_check(a):
    "whoever is not heard finds out why: silence, a refusal of the page or of the phone, a question without an answer, or that it works; and the tuner asks in another way and says it"
    g = a.g
    a.c.add_init_script(
        """window.__asked = 0; window.__good = 9; window.__no = null; window.__may = 'granted'; addEventListener('DOMContentLoaded', () => {
          navigator.permissions.query = async () => ({ state: __may }); navigator.mediaDevices.getUserMedia = async () => {
          __asked++; if (__no) throw new DOMException('Permission denied', __no)
          const c = __app.ctx, d = c.createMediaStreamDestination(); if (__asked <= __good) return d.stream
          const o = c.createOscillator(), z = c.createGain(); z.gain.value = .2; o.connect(z).connect(d); o.start(); return d.stream } })"""
    )
    a.flute()
    a.enter()
    g.click("nav >> text=Afinador")

    def check(js, says):
        g.evaluate(f"(__asked = 0, {js})")
        g.click("text=Probar el micrófono")
        g.wait_for_selector(f'.said b:has-text("{says}")', timeout=30000)

    check("__good = 9", "solo da silencio")
    assert g.evaluate("__asked") == 7 and "way 7" in g.inner_text(".said pre"), (
        g.evaluate("__asked"),
        g.inner_text(".said pre"),
    )
    a.shot("mic-mute")
    check("__no = 'NotAllowedError'", "no deja que el navegador")
    check("__may = 'denied'", "no tiene permiso")
    check("__no = 'NotReadableError'", "No se ha podido abrir")
    check("(__no = null, __may = 'granted', __good = 5)", "solo como en una llamada")
    check("__good = 1", "El micrófono funciona")
    # The tuner by itself: the second way is the one that hears
    g.evaluate("(__asked = 0, __good = 1)")
    g.click(".btn.main.big")
    a.wait("/cents|Afinada/.test(document.querySelector('.stage')?.innerText)", 10)
    g.click(".stage .end")
    g.evaluate("(__asked = 0, __good = 9)")
    g.click(".btn.main.big")
    g.wait_for_selector(".er >> text=no llega nada", timeout=25000)


def awake(a):
    "the screen stays on, sounding or not, unless it is turned off in the settings; and covers are only drawn when they are about to be seen"
    g = a.g
    a.c.add_init_script(
        """window.__held = 0; Object.defineProperty(navigator, 'wakeLock', { value: { request: async () => {
          __held++; const l = { released: false, release: async () => { if (!l.released) { l.released = true; __held-- } } }; window.__lock = l; return l } } })"""
    )
    a.enter()
    a.wait("__held == 1")
    g.click('.two button:has-text("Todas")')
    g.wait_for_selector(".it")
    time.sleep(0.5)
    n = g.locator(".it").count()
    drawn = g.locator(".it .art svg").count()
    print("  ", drawn, "covers drawn of", n)
    assert n > 150 and 5 < drawn < n / 3, (drawn, n)
    g.locator(".it").nth(n - 3).scroll_into_view_if_needed()
    a.wait("[...document.querySelectorAll('.it')].at(-3).querySelector('.art svg')")
    assert g.locator(".it .art svg").count() < n / 2
    a.open("Greensleeves")
    a.wait("__held == 1")
    g.keyboard.press("Space")
    a.wait('__stand.s.phase == "playing"')
    g.keyboard.press("Space")
    a.wait('__stand.s.phase == "ready"')
    time.sleep(0.5)
    assert g.evaluate("__held") == 1, "it goes off when paused"
    g.evaluate("__lock.release()")  # the browser takes it away
    g.mouse.click(600, 700)
    a.wait("__held == 1")
    g.goto(URL)
    a.wait("__held == 1")
    g.click("nav >> text=Ajustes")
    g.click('[role=switch]:has-text("No apagar la pantalla")')
    a.wait("__held == 0")


def exam(a):
    "the exams: one is failed, read and passed, its certificate, the medal, and the diploma that is still far; one of the teacher; and the work that was played for a mark"
    g = a.g
    a.flute()
    a.c.add_init_script(
        """const r = Math.random; let a = 0
        navigator.canShare = undefined
        window.__dice = (x) => { a = x; Math.random = x ? () => (a = (a * 16807) % 2147483647) / 2147483647 : r }"""
    )
    g.set_viewport_size({"width": 360, "height": 740})
    a.enter(teacher=True)
    g.wait_for_selector(".plan")
    by_oneself(g, "Exámenes")
    fits(a, "exam-hall")
    assert g.locator(".gr button").count() == 20
    teacher = whole(FLUTE)[0]
    es = whole(FLUTE)[1]

    def take(answers=None):
        g.evaluate("__dice(7)")
        g.click(f".acts .btn:has-text('{'Repetirlo' if answers else 'Empezar'}')")
        g.evaluate("__dice(0)")
        for i in range(10):
            a.wait(f"document.querySelector('.cnt')?.innerText == '{i + 1}/10'")
            if not i and not answers:
                fits(a, "exam-question")
            if answers:
                want = answers[g.inner_text(".qu h2")]
                g.locator(".op").filter(
                    has_text=re.compile(f"^\\s*{re.escape(want)}\\s*$")
                ).first.click()
            g.click("footer .btn:visible >> nth=-1")
        g.wait_for_selector(".mark")

    g.click(".sb >> nth=2 >> .gr button >> nth=0")
    fits(a, "exam-door")
    take()
    assert g.inner_text(".mark strong").replace("\n", "") == "0/10"
    fits(a, "exam-failed")
    right = {
        q.query_selector("h2").inner_text(): q.query_selector(".op.ok")
        .inner_text()
        .strip()
        for q in g.query_selector_all(".qu")
    }
    take(right)
    n = int(g.inner_text(".mark strong").split("/")[0])
    assert n >= 8, n
    kept = a.db("profiles")[0]["exams"]["theory.1"]
    assert (kept["best"], kept["tries"]) == (n, 2) and kept["at"], kept
    g.wait_for_selector(".toast:has-text('Medalla nueva')")
    g.click(".acts .btn >> nth=0")
    g.wait_for_selector(".ce:not(.busy) img")
    g.fill(".nm input", "Ana García")
    time.sleep(1)
    g.wait_for_selector(".ce:not(.busy) img")
    fits(a, "exam-certificate")
    with g.expect_download() as w:
        g.click(".acts .btn:has-text('Guardar')")
    assert w.value.suggested_filename.endswith("Ana García.png")
    assert Path(w.value.path()).read_bytes()[:4] == b"\x89PNG"
    g.keyboard.press("Escape")
    a.wait("!document.querySelector('dialog[open]')")
    assert a.db("profiles")[0]["fullName"] == "Ana García"
    g.click("header .btn")
    g.click("header .btn")
    a.wait("document.querySelectorAll('.gr .passed, .gr .honours').length == 1")

    # Practising has no end, and says at once whether it is right
    x = teacher["exams"][1]
    g.click(f".row:has-text({json.dumps(es[x['title']])})")
    g.click(".acts .btn:has-text('Practicar')")
    for i in range(4):
        g.wait_for_selector(".op:not(:disabled)")
        g.click(".op >> nth=0")
        g.wait_for_selector(".op.ok")
        if not i:
            fits(a, "exam-practice")
        assert g.inner_text(".cnt").endswith(f"de {i + 1}")
        g.click("footer .main")
    g.click("header .btn")
    g.click("header .btn")

    # Every subject, in every grade that is nearest and farthest, has something to ask, and is answered in its way
    for s in range(4):
        for grade in (0, 4):
            g.click(f".sb >> nth={s} >> .gr button >> nth={grade}")
            g.click(".acts .btn:has-text('Practicar')")
            for _ in range(3):
                g.wait_for_selector(".qu h2")
                q = g.inner_text(".qu h2")
                if g.locator(".qu .op").count():
                    g.click(".qu .op >> nth=0")
                elif g.locator(".qu .bd.touch").count():
                    time.sleep(0.4)  # it goes in rows once it knows its width
                    g.click(".qu .bd.touch [data-part] >> nth=1", force=True)
                    g.click("footer .main")
                else:  # a rhythm that is tapped: another day
                    break
                g.wait_for_selector("footer .lead")
                g.click("footer .main")
                a.wait(
                    f"document.querySelector('.qu h2').innerText != '' || {json.dumps(q)}"
                )
            g.click("header .btn")
            g.click("header .btn")

    # The work that was played for a mark, and its certificate
    g.evaluate(
        """new Promise((ok) => { const r = indexedDB.open('backingtrainer'); r.onsuccess = () => { const d = r.result, t = d.transaction(['sessions', 'profiles'], 'readwrite')
        t.objectStore('profiles').getAll().onsuccess = (e) => t.objectStore('sessions').add({ profile: e.target.result[0].id, piece: 'greensleeves-facil', title: 'Greensleeves', at: Date.now(), seconds: 90, rate: 1, from: 0, to: 20, completed: true, solo: false, loops: 0, accuracy: 0.9, rating: 'some',
          takes: [{ rate: 1, from: 0, to: 20, whole: true, at: Date.now(), heard: { ok: 95, wrong: 5, missing: 0, doubt: 3, bad: {}, by: { rhythm: [90, 100] } } }] }); t.oncomplete = () => { d.close(); ok() } } })"""
    )
    g.reload()
    g.wait_for_selector(".plan")
    by_oneself(g, "Exámenes")
    g.click(".row:has-text('Greensleeves')")
    fits(a, "exam-work")
    assert "8,8" in g.inner_text("dialog .big"), g.inner_text("dialog .big")
    g.click("dialog .btn:has-text('certificado')")
    g.wait_for_selector(".ce:not(.busy) img")
    a.shot("exam-work-certificate")
    g.keyboard.press("Escape")
    a.wait("!document.querySelector('dialog[open]')")
    g.click("text=Medallas y certificados")
    g.wait_for_selector(".aw")
    assert "En el escenario" in g.inner_text(".aw li:not(.none) >> nth=0 >> xpath=..")
    fits(a, "exam-prizes")
    assert not a.errors, a.errors


def games(a):
    "the rain of notes, tapped to the end by a robot, with a pause on the way and its record; with fingers in its lanes; and the last ones that were played"
    g = a.g
    g.set_viewport_size({"width": 360, "height": 740})
    a.enter(kids=False)
    a.alone()
    g.click("nav >> text=Biblioteca")
    # The first page shows them, and leads to the page of all of them
    g.wait_for_selector(".gc")
    g.click("section:has(.gc) .hd button")
    g.wait_for_selector(".gs .gc")
    fits(a, "games")
    g.click(".gc:has-text('Lluvia de notas')")
    g.wait_for_selector(".he .row")
    fits(a, "hero-choose")
    g.fill(".sr input", "suenan las campanas")
    a.wait("document.querySelectorAll('.ls .row').length == 1")
    g.click(".ls .row")
    g.wait_for_selector(".ways")
    fits(a, "hero-door")
    robot = """(miss) => { let n = 0; const keys = { 1: [' '], 3: ['f', ' ', 'j'] }, many = () => Math.max(...__run.gems.map((x) => x.lane)) + 1
      clearInterval(window.__robot); window.__robot = setInterval(() => { const r = window.__run, w = window.__app?.where(); if (!r || !w || w.state !== 'play' || document.querySelector('.road.dim')) return
        for (const x of r.gems) if (x.is === 'coming' && !x.seen && w.media >= x.at - 0.01) { x.seen = 1; if (++n % miss === 0) continue
          const key = window.__keys[x.lane]; dispatchEvent(new KeyboardEvent('keydown', { key, code: key })); setTimeout(() => dispatchEvent(new KeyboardEvent('keyup', { key, code: key })), 60) } }, 8) }"""
    g.evaluate("window.__keys = [' ']")
    g.click(".go")
    g.wait_for_selector(".road:not(.dim)", timeout=40000)
    g.evaluate(robot, 8)
    a.wait("__run.hits > 5", 30)
    a.shot("hero-beat")
    # What sounds is under the ring of the score, over the road
    off = g.evaluate(
        """() => { const mid = (e) => { const b = e.getBoundingClientRect(); return [b.x + b.width / 2, b.y + b.height / 2] }, [x, y] = mid(document.querySelector('.roll .mk'));
          return Math.min(...[...document.querySelectorAll('.roll .st .notehead')].filter((n) => n.getBoundingClientRect().width).map((n) => { const [u, v] = mid(n); return Math.hypot(u - x, v - y) })) }"""
    )
    print("   the ring, from the note:", round(off, 2), "px")
    assert off < 1.5
    assert g.locator(".roll .note.ok").count() > 3
    # The row and its multiplication, and each note on the stave under the keys, where the score has it
    assert int(g.inner_text(".ta .co b")) > 1 and "×1" in g.inner_text(".ta .co")
    assert g.locator(".ta .wo").count() and g.evaluate(
        "document.querySelector('.stage').innerText.includes('¡Clavada!')"
    )
    # The pause: it goes on from there, and what was hit stays hit
    g.click(".hud .btn")
    g.wait_for_selector(".box")
    fits(a, "hero-pause")
    hits = g.evaluate("__run.hits")
    time.sleep(1)
    assert g.evaluate("__run.hits") == hits
    g.click(".box .main")
    a.wait(f"__run.hits > {hits + 3}", 20)
    # The end: the points are counted, a star with each chord, and only then the buttons
    g.wait_for_selector(".fin", timeout=70000)
    t0 = time.time()
    first = g.inner_text(".fin .pt")
    assert g.locator(".fin .bt[inert]").count()
    a.wait("document.querySelectorAll('.fin .st .on').length == 2", 10)
    print(
        "   the second star, after", round(time.time() - t0, 2), "s; it began at", first
    )
    g.wait_for_selector(".fin .bt.open")
    fits(a, "hero-end")
    lines = [
        int(x.replace("+", "")) for x in g.locator(".fin li > b").all_inner_texts()
    ]
    assert (
        sum(lines)
        == int(g.inner_text(".fin .pt").split()[0])
        == g.evaluate("Math.round(__run.score)")
    ), lines
    n, gone, all_ = g.evaluate("[__run.hits, __run.gone, __run.gems.length]")
    print("  ", n, "hit,", gone, "gone, of", all_)
    assert n + gone == all_ and 0.8 < n / all_ < 0.9 and gone <= all_ / 8 + 2
    kept = a.db("profiles")[0]["games"]
    (key, best), *_ = kept.items()
    assert key.endswith(":beat") and best["stars"] == 2 and best["score"] > 0, kept
    # With lanes: a finger in the one of the note, and another one that is not
    g.click("text=/^Más difícil/")
    g.wait_for_selector(".road:not(.dim)", timeout=40000)
    a.wait("__run.gems.some((x) => x.lane > 0) && __app.playing", 40)
    seen = g.evaluate(
        """new Promise((ok) => { const c = document.querySelector('canvas'), r = c.getBoundingClientRect(), tap = (lane) => {
          const o = { clientX: r.left + __road.spot(lane).x, clientY: r.top + __road.spot(lane).y, pointerId: 5, bubbles: true }; c.dispatchEvent(new PointerEvent('pointerdown', o)); c.dispatchEvent(new PointerEvent('pointerup', o)) }
        let k = 0; const f = () => { const w = __app.where(), x = __run.gems[k]; if (w.state === 'play' && w.media >= x.at) { tap(k % 2 ? (x.lane + 1) % 3 : x.lane); if (++k === 4) return ok(__run.gems.slice(0, 4).map((x) => x.is === 'hit')) } setTimeout(f, 5) }; f() })"""
    )
    assert seen == [True, False, True, False], seen
    g.go_back()  # first it stops
    g.wait_for_selector(".box")
    assert not g.locator(".toast").count()
    g.click(".box .quiet")  # and then it leaves, to where it was chosen
    g.wait_for_selector(".sr")
    assert not g.evaluate("__app.playing")
    # Without the theatre nor the score, only the road
    g.click(".ls .row")
    g.click(".op [role=switch]:has-text('La partitura, arriba')")
    g.click(".op [role=switch]:has-text('El teatro')")
    g.click(".go")
    g.wait_for_selector(".road:not(.dim)", timeout=40000)
    assert not g.locator(".roll").count() and g.locator(".sky").count()
    a.shot("hero-flat")
    g.go_back()
    g.click(".box .quiet")
    g.wait_for_selector(".sr")
    g.click("header .btn")
    # Among the last games there is the one that was played
    assert "Suenan las campanas" in g.inner_text(".gs .panel")

    assert not a.errors, a.errors


def robot(g, pad, game, taps):
    "one that touches each note at its moment, until it is told not to"
    g.evaluate(
        """([where, name, taps]) => {
            const pad = document.querySelector(where), done = new Set();
            pad.setPointerCapture = () => {};
            const f = () => {
                const x = window[name], [l, key] = taps === 'bars' ? [x.game.bars, (b) => b.n] : [x.game.discs, (d) => d.n];
                for (const b of l) b.notes.forEach((n, i) => {
                    const k = key(b) + '/' + i;
                    if (done.has(k) || n.at - x.now() > 0.012) return;
                    done.add(k);
                    const r = pad.getBoundingClientRect(), o = { pointerId: 1, bubbles: true, clientX: r.x + r.width / 2, clientY: r.y + r.height / 2 };
                    pad.dispatchEvent(new PointerEvent('pointerdown', o));
                    pad.dispatchEvent(new PointerEvent('pointerup', o));
                });
                window.__robot = setTimeout(f, 4);
            };
            f();
        }""",
        [pad, game, taps],
    )


def rhythms(a):
    "the machine of rhythms, with a rest on the way, and the circles of rhythm: a robot loses nothing, and whoever does nothing loses the four lives"
    g = a.g
    g.set_viewport_size({"width": 360, "height": 740})
    a.enter()
    a.alone()
    g.click("nav >> text=Biblioteca")
    g.wait_for_selector(".gc")
    g.click("section:has(.gc) .hd button")

    g.click(".row:has-text('La máquina de ritmos')")
    g.wait_for_selector(".band .bar")
    fits(a, "beats")
    g.click(".pad")
    a.wait("window.__ribbon")
    robot(g, ".pad", "__ribbon", "bars")
    a.wait("__ribbon.game.done >= 2", 30)
    lost = g.evaluate(
        "__ribbon.game.bars.filter((b) => b.won === 'no').map((b) => [b.notes.map((n) => n.how), b.extra, __ribbon.game.shift])"
    )
    assert not lost, f"whoever is exact loses nothing: {lost}"
    a.shot("beats-live")
    fits(a, "beats-on")
    # A rest, and it goes on from the same bar
    g.click("header [aria-label=Pausa]")
    g.wait_for_selector(".pad", state="detached")
    was = g.evaluate("clearTimeout(__robot) || __ribbon.game.done")
    g.click(".be .main")
    g.wait_for_selector(".pad.on", timeout=15000)
    # And nobody touches anything: the four lives go away
    g.wait_for_selector(".be .st", timeout=60000)
    assert f"{was} compases" in g.inner_text(".be"), g.inner_text(".be")
    fits(a, "beats-done")
    g.click("header .btn")

    g.click(".row:has-text('Círculos de ritmo')")
    g.wait_for_selector(".show")
    fits(a, "slices")
    g.click(".chip:has-text('Rápido')")
    g.click(".over .main")
    a.wait("window.__slices")
    robot(g, ".stage", "__slices", "discs")
    a.wait("__slices.game.right >= 2", 30)
    assert g.evaluate("__slices.game.lives") == 4
    fits(a, "slices-on")
    g.evaluate("clearTimeout(__robot)")
    g.wait_for_selector(".over .big.num", timeout=60000)
    assert "mejor marca" in g.inner_text(".over")
    assert not a.errors, a.errors


def practise(a):
    "practice made on the spot, in a lesson: a rhythm on the ribbon until it comes out, and notes that wait, by name and on the drawing"
    g = a.g
    asks = (
        {"step": 5, "goal": 3},
        {"notes": ["G4", "A4", "B4"], "fresh": ["B4"], "goal": 2},
        {"notes": ["D4", "E4", "F#4", "G4"], "key": 2, "on": "keys", "goal": 2},
    )
    a.academy(
        {
            "units": [
                {
                    "id": "a",
                    "grade": 1,
                    "title": "Unit a",
                    "aim": "An aim.",
                    "lessons": ["one"],
                }
            ],
            "lessons": [
                {
                    "id": "one",
                    "title": "The one",
                    "steps": [{"says": "Go.", "practise": x} for x in asks],
                }
            ],
        },
        {},
    )
    g.set_viewport_size({"width": 360, "height": 740})
    a.enter()
    g.click("nav >> text=Clase")
    g.click(".ask .op >> nth=0")
    g.click("text=Este es mi curso")
    g.click(".now .main")
    g.wait_for_selector(".pr .band")
    g.click(".pad")
    a.wait("window.__ribbon")
    robot(g, ".pad", "__ribbon", "bars")
    a.wait("__ribbon.game.done >= 1", 30)
    seen = """(x) => { const r = document.querySelector(x).getBoundingClientRect(),
        end = document.querySelector('footer').getBoundingClientRect().top; return r.top >= 0 && r.bottom <= end + 4; }"""
    assert g.evaluate(seen, ".pr .band") and g.evaluate(seen, ".pr .pad"), (
        "the ribbon and the drum, together"
    )
    a.shot("practise-drum")
    fits(a, "practise-drum")
    g.wait_for_selector(".pr .done", timeout=30000)
    g.evaluate("clearTimeout(__robot)")
    next_ = "footer .btn >> nth=-1"
    g.click(next_)

    # By name: a wrong one is told, and the ribbon waits
    g.wait_for_selector(".wa .names")
    ask = lambda: g.evaluate("__wait.next()")
    SAID = {
        "C": "Do",
        "D": "Re",
        "E": "Mi",
        "F": "Fa",
        "G": "Sol",
        "A": "La",
        "B": "Si",
    }
    g.click(".wa .names button:text-is('Do')")
    a.wait("document.querySelector('.pg .te p').innerText.includes('Esa no')")
    a.shot("practise-names")
    fits(a, "practise-names")
    for _ in range(40):
        if g.locator(".pr .done").count():
            break
        g.click(f".wa .names button:text-is('{SAID[ask()['step']]}')")
    assert g.locator(".pr .done").count()
    g.click(next_)

    # On the drawing, with the signature
    g.wait_for_selector(".wa .hd path >> nth=2")
    a.shot("practise-keys")
    fits(a, "practise-keys")
    for _ in range(40):
        if g.locator(".pr .done").count():
            break
        k = g.locator(f".touch [data-part=k{ask()['midi']}]").first
        k.dispatch_event("focus")
        k.press("Enter")
        time.sleep(0.05)
    assert g.locator(".pr .done").count()
    assert not a.errors, a.errors


def halves(a):
    "a recording that was kept in halves, or empty, is not found broken for ever: it is downloaded again; and one that comes cut says so, and can be tried again"
    g = a.g
    a.enter()
    a.open("Los tres Reyes")
    a.wait("__stand.s.phase === 'ready'", 40)
    long = g.evaluate("__app.duration")
    keep = """async (n) => { const c = await caches.open('bt-content-v1'), k = (await c.keys()).find((r) => r.url.includes('/tres-reyes/backing.mp3')), b = await (await c.match(k)).arrayBuffer();
        await c.put(k, new Response(b.slice(0, b.byteLength * n))); return b.byteLength }"""
    size = "caches.open('bt-content-v1').then(async (c) => (await (await c.match((await c.keys()).find((r) => r.url.includes('/tres-reyes/backing.mp3')))).arrayBuffer()).byteLength)"
    for part in (0.5, 0):
        whole = g.evaluate(keep, part)
        g.goto(URL)
        g.click("nav >> text=Biblioteca")
        a.open("Los tres Reyes", False)
        g.click(".acts .main")
        a.wait("window.__stand?.s.phase === 'ready'", 40)
        assert (
            abs(g.evaluate("__app.duration") - long) < 0.01
            and g.evaluate(size) == whole
        ), part
    # It comes cut: nothing is kept, and the button gets it
    g.evaluate("caches.delete('bt-content-v1')")
    cut = [True]

    def half(r):
        if not cut[0]:
            return r.continue_()
        r.fulfill(status=200, content_type="audio/mpeg", body=r.fetch().body()[:90000])

    a.c.route("**/tres-reyes/backing.mp3*", half)
    g.goto(URL)
    g.click("nav >> text=Biblioteca")
    a.open("Los tres Reyes", False)
    g.click(".acts .main")
    g.wait_for_selector(".wait >> text=La música no ha llegado entera", timeout=40000)
    a.shot("halves")
    cut[0] = False
    g.click(".wait .main")
    a.wait("window.__stand?.s.phase === 'ready'", 40)
    assert g.evaluate("__app.duration") == long


def survive(a):
    "the rain without an end: the tune goes round, what gets away takes lives, and without any it is over; a pause may end it too, and the level is kept"
    g = a.g
    a.enter()
    to_settings(g)
    g.locator('input[aria-label="Volumen general"]').fill("20")
    g.click("nav >> text=Biblioteca")
    a.open("Suenan las campanas", False)
    g.click("text=Jugar con ella")
    # The volume of the app itself, at almost nothing: it is said, and put right from here
    assert "20 %" in g.inner_text(".fa")
    a.shot("faint")
    g.click(".fa >> text=Subirlo")
    assert not g.locator(".fa").count()
    g.click(".ways button:has-text('Supervivencia')")
    g.click(".go")
    a.wait(
        "document.querySelector('.road:not(.dim)') && window.__app.where().state === 'play'",
        60,
    )
    assert g.locator(".hs .on").count() == 5
    a.wait("__endless.lives <= 3", 40)
    assert g.locator(".hs .on").count() <= 3
    a.shot("survive")
    g.wait_for_selector(".fin", timeout=40000)
    g.wait_for_selector(".fin .bt.open", timeout=20000)
    assert "Nivel 1" in g.inner_text(".fin"), g.inner_text(".fin")
    # Again: in the same theatre, that is not made another time, and with all that sounded
    g.evaluate("window.__one = __road; window.__run0 = __run; 0")
    g.click(".fin >> text=Otra vez")
    a.wait(
        "window.__run !== __run0 && document.querySelector('.road:not(.dim)') && __app.where().state === 'play'",
        60,
    )
    assert g.evaluate("__road === __one || !('rung' in __road)")
    assert g.locator(".hs .on").count() == 5
    a.wait("__endless.quick", 20)
    a.shot("survive-again")
    # Somebody who misses nothing: another turn, and higher, with everything in its place
    g.click(".fin .btn.main")
    a.wait(
        "window.__app.where().state === 'play' && !document.querySelector('.box') && __endless.lives === 5",
        60,
    )
    g.evaluate(
        "{ const seen = new WeakSet(); window.__off = 0; setInterval(() => { if (document.querySelector('.box, .fin')) return; const now = __heard(performance.now()), w = __app.where(); __off = Math.max(__off, Math.abs(__endless.time(w.pass, w.media) - now)); for (const x of __run.gems) if (x.is === 'coming' && !seen.has(x) && now >= x.at) { seen.add(x); const key = 'dfjk'[x.lane], code = key; dispatchEvent(new KeyboardEvent('keydown', { key, code })); setTimeout(() => dispatchEvent(new KeyboardEvent('keyup', { key, code })), (x.end - x.at) * 1000 + 40); } }, 8); } 0"
    )
    a.wait("__app.where().pass === 1 && __endless.level === 3", 60)
    assert g.locator(".hs .on").count() == 5 and "Nivel 3" in g.inner_text(".ti")
    assert g.evaluate("__run.gone") == 0 and g.evaluate("__off") < 0.03, g.evaluate(
        "[__run.gone, __off]"
    )
    g.keyboard.press("Escape")
    g.click(".box button:has-text('Terminar aquí')")
    g.wait_for_selector(".fin .bt.open", timeout=20000)
    assert "Nivel 3" in g.inner_text(".fin")
    g.click(".fin .btn >> text=Otra >> nth=-1")
    assert not a.errors, a.errors


def rungs(a):
    "the theatre of the rain: still if it is asked for, and lighter by itself if the pictures take too long, also in the middle of a game"
    g = a.g
    a.enter()
    a.open("Suenan las campanas", False)
    g.click("text=Jugar con ella")
    ready = "document.querySelector('.road:not(.dim)') && window.__app.where().state === 'play'"
    looks = "[__road.rung, __road.backdrop?.visible, __road.house?.visible]"

    def leave():
        g.go_back()
        g.click(".box .quiet")
        g.wait_for_selector(".stage", state="detached")
        g.goto(URL)
        g.click("nav >> text=Biblioteca")
        a.open("Suenan las campanas", False)
        g.click("text=Jugar con ella")

    g.click(".hl .chip >> text=Quieto")
    g.click(".go")
    a.wait(ready, 60)
    rung, photo, house = g.evaluate(looks)
    assert rung >= 3 and photo and not house, (rung, photo, house)
    # Another size: other photographs
    g.set_viewport_size({"width": 900, "height": 412})
    time.sleep(0.6)
    assert g.evaluate(
        "__road.photos[1].image.width === document.querySelector('canvas').width"
    )
    a.shot("rungs-still")
    leave()
    # It goes by, and nothing stops it but its own steps
    g.click(".hl .chip >> text=En movimiento")
    g.click(".go")
    a.wait(ready, 60)
    rung, photo, house = g.evaluate(looks)
    assert rung < 3 and house and not photo, (rung, photo, house)
    # Pictures of 100 ms: the hall stays still, and it is remembered
    g.evaluate(
        "__road.pace = 'auto'; __road.step(0); window.__was = __road.draw; __road.draw = function (...x) { const t = performance.now() + (this.rung < 3 ? 100 : 0); __was.apply(this, x); while (performance.now() < t); }; 0"
    )
    a.wait("__road.rung >= 3", 15)
    rung, photo, house = g.evaluate(looks)
    assert photo and not house and not a.errors, (rung, photo, house, a.errors)
    a.shot("rungs-fall")
    # And it is remembered, once it is seen that it was of use
    for _ in range(20):
        if any(x.get("rung", 0) >= 3 for x in a.db("kv") if isinstance(x, dict)):
            break
        time.sleep(0.5)
    else:
        raise AssertionError(g.evaluate("[__road.rung, __road.before]"))
    leave()
    # A device that cannot even with that one has the road alone
    g.click(".hl .chip >> text=Automático")
    g.click(".op [role=switch]:has-text('El teatro')")
    assert not g.locator(".hl").count()
    g.click(".op [role=switch]:has-text('El teatro')")
    cdp = a.c.new_cdp_session(g)
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": 20})
    g.click(".go")
    a.wait("window.__app.playing", 90)
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1})
    a.wait(ready, 30)
    print(
        "   twenty times slower:",
        g.evaluate("__road.rung ?? 'flat'"),
        g.evaluate("JSON.stringify(__road.tried ?? 0)"),
    )
    assert g.evaluate("__road.rung ?? 9") >= 3


def fit(a):
    "the speaker is set by ear, with a ball and a knock that no speaker sleeps through; then it is known what the microphone takes, and when the speaker is another one"
    g = a.g
    a.c.add_init_script(
        """(() => { const f = AudioNode.prototype.connect; AudioNode.prototype.connect = function (d, ...r) { if (d instanceof AudioDestinationNode) { const c = d.context;
          if (!c.__an) { c.__an = c.createAnalyser(); c.__an.fftSize = 4096; window.__an = c.__an } f.call(this, c.__an) } return f.call(this, d, ...r) } })()"""
    )
    a.c.add_init_script(
        "addEventListener('DOMContentLoaded', () => { " + MIC.split("\n")[0] + " })"
    )
    a.enter(kids=False)
    a.open("Suenan las campanas", False)
    g.click("text=Jugar con ella")
    g.click(".ways button:has-text('Con tu instrumento')")
    g.click("button:has-text('Altavoz')")
    g.wait_for_selector(".ball")
    # Every 50 ms, how loud it is: a knock every 1.2 s, and never silence
    loud = g.evaluate(
        """async () => { const l = [], b = new Float32Array(2048); for (let k = 0; k < 80; k++) { await new Promise((r) => setTimeout(r, 50)); __an.getFloatTimeDomainData(b); l.push(Math.sqrt(b.reduce((a, x) => a + x * x, 0) / b.length)) } return l }"""
    )[10:]
    knocks = sum(x > 0.05 and y <= 0.05 for x, y in zip(loud[1:], loud))
    print(
        f"   {knocks} knocks in 3.5 s, up to {max(loud):.2f}, and between them {min(loud):.4f}"
    )
    assert 2 <= knocks <= 4 and min(loud) > 0.003
    # The bluetooth speaker of this test takes nothing, and the microphone 150 ms
    for _ in range(2):
        g.click("[aria-label='Subir 10 milisegundos']")
    a.shot("fit")
    g.keyboard.press("Escape")
    g.wait_for_selector(".ball", state="detached")
    g.click(".go")
    g.wait_for_selector(".fin", timeout=80000)
    kept = """new Promise((ok) => { const r = indexedDB.open('backingtrainer'); r.onsuccess = () => { const q = r.result.transaction('kv').objectStore('kv').get('settings'); q.onsuccess = () => { r.result.close(); ok([q.result?.micTakes, q.result?.speakers]) } } })"""
    until = time.time() + 12
    while g.evaluate(kept)[0] is None and time.time() < until:
        time.sleep(0.3)
    mic, speakers = g.evaluate(kept)
    print("   the microphone takes", mic, speakers)
    # What both take together is what is measured; the first one begins in what the browser says, which changes
    assert mic is not None and abs(mic + speakers[0]["delay"] - 0.15) < 0.05, mic
    assert speakers[0]["byEar"]
    # The speaker is set and the microphone is known: from now on nothing is corrected, with the instrument nor with fingers
    set_ = speakers[0]["delay"]
    g.wait_for_selector(".fin .bt.open")
    for way in ("Con tu instrumento", "Solo el ritmo"):
        g.goto(URL)
        g.click("nav >> text=Biblioteca")
        a.open("Suenan las campanas", False)
        g.click("text=Jugar con ella")
        g.click(f".ways button:has-text('{way}')")
        g.click(".go")
        a.wait("window.__run && __app.playing && __app.log[0]", 40)
        assert g.evaluate("[__run.learns, __run.late, __app.lag]") == [False, 0, set_]
        g.go_back()
        g.click(".box .quiet")
        g.wait_for_selector(".stage", state="detached")
    # As late as a wireless one: from the next time it has a name of its own, and it is asked whether it is the one that sounds
    g.goto(URL)
    to_settings(g)
    g.click("button:has-text('Altavoz')")
    g.locator("dialog input[type=range]").fill("200")
    time.sleep(0.6)
    g.goto(URL)
    g.wait_for_selector("dialog >> text=¿Por dónde suena?")
    fits(a, "through")
    assert g.locator("dialog .main").inner_text().split() == [
        "Altavoz",
        "Bluetooth",
        "200",
        "ms",
    ]
    g.click("dialog >> text=Este dispositivo")
    g.wait_for_selector("dialog", state="detached")
    time.sleep(0.6)
    g.goto(URL)
    to_settings(g)
    assert not g.locator("dialog").count()
    assert "Este dispositivo" in g.inner_text("button:has-text('Altavoz')")
    assert not a.errors, a.errors


def games_played(a):
    "the rain of notes with the instrument: the microphone hears the band and somebody who plays, who skips a note, and plays another one that is not; nothing is tapped; and without leave for the microphone, it says so"
    g = a.g
    a.c.add_init_script(
        "window.__deny = true; addEventListener('DOMContentLoaded', () => { "
        + MIC.split("\n")[0].replace(
            "async () => {",
            "async () => { if (__deny) throw new DOMException('', 'NotAllowedError');",
        )
        + " })"
    )
    g.set_viewport_size({"width": 360, "height": 740})
    a.enter(kids=False)
    a.alone()
    g.click("nav >> text=Biblioteca")
    g.click("section:has(.gc) .hd button")
    g.click(".gc:has-text('Lluvia de notas')")
    g.fill(".sr input", "suenan las campanas")
    a.wait("document.querySelectorAll('.ls .row').length == 1")
    g.click(".ls .row")
    g.click(".ways button:has-text('Con tu instrumento')")
    fits(a, "hero-play-door")
    g.click(".go")
    g.wait_for_selector("[role=alert]:has-text('permiso')")
    g.evaluate("window.__deny = false")
    g.click(".go")
    a.wait("window.__app?.log[0] && window.__run && __app.playing", 40)
    # Whoever plays, does it when it is heard, and a little late. One of every eight is skipped, and another one is played a third too high.
    perform = """(more) => { const e = __app, c = e.ctx, l = e.log[0], G = __run.gems, out = []
          G.forEach((x, i) => { const is = i % 8 === 5 ? 'none' : i % 8 === 7 ? 'wrong' : 'right', t = l.play + (x.at - l.from) + e.lag + .02 + more
            out.push(is); if (is === 'none') return
            const o = c.createOscillator(), v = c.createGain(), end = t + Math.min(.9, ((G[i + 1]?.at ?? x.at + 1) - x.at) - .04)
            o.type = 'triangle'; o.frequency.value = 440 * 2 ** ((x.midi + (is === 'wrong' ? 4 : 0) - 69) / 12); o.connect(v).connect(__mic)
            v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(.35, t + .02); v.gain.setValueAtTime(.35, end - .03); v.gain.linearRampToValueAtTime(0, end); o.start(t); o.stop(end + .02) })
          return out }"""
    plan = g.evaluate(perform, 0)
    a.wait("__run.hits > 4", 40)
    a.shot("hero-play")
    a.wait("/Oigo/.test(document.querySelector('.hud').innerText)", 10)
    # A finger does nothing
    before = g.evaluate("[__run.score, __run.hits]")
    assert before[1] and not g.locator(".hud .ti:has-text('campanas')").count()
    g.wait_for_selector(".fin", timeout=70000)
    is_ = g.evaluate("__run.gems.map((x) => x.is === 'hit')")
    of = lambda what: [h for h, p in zip(is_, plan) if p == what]
    r, n, w = of("right"), of("none"), of("wrong")
    print(
        f"   caught {sum(r)} of {len(r)} right ones, {sum(n)} of {len(n)} skipped, {sum(w)} of {len(w)} wrong"
    )
    print("   how they were:", g.evaluate("__run.said"))
    assert sum(r) >= 0.9 * len(r) and sum(n) + sum(w) <= 0.25 * (len(n) + len(w))
    g.wait_for_selector(".fin .bt.open")
    kept = a.db("profiles")[0]["games"]
    assert any(k.endswith(":play") for k in kept), kept
    # Once more, with a speaker that takes half a second more than it says: it is found out, and nothing is lost for it
    g.evaluate("window.__run = null")
    g.click(".fin .bt .main")
    a.wait("window.__run && window.__app?.log[0] && __app.playing", 40)
    g.evaluate(perform, 0.5)
    a.wait("__run.hits > 10", 40)
    wait, hits, gone = g.evaluate("[__run.wait, __run.hits, __run.gone]")
    print(
        f"   half a second later: it waits {wait:.2f} s; {hits} caught and {gone} gone"
    )
    assert 0.6 < wait < 0.95 and gone <= 5
    g.go_back()
    g.click(".box .quiet")
    g.wait_for_selector(".sr")
    # And it lets go of the microphone
    a.wait(
        "!__mic.stream.active || __mic.stream.getTracks().every((t) => t.readyState === 'ended')",
        5,
    )
    assert not a.errors, a.errors


def games_alone(a):
    "the games with a work for one flute, that clicks so that nobody gets lost, and with a duet, where the other voice is heard"
    g = a.g
    a.flute()
    a.enter()
    level = lambda what: g.evaluate(
        LEVEL.replace("soloGain", what).replace("__stand.e", "__app")
    )
    a.open("Dos voces enamoradas", False)
    a.shot("solo-games")
    g.click("text=Jugar con ella")
    g.wait_for_selector(".ways")
    fits(a, "solo-rain")
    g.click(".go")
    a.wait("window.__app?.where()?.state === 'play'", 40)
    # Nobody taps: the melody goes down, and the click stays
    a.wait("__run.gone > 2", 20)
    a.shot("solo-rain-playing")
    l = [level("clickGain"), level("bandGain"), level("soloGain")]
    print("   nobody taps: the click, the band and the melody:", l)
    assert l[0] > 0.02 and not l[1] and l[2] < 0.1
    for title, band in (("Dos voces enamoradas", 0), ("Mazurca", 0.05)):
        g.goto(URL)
        g.click("nav >> text=Biblioteca")
        a.open(title, False)
        g.click("text=Recomponer su página rota")
        g.wait_for_selector(".ways")
        g.click(".go")
        a.wait("window.__app?.where()?.state === 'play'", 40)
        a.shot("solo-wind-" + title[:4])
        l = [level("bandGain"), level("soloGain")]
        print("  ", title, "the band and the melody:", l)
        assert l[1] > 0.05 and (l[0] > band if band else not l[0])
        assert g.evaluate("__wind.round.asked") > 5


def wind(a):
    "the score in the wind: with fingers on a phone, a whole page; on a tablet, some pieces lost, a wrong one, a pause, the screen turned, and the gaps tried again"
    g = a.g
    # Which piece sounds is asked to the audio, not to the game
    ASK = """() => { const w = window.__wind, m = window.__app?.where()?.media; if (!w || !w.room || m == null || !document.querySelector('.hand')) return null;
      let k = -1; w.scraps.forEach((s, i) => { if (m >= s.at) k = i }); const s = w.scraps[k]; if (!s) return null;
      const all = [...document.querySelectorAll('.hand')].map((e) => { const b = e.getBoundingClientRect(), x = w.scraps[+e.dataset.i];
        return { i: e.dataset.i, x: b.x + b.width / 2, y: b.y + b.height / 2, w: Math.min(b.width, b.height), right: !!x && w.same(x, s) } })
      return { k, is: w.round.is[k], since: m - s.at, left: s.until - m, all, glued: w.round.glued, wrong: w.round.wrong } }"""

    def door(title):
        g.click(".gc:has-text('La partitura al viento')")
        g.wait_for_selector(".ls .row")
        fits(a, "wind-choose")
        g.fill(".sr input", title)
        a.wait("document.querySelectorAll('.ls .row').length == 1")
        g.click(".ls .row")
        g.wait_for_selector(".ways")
        fits(a, "wind-door")

    def play(lose=0, stop=None):
        "touches the piece that sounds as soon as it is there, but for one of every `lose`"
        found, seen, end = 0, set(), time.time() + 110
        while not g.locator(".after").count():
            assert time.time() < end, "it never ends"
            s = g.evaluate(ASK)
            if (
                not s
                or s["is"] != "coming"
                or s["k"] in seen
                or s["since"] < 0.6
                or s["left"] < 0.5
            ):
                time.sleep(0.06)
                continue
            if stop and len(seen) >= stop[0]:
                stop[1](s)
                stop = None
                continue
            good = [x for x in s["all"] if x["right"]]
            assert good, f"the piece that sounds is not on the floor: {s}"
            assert all(x["w"] >= 40 for x in s["all"]), s
            seen.add(s["k"])
            if lose and len(seen) % lose == 0:
                continue
            g.touchscreen.tap(good[0]["x"], good[0]["y"])
            is_ = g.evaluate("(k) => __wind.round.is[k]", s["k"])
            assert is_ == "glued", (is_, s)
            found += 1
        return found, len(seen)

    g.set_viewport_size({"width": 360, "height": 740})
    a.enter(kids=False)
    a.alone()
    g.click("nav >> text=Biblioteca")
    g.click("text=Ejercicios")
    door("suenan las campanas")
    g.click(".go")
    g.wait_for_selector(".ps", timeout=40000)
    # The first time, the first one goes by itself
    a.wait("document.querySelector('.fg')", 25)
    a.shot("wind-example")
    n, seen = play()
    print("  ", n, "pieces found, of", seen)
    fits(a, "wind-end")
    r = g.evaluate("({ is: __wind.round.is, wrong: __wind.round.wrong })")
    assert n == seen >= 4 and set(r["is"]) == {"given", "glued"} and not r["wrong"], r
    assert "La página está entera" in g.inner_text(".after")
    (key, best), *_ = a.db("profiles")[0]["games"].items()
    assert key == "bells-do-ring:wind-breeze", key
    assert best["score"] == 100 and best["stars"] == 3, best
    # And now it is heard from where it is touched
    g.click(".pg button >> nth=2")
    a.wait("document.querySelector('.pg .on') && __app.playing")
    s = g.evaluate("[__app.where().media, __wind.scraps[2].at]")
    assert abs(s[0] - s[1]) < 1.5, s
    g.click(".hear")
    assert not g.evaluate("__app.playing")
    g.click("text='Otra obra'")
    g.wait_for_selector(".ls .row")
    g.click("header .btn")

    # A tablet, with one of every three lost
    g.set_viewport_size({"width": 1180, "height": 820})
    door("Duerme, niñito")

    def between(s):
        bad = next(x for x in s["all"] if not x["right"])
        g.touchscreen.tap(bad["x"], bad["y"])
        now = g.evaluate("({ wrong: __wind.round.wrong, glued: __wind.round.glued })")
        assert now == {"wrong": s["wrong"] + 1, "glued": s["glued"]}, now
        g.click(".ps")
        g.wait_for_selector(".box")
        fits(a, "wind-pause")
        was = g.evaluate("__app.playing")
        assert not was
        g.set_viewport_size({"width": 820, "height": 1180})
        g.click(".box .main")
        g.wait_for_selector(".ps")
        a.wait("__app.where()?.state === 'play'")
        a.shot("wind-turned")

    g.click(".go")
    g.wait_for_selector(".ps", timeout=40000)
    n, seen = play(lose=3, stop=(2, between))
    lost = g.evaluate("__wind.round.gaps.length")
    print("  ", n, "found and", lost, "lost, of", seen)
    fits(a, "wind-gaps")
    assert lost == seen - n > 0 and g.locator(".pg .gap").count() == lost
    assert g.evaluate("__wind.round.wrong") == 1
    all_ = g.evaluate("__wind.scraps.length")
    assert f"{all_ - lost} de {all_}" in g.inner_text(".after h2")
    # Only the gaps, and with them the page is whole
    g.click(".bt .main")
    g.wait_for_selector(".ps", timeout=20000)
    n, seen = play()
    assert n == lost == seen, (n, seen, lost)
    g.wait_for_selector("text=ya no queda ningún hueco")
    best = a.db("profiles")[0]["games"]["schlaf-kindlein:wind-breeze"]
    assert best["score"] == 100 and best["stars"] < 3, best
    assert not a.errors, a.errors


ALL = [
    awake,
    exam,
    games,
    rhythms,
    practise,
    wind,
    games_alone,
    games_played,
    halves,
    rungs,
    survive,
    fit,
    english,
    panels,
    upgrade,
    marks,
    paper,
    pencils,
    private,
    libraries,
    second,
    hostile,
    teacher,
    leads,
    week,
    teaching,
    remind,
    goals,
    look_back,
    memory,
    nursery,
    lesson,
    whole_class,
    doing,
    theory,
    training,
    course,
    drumming,
    byear,
    school,
    classes,
    stats,
    finish,
    loops,
    rounds,
    rounds_held,
    rounds_phone,
    options,
    versions,
    everything,
    catalogue,
    bring,
    offline,
    novelties,
    ticking,
    renews,
    turn,
    kids,
    alone,
    drills,
    bench,
    tuning,
    tuner,
    mic_check,
    ear,
    follow,
    silence,
    dark,
    touch,
    cursor,
    solo,
    taste,
    duet,
    phrasing,
    listening,
    narrow,
    work,
    further,
    favourites,
    looks,
    name,
    install,
    smooth,
]
if __name__ == "__main__":
    names = [x for x in sys.argv[1:] if "/" not in x]
    bad = 0
    with sync_playwright() as p:
        PLAYWRIGHT = p
        for f in ALL:
            if names and f.__name__ not in names:
                continue
            a = App(
                p,
                gpu=f is smooth,
                mobile=f is smooth,
                locale="de-DE" if f in (english, panels) else "es-ES",
            )
            t = time.time()
            try:
                f(a)
                assert not a.errors, a.errors[:4]
                print(f"ok   {f.__name__}: {f.__doc__} ({time.time() - t:.0f} s)")
            except Exception as e:
                bad += 1
                print(
                    f"FAIL {f.__name__}: {type(e).__name__} {str(e)[:900]}\n     line {traceback.extract_tb(e.__traceback__)[1 if len(traceback.extract_tb(e.__traceback__)) > 1 else 0].lineno}  page errors: {a.errors[:4]}"
                )
                if "crashed" not in str(e):
                    a.shot("FAIL-" + f.__name__)
            a.b.close()
    sys.exit(bad)
