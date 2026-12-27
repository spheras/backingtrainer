"""Photographs every page of the lessons of Maestro Tutti, as a student sees them, to look at them before publishing.

  python tests/theory_shots.py FOLDER OUT [lesson ...] [--wide] [--kids]

FOLDER has course.json and es.json: the ones built into the app are not used. The built app has to be served (npm run build; npx vite preview
--port 4173), or be at BT_URL. Needs Playwright. OUT gets <lesson>-<page>.png; what the page complained about, if it did, is printed."""

import json
import sys
from pathlib import Path

import app_e2e as e
from playwright.sync_api import sync_playwright


def main():
    words = [x for x in sys.argv[1:] if not x.startswith("--")]
    folder, out, only = Path(words[0]), Path(words[1]).resolve(), words[2:]
    wide, kids = (f"--{x}" in sys.argv for x in ("wide", "kids"))
    out.mkdir(parents=True, exist_ok=True)
    c, es = (
        json.loads((folder / f"{x}.json").read_text("utf-8")) for x in ("course", "es")
    )
    with sync_playwright() as p:
        for id in only or [i for u in c["units"] for i in u["lessons"]]:
            a = e.App(p, size=(1180, 820) if wide else (360, 740))
            # The one that is asked for is all there is
            one = {
                "units": [{**c["units"][0], "lessons": [id]}],
                "lessons": [x for x in c["lessons"] if x["id"] == id],
            }
            a.academy(one, es)
            g = a.g
            a.enter("Leo", kids)
            g.click("nav >> text=Clase")
            if not kids:
                g.click(".ask .op")
                g.click("text=Este es mi curso")
            g.click(".now .main")
            k = 0
            while True:
                g.wait_for_selector(".pg")
                g.wait_for_timeout(900)
                g.screenshot(path=str(out / f"{id}-{k:02}.png"))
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
            print(f"{id}: {k} pages", *a.errors[:4], sep="  ")
            a.b.close()


if __name__ == "__main__":
    main()
