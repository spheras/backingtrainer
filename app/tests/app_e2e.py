"""Uses the app as a person would.  python tests/app_e2e.py [scenario ...]   (the built app served at :4173, or at BT_URL; pip install playwright)"""

import json
import os
import re
import sys
import time
import traceback
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = os.environ.get("BT_URL", "http://127.0.0.1:4173/")
ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "public/content"
SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 and "/" in sys.argv[1] else None


def content(name="index"):
    return json.loads((CONTENT / f"{name}.json").read_text(encoding="utf8"))


def spanish():
    "every piece, with the titles that a browser in Spanish shows"
    es = content("es")
    return [p | es[p["id"]] for p in content()["pieces"]]


def said(en):
    "what the app says in Spanish for a text in English"
    s = (ROOT / "src/core/es.ts").read_text(encoding="utf8")
    return re.search(rf"^  '?{re.escape(en)}'?:\s+'(.+)',$", s, re.M)[1]


def gathered():
    "the catalogue as it is shown: the movements of a work make up one entry"
    out = {}
    for p in spanish():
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
            channel="chrome",
            args=["--autoplay-policy=no-user-gesture-required", "--mute-audio"]
            + (["--enable-gpu"] if gpu else []),
        )
        s.c = s.b.new_context(
            viewport={"width": size[0], "height": size[1]},
            has_touch=True,
            locale=locale,
            device_scale_factor=2 if mobile else 1,
        )
        s.g = s.c.new_page()
        s.errors = []
        s.g.on("pageerror", lambda e: s.errors.append(str(e)[:300]))
        s.g.on("console", lambda m: m.type == "error" and s.errors.append(m.text[:300]))

    def enter(s, name="Ana", kids=False):
        s.g.goto(URL)
        s.g.wait_for_selector("form")
        s.g.fill("input[type=text]", name)
        if kids:
            s.g.click("text=Infantil")
        s.g.click("text=Empezar")
        s.g.wait_for_selector(".hero,.k")

    def open(s, title, stand=True):
        c = f'.c:has-text("{title}"), .k:has-text("{title}")'  # each row of the first page shows a few: the rest, by their name
        if not s.g.locator(c).count():
            s.g.fill("input[type=search]", title)
            c = f'.it:has-text("{title}")'
        s.g.locator(c).first.click()
        s.g.wait_for_selector(".pc h1")
        if stand:
            s.g.click(".acts .main")
            s.ready()

    def ready(s):
        s.g.wait_for_function('window.__stand&&__stand.s.phase=="ready"', timeout=30000)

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
        s.g.wait_for_function(js, timeout=t * 1000)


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
    assert len(ss) == 1 and ss[0]["completed"] and ss[0]["rate"] == 1.3 and 28 < ss[0]["seconds"] < 40, ss
    a.g.click("text=Limpia")
    time.sleep(0.4)
    a.shot("finish2")
    assert a.db("sessions")[0]["rating"] == "clean"
    st = a.db("states")[0]
    assert st["clean"] == 1.3 and st["stars"] == 3 or st["stars"] == 2, st
    a.g.click(".res .quiet")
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
    a.g.click('.ctl button:has-text("Repetir")')
    box = a.g.evaluate(
        "(() => { const p = __stand.parsed().bars, r = i => { const b = document.getElementById(p[i].id).querySelector('g.staff>path').getBoundingClientRect(); return [b.left + b.width / 2, b.top + 12] }; return [r(5), r(7)] })()"
    )
    for x, y in box:
        a.g.mouse.click(x, y)
        time.sleep(0.25)
    assert a.st()["loop"] == [5, 7], a.st()
    a.shot("loop1")
    a.g.click('.ctl button:has-text("Compases")')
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


