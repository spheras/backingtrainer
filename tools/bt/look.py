"""Draws a score as the app does, to be looked at: python -m bt.look <id> <folder> [first bar] [last bar] [--second]   -> PNG, one for every few lines"""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import resvg_py
import verovio

from .check import OUT


def look(id, folder, a=0, b=0, voice=1):
    v = verovio.toolkit()
    v.setOptions(
        {
            "breaks": "auto",
            "scale": 45,
            "pageWidth": 2300,
            "pageHeight": 2300,
            "adjustPageHeight": True,
            "header": "none",
            "footer": "none",
            "font": "Leipzig",
            "spacingLinear": 0.28,
            "spacingNonLinear": 0.58,
            "mnumInterval": 1,
        }
    )
    f = OUT / id / ("score.musicxml" if voice == 1 else "score2.musicxml")
    assert v.loadFile(str(f)), f
    ns = [
        m.get("number") for m in ET.parse(f).getroot().find("part").findall("measure")
    ]  # the bars asked for are the ones that are read: with an upbeat, the first is 0
    i = ns.index(str(a)) if str(a) in ns else 0
    j = ns.index(str(b)) if b and str(b) in ns else len(ns) - 1
    part = f"-c{a}" if i or j < len(ns) - 1 else ""
    if part:
        v.select({"measureRange": f"{i + 1}-{j + 1}"})
        v.redoLayout()
    out = []
    for k in range(v.getPageCount()):
        p = Path(folder) / f"{id}{'-2' if voice > 1 else ''}{part}-{k + 1}.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(
            bytes(
                resvg_py.svg_to_bytes(
                    svg_string=v.renderToSVG(k + 1), background="white", font_family="Times New Roman"
                )
            )
        )
        out.append(p)
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    A = [x for x in sys.argv[1:] if x[:2] != "--"]
    print(*look(A[0], A[1], *map(int, A[2:4]), voice=2 if "--second" in sys.argv else 1), sep="\n")
