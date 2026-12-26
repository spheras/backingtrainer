"""The two lines of music of the first page (ui/Demo.vue), engraved as the app does it: python -m bt.welcome

The Ode to Joy, by Beethoven, for a flute."""

import re
from pathlib import Path

import verovio

OUT = Path(__file__).resolve().parents[2] / "app/src/assets/welcome.svg"
TUNE = "B4 B4 C5 D5|D5 C5 B4 A4|G4 G4 A4 B4|B4. A4_ A4-|B4 B4 C5 D5|D5 C5 B4 A4|G4 G4 A4 B4|A4. G4_ G4-"
KIND = {"": (2, "quarter"), ".": (3, "quarter"), "_": (1, "eighth"), "-": (4, "half")}


def score():
    """As MusicXML: the notes with their octave, and after it a dot, `_` for a quaver or `-` for a minim"""
    bars = []
    for n, bar in enumerate(TUNE.split("|")):
        head = (
            "<attributes><divisions>2</divisions><key><fifths>1</fifths></key><time><beats>4</beats><beat-type>4</beat-type></time><clef><sign>G</sign><line>2</line></clef></attributes>"
            if not n
            else '<print new-system="yes"/>'
            if n == 4
            else ""
        )
        for x in bar.split():
            long, kind = KIND[x[2:]]
            head += f"<note><pitch><step>{x[0]}</step><octave>{x[1]}</octave></pitch><duration>{long}</duration><type>{kind}</type>{'<dot/>' * (x[2:] == '.')}</note>"
        bars.append(f'<measure number="{n + 1}">{head}</measure>')
    return (
        '<?xml version="1.0"?><score-partwise version="3.1"><part-list><score-part id="P1"><part-name/></score-part></part-list><part id="P1">'
        + "".join(bars)
        + "</part></score-partwise>"
    )


def main():
    tk = verovio.toolkit()
    tk.setOptions(
        {
            "inputFrom": "musicxml",
            "breaks": "encoded",
            "font": "Leipzig",
            "scale": 40,
            "pageWidth": 1150,
            "adjustPageHeight": True,
            "pageMarginLeft": 10,
            "pageMarginRight": 10,
            "pageMarginTop": 20,
            "pageMarginBottom": 20,
            "header": "none",
            "footer": "none",
            "mnumInterval": 0,
            "svgViewBox": True,
            "svgRemoveXlink": True,
            "spacingSystem": 9,
            "spacingLinear": 0.4,
            "spacingNonLinear": 0.45,
            "minLastJustification": 0.2,
            "xmlIdSeed": 1,
        }
    )
    assert tk.loadData(score())
    assert tk.getPageCount() == 1
    svg = tk.renderToSVG(1)
    svg = re.sub(r"<desc>.*?</desc>|<title>.*?</title>", "", svg, flags=re.S)
    svg = re.sub(r"\n\s*", "\n", svg)
    OUT.write_text(svg, encoding="utf8", newline="\n")
    print(len(svg) // 1000, "kB,", svg.count('class="note"'), "notes,", svg.count('class="system"'), "lines")


if __name__ == "__main__":
    main()