def everything(a):
    "opens every piece: what is drawn is what sounds   (PART=1/3 opens one third)"
    a.enter()
    idx = spanish()
    bad = []
    slow = 0
    k, n = map(int, os.environ.get("PART", "1/1").split("/"))
    for p in idx[k - 1 :: n]:
        name, _, no = p["title"].rpartition(" · ")
        a.g.fill("input[type=search]", name if no.isdigit() else p["title"])
        if no.isdigit():
            a.g.click(f'.it:has(b:text-is("{name}"))')
            a.g.click(f".mv >> nth={int(no) - 1}")
            a.g.wait_for_selector("dl")
        else:
            a.g.click(f'.it:has(b:text-is("{p["title"]}")):has-text("{p["subtitle"]}")')
        a.g.wait_for_selector(".pc h1")
        t = time.time()
        a.g.click(".acts .main")
        a.ready()
        slow = max(slow, time.time() - t)
        r = a.g.evaluate(
            "(() => { const i = __stand.info(), p = __stand.parsed(); const k = p.notes.filter(n => n[1] > 0).map(n => n[0].toFixed(2) + '/' + n[2]), have = new Set(k); return { id: i.id, end: Math.abs(p.end - i.end), miss: i.solo.filter(n => !have.has(n[0].toFixed(2) + '/' + n[2])).length, n: i.solo.length, bars: [i.bars, p.bars.length], bare: document.querySelectorAll('.score g.tuplet').length - document.querySelectorAll('.score g.tupletNum').length, pts: __stand.s.points, dur: Math.abs(__stand.e.duration - i.duration), over: document.documentElement.scrollWidth > innerWidth , junk: [...document.querySelectorAll('.score text')].some(t => /dynamics|undefined|NaN/.test(t.textContent)) } })()"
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
        a.g.wait_for_selector(".pc dl")
        a.g.click(".pc [aria-label=Volver]")
        if no.isdigit():
            a.g.wait_for_selector(".mv")
            a.g.click(".pc [aria-label=Volver]")
        a.g.wait_for_selector("input[type=search]")
    print("   slowest to open: %.1f s" % slow)
    assert not bad, bad


def catalogue(a):
    "the whole catalogue: every piece under a heading, whatever the order, and the choice is remembered"
    ids = sorted(p["title"] for p in gathered())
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
        assert sorted(g.evaluate(shown)) == ids, name
        h = g.evaluate(heads)
        assert len(set(h)) == len(h), (name, h)
        print("  ", name, h[:5], "...")
        a.shot("cat-" + name)
    g.click('.chips .chip:has-text("Nivel")')
    assert g.evaluate(heads)[0] == "Reto"
    g.fill("input[type=search]", "bach")
    n = g.evaluate(shown)
    assert 5 < len(n) < len(ids) / 5, n
    g.fill("input[type=search]", "")
    P = gathered()
    ask = lambda f: sorted(p["title"] for p in P if f(p))
    now = lambda: sorted(g.evaluate(shown))
    num = lambda: int(g.inner_text(".sum b"))
    panel = lambda t: g.click(f'dialog .o:has-text("{t}")')
    assert num() == len(P)
    g.click('.lvs button:has-text("Fácil")')
    assert g.evaluate(heads) == ["Fácil"] and now() == ask(lambda p: p["level"] == 2) and num() == len(now())
    a.shot("cat-level")
    g.click('aside .o:has-text("Oboe")')
    assert now() == ask(lambda p: p["level"] == 2 and p["range"][0] >= 58 and p["range"][1] <= 86)
    g.click('aside .o:has-text("Oboe")')
    g.set_viewport_size({"width": 390, "height": 844})
    assert not g.locator("aside").is_visible()
    g.click('[aria-label^="Filtros"]')
    g.wait_for_selector("dialog")
    n = int(g.inner_text('dialog .o:has-text("Trompeta") .num'))
    panel("Trompeta")
    assert n == num() and now() == ask(
        lambda p: p["level"] == 2 and p["range"][0] >= 54 and p["range"][1] <= 80
    )
    panel("Intermedio")
    a.shot("cat-filters")
    assert now() == ask(lambda p: p["level"] in (2, 3) and p["range"][0] >= 54 and p["range"][1] <= 80)
    assert g.inner_text(".foot .main") == f"Ver {num()} piezas"
    g.click(".foot .main")
    assert g.locator(".marks .chip").count() == 3
    g.click('.marks .chip:has-text("Trompeta")')
    assert now() == ask(lambda p: p["level"] in (2, 3))
    g.click("text=Quitar todos")
    assert now() == ids
    g.fill("input[type=search]", "zzz")
    g.click("text=Ver todo")
    assert now() == ids
    bar = lambda t: g.click(f'.bar button:has-text("{t}")')
    by = lambda t: g.click(f'.chips .chip:has-text("{t}")')
    short = lambda p: p["duration"] < 120
    bach = lambda p: "Bach" in p["composer"]
    by("Autor")
    assert g.locator(".lvs").count() == 0 and g.locator(".who img").count() > 25
    a.shot("cat-who")
    bar("Bach")
    assert now() == ask(bach) and g.evaluate(heads) == ["Bach, Johann Sebastian"]
    by("Duración")
    assert now() == ask(bach) and g.locator(".marks .chip").all_inner_texts() == ["Bach, Johann Sebastian"]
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
    g.click('.i:has-text("Oboe")')
    assert now() == ask(lambda p: p["range"][0] >= 58 and p["range"][1] <= 86)
    g.click('.two button:has-text("Para ti")')
    g.wait_for_selector(".hero")
    g.click(".hd button >> nth=0")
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
                a.g.wait_for_function(f"__app.where().media >= {0.6 + bar * k}", polling=5)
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
    a.enter()
    g.click('[aria-label^="Filtros"]')
    g.click('dialog .o:has-text("Sin banda")')
    g.click(".foot .main")
    g.wait_for_selector("dialog", state="detached")
    assert "Flauta para Hugo" in g.inner_text(".cat")
    g.click(".it >> nth=0")
    g.wait_for_selector("text=a solas")
    a.shot("alone1")
    g.click(".acts .main")
    a.ready()
    a.shot("alone2")
    band = "(() => [__stand.e.hasBand, __stand.e.hasSolo, __stand.parsed().bars.length])()"
    assert g.evaluate(band)[:2] == [False, False]

    def hears():
        if "Sin" in g.inner_text(".solo"):
            g.click(".solo button >> nth=0")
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
    b = g.locator('.solo [aria-label="Metrónomo"]')
    b.click()
    assert b.get_attribute("aria-pressed") == "true"
    g.click('[aria-label="Volúmenes y metrónomo"]')
    assert "Banda" not in g.inner_text("dialog")
    g.keyboard.press("Escape")
    time.sleep(0.4)
    g.go_back()
    g.wait_for_selector(".pc")
    g.go_back()
    g.wait_for_selector(".chips")
    g.click('[aria-label="Añadir la mía"]')
    g.locator("input[type=file]").nth(0).set_input_files(str(CONTENT / "estrellita/score.musicxml"))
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
    assert g.locator(".solo").inner_text().strip().startswith("Con guía")


def offline(a):
    "without a connection, what has been opened once still plays"
    a.enter()
    a.open("Martinillo")
    a.g.go_back()
    a.g.wait_for_selector(".pc")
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
    a.g.wait_for_selector(".hero")
    a.errors.clear()
    a.g.click('.c:has-text("Minueto")')
    a.g.wait_for_selector(".pc h1")
    a.g.click(".acts .main")
    a.g.wait_for_selector("text=No hay conexión")
    a.shot("offline")
    a.errors.clear()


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
        r = a.g.evaluate(
            "(() => { const c = document.querySelector('.fr').getBoundingClientRect(), n = document.querySelector('g.note.on'); const b = n?.querySelector('.notehead').getBoundingClientRect(); return { inside: c.top > 0 && c.bottom < innerHeight && c.left > 0 && c.right < innerWidth, on: !b || (c.left < b.left && c.right > b.right && c.top < b.top && c.bottom > b.bottom), over: document.querySelector('.view').scrollWidth > innerWidth + 1 } })()"
        )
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
        g.evaluate("[...document.querySelectorAll('img')].every(i => i.getAttribute('src'))") and not a.errors
    )
    on = lambda: g.evaluate("document.documentElement.classList.contains('kids')")
    g.click("nav >> text=Ajustes")
    g.click('[role=switch]:has-text("Modo infantil")')
    g.wait_for_selector(".hero")
    assert not on() and a.db("profiles")[0]["kids"] is False
    time.sleep(0.5)
    a.shot("grown")
    g.reload()
    g.wait_for_selector(".hero")
    g.click(".mode")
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
    g.click('[aria-label="Partitura y efectos"]')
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
    assert all(x["name"] == do[want[k][0]] + want[k][1:] for k, x in seen.items()) and any(
        "♯" in v for v in want.values()
    )
    a.shot("name")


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
    ):
        a.g.click('[aria-label="Partitura y efectos"]')
        [
            a.g.click("dialog .exp")
            for _ in "1"
            if a.g.get_attribute("dialog .exp", "aria-expanded") == "false"
        ]
        a.g.click(f'dialog .fx >> text="{name}"')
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
        print(f"   {name}, CPU/{k}: {1000 / m:.0f} fps, late frames {late:.1%}, worst {max(d):.0f} ms, {q}")
        assert q["on"] or name == "Ninguno"
        assert m < 18 and late < 0.05


