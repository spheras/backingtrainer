"""Photographs every page of the lessons of a teacher, as a student sees them, to look at them before publishing.

  python library.py build                                         (in the library of the teacher)
  python tests/lesson_shots.py ../../tutti-flute/site OUT [lesson ...] [--wide] [--kids] [--of=recorder]

The built app has to be served (npm run build; npx vite preview --port 4173), or be at BT_URL. Needs Playwright. OUT gets
<lesson>-<page>.png; and what the page complained about, if it did, is printed."""

import json
import sys
from pathlib import Path

import app_e2e as e
from playwright.sync_api import sync_playwright

HOME = "https://tutti-academy.github.io/tutti-"
NAMES = {
    HOME + "flute/": "travesera",
    HOME + "recorder/": "dulce",
    HOME + "melodica/": "Melódica",
}


def main():
    words = [x for x in sys.argv[1:] if not x.startswith("--")]
    site, out, only = Path(words[0]).resolve(), Path(words[1]).resolve(), words[2:]
    wide, kids = (f"--{x}" in sys.argv for x in ("wide", "kids"))
    # A library that is still being written is not in the folder of its name
    of = next((f"tutti-{x[5:]}" for x in sys.argv if x.startswith("--of=")), "")
    out.mkdir(parents=True, exist_ok=True)
    script, es = e.whole(site)
    spanish = json.dumps(es).encode()
    lib = json.loads((site / "library.json").read_text("utf-8"))
    lessons = {x["id"]: x for x in script["lessons"]}
    asked = only or [i for u in script["course"] for i in u.get("lessons", ())]
    size = (1180, 820) if wide else (360, 740)
    with sync_playwright() as p:
        for id in asked:
            # The one that is asked for goes first in the course, alone
            script["course"][0]["lessons"] = [id]
            for u in script["course"][1:]:
                u["lessons"] = [i for i in u.get("lessons", ()) if i != id]
            body = json.dumps(script).encode()
            lib["teacher"]["files"] |= {
                "teacher.json": len(body),
                "es.json": len(spanish),
            }
            a = e.App(p, size=size)
            own = next(x for x in NAMES if x.split("/")[-2] in (of or str(site)))
            for x in NAMES:
                if x != own:
                    a.c.route(x + "**", lambda r: r.fulfill(status=404, body=""))
            a.flute(
                own,
                {
                    "teacher/teacher.json": body,
                    "teacher/es.json": spanish,
                    "library.json": json.dumps(lib).encode(),
                },
                site,
            )
            g = a.g
            g.goto(e.URL)
            g.click(".about .btn")
            g.fill("input[type=text]", "Leo")
            g.click("text=Siguiente")
            g.click(f".op.two >> nth={int(kids)}")
            if kids:
                g.click(f".card1:has-text('{NAMES[own]}')")
                g.click(".do", timeout=60000)
            else:
                g.click("text=20 min")
                g.click(f".card1:has-text('{NAMES[own]}')")
                g.click(".prof")
                g.click("text=Todavía no sé leer")
                g.click("text=/^Conocer a/")
                g.click("text=Estoy empezando")
                g.click("text=Este es mi sitio")
                g.click("text=De momento no")
                g.click(".btn:has-text('Empezamos')")
                g.wait_for_selector(".plan li.lesson")
                e.only_hers(a)
                g.click(".tea .go", timeout=60000)
            k = 0
            while True:
                g.wait_for_selector(".pg, footer.col")
                g.wait_for_timeout(900)
                g.screenshot(path=str(out / f"{id}-{k:02}.png"), full_page=False)
                r = g.evaluate(
                    "(() => { const s = document.querySelector('.screen'); return s.scrollHeight - s.clientHeight })()"
                )
                if r > 60:  # what is below, too
                    g.evaluate("document.querySelector('.screen').scrollTo(0, 9999)")
                    g.wait_for_timeout(200)
                    g.screenshot(path=str(out / f"{id}-{k:02}b.png"))
                if g.locator("footer.col").count() or k > 60:
                    break
                g.click("footer .btn >> nth=-1")
                k += 1
            print(
                f"{id}: {k + 1} pages, {len(lessons[id].get('steps', []))} steps",
                *a.errors[:4],
                sep="  ",
            )
            a.b.close()


if __name__ == "__main__":
    main()