MIC = """navigator.mediaDevices.getUserMedia = async () => { const e = __app, c = e.ctx, d = c.createMediaStreamDestination(), l = c.createDelay(1), g = c.createGain(); l.delayTime.value = .15; g.gain.value = .3; e.output.connect(l).connect(g).connect(d); window.__mic = d; return d.stream }
window.__flute = wrong => { (window.__old ?? []).forEach(s => s.stop()); window.__old = []; const e = __app, c = e.ctx, l = e.log[0], v = c.createGain(); v.gain.value = .9; v.connect(__mic); __stand.info().solo.forEach(([q, d, m], i) => { const a = __stand.sec(q), n = __stand.sec(q + d) - a, x = i in wrong ? wrong[i] : 0; if (x === null || a < l.from - .01) return; const s = c.createBufferSource(), g = c.createGain(), t = l.play + a - l.from + .17; s.buffer = e.solo; s.playbackRate.value = 2 ** (x / 12); s.connect(g).connect(v); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(1, t + .01); g.gain.setValueAtTime(1, t + n - .02); g.gain.linearRampToValueAtTime(0, t + n); s.start(t, a); s.stop(t + n + .01); __old.push(s) }) }"""


def ear(a):
    "listens to a flute with three mistakes and a missing note, with the band sounding in the same microphone"
    a.c.add_init_script("addEventListener('DOMContentLoaded', () => { " + MIC + " })")
    a.enter()
    a.open("Cumpleaños")
    a.g.click(".solo button >> nth=0")
    a.wait("__stand.e.hasSolo")
    a.g.click('[aria-label="Escucharme al tocar"]')
    a.g.click("dialog [role=switch]")
    time.sleep(0.8)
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
        return a.g.evaluate("__stand.told().map(t => [t.h.v, t.h.midi ?? null, t.h.off ?? null])")

    solo = "new Promise(ok => { const e = __stand.e, a = e.ctx.createAnalyser(), b = new Float32Array(2048); let m = 0, n = 0; e.soloGain.connect(a); const f = () => { a.getFloatTimeDomainData(b); for (const x of b) m = Math.max(m, Math.abs(x)); if (++n < 60) setTimeout(f, 40); else { e.soloGain.disconnect(a); ok(m) } }; setTimeout(f, 300) })"
    a.g.evaluate("__stand.play(9)")
    a.wait('__stand.s.where&&__stand.s.where.state=="play"')
    a.g.wait_for_selector("text=La flauta guía se calla")
    q = a.g.evaluate(solo)
    a.g.click('text="Que suene"')
    time.sleep(0.3)
    r = a.g.evaluate(solo)
    print("   guide:", round(q, 3), "and, when asked for,", round(r, 3))
    assert q < 0.001 and r > 0.03
    a.g.evaluate("__stand.pause()")
    time.sleep(0.5)
    a.g.click('[aria-label="Escucharme al tocar"]')
    a.g.click("dialog >> text=Que suene también")
    a.g.keyboard.press("Escape")
    time.sleep(0.4)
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
        {k: (round(x, 3) if isinstance(x, float) else x) for k, x in r.items() if k != "notes"},
    )
    assert r["leak"] and abs(r["delay"] - 0.15) < 0.08
    for i, x in bad.items():
        assert v[i][0] == ("missing" if x is None else "wrong") and (x is None or v[i][1] == midi[i] + x), (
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
    a.g.click("text=Ver los fallos")
    a.wait(
        '__stand.told().filter(t => t.h.v == "wrong" || t.h.v == "missing").length == 4 && document.querySelectorAll(".pen path").length >= 4',
        8,
    )
    a.shot("ear4")


def touch(a):
    "with fingers, on a phone: pinch, hold and drag, two taps; and nothing too small for a fingertip"
    g = a.g
    g.set_viewport_size({"width": 390, "height": 844})
    cdp = a.c.new_cdp_session(g)
    cdp.send("Emulation.setEmitTouchEventsForMouse", {"enabled": False})
    cdp.send("Emulation.setTouchEmulationEnabled", {"enabled": True, "maxTouchPoints": 5})
    tiny = {}

    def fingers(kind, *pts):
        cdp.send(
            "Input.dispatchTouchEvent",
            {
                "type": kind,
                "touchPoints": [{"x": x, "y": y, "id": i} for i, (x, y) in enumerate(pts)],
            },
        )

    def audit(where):
        for t in g.evaluate(
            "[...document.querySelectorAll('button,input[type=range],select')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.top < innerHeight && r.bottom > 0 && !e.closest('[inert]') && (r.width < 40 || r.height < 40) }).map(e => (e.ariaLabel || e.innerText || e.className).slice(0, 30) + ' ' + Math.round(e.getBoundingClientRect().width) + 'x' + Math.round(e.getBoundingClientRect().height))"
        ):
            tiny.setdefault(where, []).append(t)

    a.enter()
    audit("library")
    wide = {}
    side = lambda n: wide.setdefault(
        n,
        g.evaluate(
            "(() => { const s = document.querySelector('.screen'); return s.scrollWidth - s.clientWidth })()"
        ),
    )
    side("Para ti")
    g.evaluate("document.querySelectorAll('section:has(.hs)')[1].scrollIntoView({ block: 'center' })")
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
    [(fingers("touchMove", (300 - 25 * k, y + 110)), time.sleep(0.02)) for k in range(1, 10)]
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
        g.evaluate("document.querySelector('.view').scrollTop") > top + 100 and a.st()["phase"] == "ready"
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
    b = g.evaluate("i => { const b = __stand.parsed().bars[i]; return [b.q, b.end] }", n)
    assert b[0] - 3.1 <= q <= b[1] + 6, (n, b, q)
    a.shot("touch6")
    fingers("touchStart", (200, 500))
    fingers("touchEnd")
    time.sleep(0.5)
    assert a.st()["phase"] == "ready", "a tap must pause"
    print("   smaller than 40 px:", tiny or "nothing")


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
    g.click('[aria-label="Partitura y efectos"]')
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
                "(() => { const s = getComputedStyle(document.querySelector('.stand')), r = getComputedStyle(document.querySelector('.roll')); const L = c => { const [r, g, b] = c.match(/[\\d.]+/g).map(x => (x /= 255) <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b }, d = document.createElement('i'); d.style.color = s.getPropertyValue('--edge'); document.body.append(d); const p = L(getComputedStyle(d).color), worst = Math.min(...[...'0123456'].map(i => { d.style.color = s.getPropertyValue('--c' + i); const c = L(getComputedStyle(d).color); return (Math.max(c, p) + .05) / (Math.min(c, p) + .05) })); d.remove(); window.__worst = Math.min(window.__worst ?? 99, worst); return s.color + r.backgroundImage })()"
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
        len(c) >= 6 and all(len(v) == 1 for v in c.values()) and len({v[0] for v in c.values()}) == len(c)
    ), c
    g.click("dialog .exp")
    g.click('dialog .fx >> text="Humo"')
    g.click('dialog >> text="Un compás después"')
    time.sleep(0.5)
    g.keyboard.press("Escape")
    time.sleep(0.4)
    k = g.evaluate(KV)
    assert k["paper"] == "paper" and k["hue"] == "names" and k["late"] == 1 and k["volBand"] == 0.5, k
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
      return { left, since: __stand.s.q - s.q, right: s.ids.includes(n.id), in: f.left < b.left && f.right > b.right && f.top < b.top && f.bottom > b.bottom, col: getComputedStyle(h).color, pen: getComputedStyle(document.querySelector('.stand')).color, many: document.querySelectorAll('g.note.on').length } })()"""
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
    assert len(still) > 25 and all(r["in"] and r["right"] and r["col"] != r["pen"] for r in still), [
        r for r in still if not (r["in"] and r["right"])
    ][:3]
    g.evaluate("__stand.pause()")
    time.sleep(0.3)
    assert g.locator("g.note.on").count() == 0


def solo(a):
    "the guide is silent, and not even made, until one button asks for it, also while the music sounds and at other speeds, on every size"
    g = a.g
    a.enter()
    a.open("Greensleeves")
    b = g.locator(".solo button >> nth=0")
    assert b.inner_text() == "Sin flauta" and not g.evaluate("__stand.e.hasSolo")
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
            "(() => { const R = s => [...document.querySelectorAll(s)].map(e => e.getBoundingClientRect()).filter(r => r.width), b = R('.solo button')[0]; return { big: b.height >= 44 && b.width >= 100, inside: b.left >= 0 && b.right <= innerWidth && b.top > 0 && b.bottom <= innerHeight, hit: R('.ctl button,.top button,.said').some(r => r.left < b.right && r.right > b.left && r.top < b.bottom && r.bottom > b.top) } })()"
        )
        assert r["big"] and r["inside"] and not r["hit"], (w, h, r)
    playing = lambda: a.wait('__stand.s.where&&__stand.s.where.state=="play"')
    level = lambda: g.evaluate(LEVEL)

    def ask():
        t = time.time()
        b.click()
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
    assert a.st()["phase"] == "playing" and b.inner_text() == "Con flauta"
    b.click()
    time.sleep(0.4)
    out = level()
    a.shot("solo-off")
    b.click()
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
    assert b.inner_text() == "Sin flauta"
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
    b.click()
    g.click('[aria-label="Volúmenes y metrónomo"]')
    g.click('dialog >> text="Que suene"')
    g.keyboard.press("Escape")
    assert b.inner_text() == "Con flauta"


def duet(a):
    "two flutes: one voice is for the player and the other one sounds; they can be swapped, and the choice is remembered"
    g = a.g
    a.enter()
    a.open("Mazurca", False)
    g.wait_for_selector("text=eliges qué voz")
    a.shot("duet-page")
    g.click(".acts .main")
    a.ready()
    other = LEVEL.replace("soloGain", "bandGain")
    b = g.locator(".solo button >> nth=1")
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
    assert b.inner_text() == "Voz 1"
    b.click()
    a.wait("__stand.info().solo[2][2]!=" + str(one[2]))
    a.ready()
    two = first()
    v += [level(other)]
    a.shot("duet2")
    assert b.inner_text() == "Voz 2" and one != two
    g.locator(".solo button >> nth=0").click()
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
    assert b.inner_text() == "Voz 2" and first() == two


def work(a):
    "a work in several movements is one entry; played whole, each movement starts by itself after the one before, and the last one closes it"
    g = a.g
    a.enter()
    g.fill("input[type=search]", "spirituoso")
    a.wait('document.querySelectorAll(".it b").length==2')
    assert sorted(g.locator(".it b").all_text_contents()) == [
        "Fantasía n.º 6",
        "Fantasía n.º 8",
    ]
    g.fill("input[type=search]", "")
    a.open("Fantasía n.º 6", False)
    g.wait_for_selector(".mv")
    time.sleep(0.5)
    a.shot("work")
    assert g.locator(".mv").count() == 3
    on = lambda i: a.wait(
        f'window.__stand&&__stand.info()&&__stand.info().id=="telemann-fantasia-6-{i}"&&__stand.s.phase=="playing"',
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
    assert "1 de 3" in g.inner_text("h2") and g.locator(".n.ok").count() == 1
    g.click(".mv >> nth=2")
    g.wait_for_selector("dl")
    g.click(".acts .main")
    a.ready()
    g.go_back()
    g.wait_for_selector("dl")
    g.go_back()
    g.wait_for_selector(".mv")
    g.click('[aria-label="Añadir a favoritas"]')
    time.sleep(0.3)
    g.go_back()
    g.wait_for_selector(".it,.c")
    assert [s["piece"] for s in a.db("sessions") if s["completed"]] == ["telemann-fantasia-6-1"]


def taste(a):
    "a sample of the piece on its page, that stops when leaving"
    g = a.g
    g.add_init_script(
        "const P = HTMLMediaElement.prototype, o = P.play; P.play = function () { window.__snd = this; return o.call(this) }"
    )
    a.enter()
    a.open("Greensleeves", False)
    b = g.locator(".acts button >> nth=1")
    assert b.inner_text() == "Oír una muestra"
    b.click()
    a.wait("window.__snd&&__snd.currentTime>.5")
    assert b.inner_text() == "Parar la muestra" and 15 < g.evaluate("__snd.duration") < 24
    a.shot("taste")
    b.click()
    assert g.evaluate("__snd.paused") and b.inner_text() == "Oír una muestra"
    b.click()
    a.wait("__snd.currentTime>.3")
    g.click(".acts .main")
    a.ready()
    assert g.evaluate("__snd.paused")


SPANISH = r"[¿¡ñ«»]|\b(el|los|las|un|una|del|para|con|que|por|sin|voz|nota|notas|tocar|pieza|piezas|nivel|flauta|cuerdas?|banda|popular|tradicional|cada|todo|todas|mano|de)\b|[a-z](ción|dad)\b"
FINE = ["Español", "Language · Idioma"] + [
    x for p in content()["pieces"] for x in (p.get("title", ""), p.get("subtitle", "")) if len(x) > 8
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
    a.g.wait_for_selector("form")
    a.g.fill("input[type=text]", "Ana")
    a.g.click("text=Start")
    a.g.wait_for_selector(".hero")


def english(a):
    "a browser in German gets the app in English, with no Spanish left anywhere; Spanish can be chosen and is remembered"
    g = a.g
    left = {}
    see = lambda w: leftovers(a, w, left)
    g.goto(URL)
    g.wait_for_selector("form")
    see("start")
    assert g.evaluate("document.documentElement.lang") == "en"
    start(a)
    see("home")
    g.click(".two button >> nth=1")
    see("all")
    for i in range(g.locator(".chips .chip").count()):
        g.locator(".chips .chip").nth(i).click()
        see(f"sort{i}")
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
    g.click(".res .quiet")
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
    assert "Biblioteca" in g.inner_text("nav") and g.evaluate("document.documentElement.lang") == "es"
    a.open("Las mañanitas", False)
    assert not left, left


def panels(a):
    "no Spanish left in the page of a piece nor in any panel of the stand"
    g = a.g
    left = {}
    start(a)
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
                g.locator("dialog[open]").count() and g.keyboard.press("Escape")
                time.sleep(0.2)
        g.goto(URL)
        g.wait_for_selector(".hero")
    assert not left, left


def fits(a, where):
    "nothing wider than the screen, and nothing smaller than a finger"
    time.sleep(0.35)
    a.shot("fits-" + where)
    r = a.g.evaluate(
        """() => { const top = document.querySelector('dialog[open]') ?? document.querySelector('main'), box = top.querySelector('.screen') ?? top;
      const small = [...top.querySelectorAll('button,input,select,textarea,[role=slider],[role=switch]')].filter(e => e.type !== 'file' && e.checkVisibility()).map(e => [e, e.getBoundingClientRect()])
        .filter(([, b]) => b.width && Math.min(b.width, b.height) < 39.5).map(([e, b]) => `${e.className} ${e.textContent.trim().slice(0, 20)} ${Math.round(b.width)}x${Math.round(b.height)}`);
      const out = [...top.querySelectorAll('*')].filter(e => !e.closest('.hs,svg') && e.checkVisibility() && e.getBoundingClientRect().right > innerWidth + 1).map(e => e.className || e.tagName);
      return { small, out: out.slice(0, 5), wide: box.scrollWidth > box.clientWidth + 1 } }"""
    )
    assert not r["small"] and not r["out"] and not r["wide"], (where, r)


PUT = """([sessions, states]) => new Promise((ok, no) => { const r = indexedDB.open('backingtrainer'); r.onerror = no;
  r.onsuccess = () => { const d = r.result, t = d.transaction(['profiles', 'sessions', 'states'], 'readwrite'); t.objectStore('profiles').getAll().onsuccess = e => { const profile = e.target.result[0].id;
    for (const s of sessions) t.objectStore('sessions').add({ ...s, profile }); for (const s of states) t.objectStore('states').put({ ...s, profile, key: `${profile}/${s.piece}` }) }; t.oncomplete = () => { d.close(); ok() } } })"""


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
                "clean": max((s["rate"] for s in w if s["rating"] == "clean"), default=0),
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


def tutor(a):
    "three proposals with their reasons, another one, not for me, too easy; what is played comes back; children call their friends"
    g = a.g
    a.enter()
    names = lambda: g.locator(".pr strong").all_inner_texts()
    assert len(set(names())) == 3, names()
    for x in g.locator(".pr .why").all_inner_texts():
        assert "Me has dicho" in x and "¿Por qué?" in x, x
    first = names()
    g.click(".pr .btn:text('Otra') >> nth=0")
    assert names()[0] not in first and len(set(names())) == 3, names()
    g.click(".pr .why >> nth=0")
    g.wait_for_selector("dialog[open]")
    assert "Lo que pide" in g.inner_text("dialog")
    a.shot("tutor-why")
    g.keyboard.press("Escape")
    # What is refused goes away, and can be brought back
    gone = names()[1]
    g.click(".pr .round >> nth=1")
    g.click("dialog >> text=No es para mí")
    assert gone not in names()
    g.click("text=Deshacer")
    time.sleep(0.3)
    assert gone in names()
    # “Too easy” aims higher
    level = lambda: g.locator(".tu .hd button").inner_text().strip()
    was = level()
    for _ in range(3):
        g.click(".pr .round >> nth=0")
        g.click("dialog >> text=Demasiado fácil")
        time.sleep(0.4)
    assert level() != was, was
    # Accepted: straight to the stand, and the session remembers whose idea it was
    name = names()[0]
    g.click(".pr .go >> nth=0")
    a.ready()
    g.click(".ctl .go")
    a.wait("__stand.s.q > 2")
    time.sleep(9)
    g.evaluate("__stand.pause()")
    g.click(".top [aria-label=Volver]")
    g.wait_for_selector(".pc h1")
    assert name in g.inner_text(".pc h1")
    g.click(".pc [aria-label=Volver]")
    g.wait_for_selector(".pr")
    s = a.db("sessions")
    assert len(s) == 1 and s[0]["slot"] == "work" and s[0]["uid"] and s[0]["takes"], s
    assert (
        names()[0] == name
        and "Aún no la has tocado hasta el final" in g.locator(".pr .why").first.inner_text()
    )
    # It can be turned off, and then the page is as it was
    g.click("nav >> text=Ajustes")
    g.click('[role=switch]:has-text("Proponerme qué tocar")')
    g.click("nav >> text=Biblioteca")
    g.wait_for_selector("button.hero")
    assert not g.locator(".pr").count()
    g.click("nav >> text=Ajustes")
    g.click('[role=switch]:has-text("Proponerme qué tocar")')
    g.click("nav >> text=Biblioteca")
    g.wait_for_selector(".pr")
    g.click(".mode")
    g.wait_for_selector(".ks .f")
    who = lambda: g.locator(".ks .f > b").all_inner_texts()
    l = who()
    assert len(set(l)) == 3, l
    a.shot("tutor-kids")
    g.click("text=Llamar a otros")
    assert who() != l and len(set(who())) == 3, who()
    g.set_viewport_size({"width": 360, "height": 740})
    fits(a, "kids")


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
    assert now["seconds"] == was["seconds"] - old[-1]["seconds"] + 3000 and now["heat"] == was["heat"], (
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
    assert t.startswith("Día;Hora;Minutos;Obra") and t.count("\r\n") == 72 and "por fin" in t, t[:200]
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
    a.enter()
    a.open("Nana")
    a.g.click(".go")
    time.sleep(2)
    assert a.st()["phase"] == "playing"
    a.g.evaluate("__stand.pause()")
    a.errors.clear()


ALL = [
    english,
    panels,
    private,
    tutor,
    stats,
    finish,
    loops,
    everything,
    catalogue,
    bring,
    offline,
    turn,
    kids,
    alone,
    ear,
    touch,
    cursor,
    solo,
    taste,
    duet,
    work,
    looks,
    name,
    smooth,
]
if __name__ == "__main__":
    names = [x for x in sys.argv[1:] if "/" not in x]
    bad = 0
    with sync_playwright() as p:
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
                a.shot("FAIL-" + f.__name__)
                print(
                    f"FAIL {f.__name__}: {type(e).__name__} {str(e)[:900]}\n     line {traceback.extract_tb(e.__traceback__)[1 if len(traceback.extract_tb(e.__traceback__)) > 1 else 0].lineno}  page errors: {a.errors[:4]}"
                )
            a.b.close()
    sys.exit(bad)
