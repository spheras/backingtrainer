"""Baroque sonatas: the flute and the bass as the composer wrote them (scores/abc/NAME-n.abc) and the keyboard he left to the player (NAME-n.chords, see continuo.py), with a cello or, where it runs, a bassoon.
Every movement is a piece.  python -m bt.sonatas [id ...]"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from . import build, continuo, copied, duos, level, render, score, voice
from .music import Piece, Section
from .recipe import fingerprint

HERE = continuo.HERE
MUTOPIA = "Obra en dominio público. Flauta y bajo de la edición de Björn Sothmann en Mutopia, a partir de la de Chrysander (1879), con licencia CC BY-SA 4.0. Teclado propio, CC BY-SA 4.0."
HAENDEL = dict(
    composer="Georg Friedrich Händel",
    rights=MUTOPIA,
    collection="Sonatas",
    palette=("#4a2a12", "#c08a3e", "#fff1cc"),
    ambience="petals",
)
# bpm: quarters a minute; low: who doubles the bass; beat: what the metronome ticks; light: detached keyboard; levels: how loud each stretch is (bars, 0-4), the last one until the end
LIST = [
    dict(
        HAENDEL,
        id=f"haendel-do-{k}",
        abc=f"haendel-365-{k}",
        title=f"Sonata en Do · {k}",
        subtitle=f"HWV 365 · {name}",
        bpm=bpm,
        beat=beat,
        light=light,
        about=about,
        levels=levels,
        low="fag" if light else "vc",
        level=(3, 4, 3, 4, 4)[k - 1],
        key="a" if k == 3 else "C",
    )
    for k, name, bpm, beat, light, levels, about in [
        (
            1,
            "Larghetto",
            50,
            1,
            0,
            [(8, 2), (4, 1), (6, 2), (6, 3)],
            "La primera de cinco escenas. Notas largas que se desperezan en arpegio y puntillos que caminan. Termina en suspenso: pide que llegue el Allegro.",
        ),
        (
            2,
            "Allegro",
            100,
            1.5,
            1,
            [(26, 2), (21, 3), (26, 2), (22, 1), (37, 3)],
            "La flauta y el bajo se pasan la melodía. Las notas unidas de un compás al siguiente son la gracia de la pieza: no las acentúes al llegar.",
        ),
        (
            3,
            "Larghetto",
            60,
            1,
            0,
            [(8, 1), (15, 2), (9, 1), (11, 2)],
            "El corazón de la sonata, en La menor. El violonchelo repite su paso y tú cantas encima, con muy pocas notas: todo está en el sonido.",
        ),
        (
            4,
            "Tempo di Gavotta",
            152,
            2,
            1,
            [(5, 2), (5, 1), (18, 2), (18, 1), (200, 3)],
            "Un baile a dos, con repeticiones. Corcheas iguales y ligeras; la segunda vez, prueba a tocar cada parte con otro color.",
        ),
        (
            5,
            "Allegro",
            70,
            1.5,
            1,
            [(16, 3), (16, 1), (16, 2), (16, 3)],
            "El final, a ritmo de danza y lleno de trinos. Los trinos empiezan cortos: tres o cuatro notas bastan. El bajo no para, tú sí respiras.",
        ),
    ]
]


def one(o):
    head, raw = copied.read(HERE / f"{o['abc']}.abc")
    bad = copied.faults(raw)
    assert not bad, bad
    rows, step = continuo.read(HERE / f"{o['abc']}.chords")
    assert len(rows) == len(raw[0]), (len(rows), len(raw[0]))
    d = build.OUT / o["id"]
    d.mkdir(parents=True, exist_ok=True)
    num, den = map(int, head["M"].split("/"))
    sh = copied.sharps(head["K"])
    order = copied.unfold(raw[0])
    assert order == copied.unfold(raw[1])
    flute, bass = map(continuo.laid, raw)
    rows = [rows[i] for i in order]
    end = float(flute[-1].q + sum(n.d for n in flute[-1].notes))
    sec = duos.Clock(o, [flute, bass], end)
    beat = o["beat"]
    key = o.get("key") or duos.key_of([flute, bass], sh)
    duos.SCALE.clear()
    duos.SCALE.update((7 * sh + x) % 12 for x in (0, 2, 4, 5, 7, 9, 11))
    f = d / "score.musicxml"
    copied.musicxml(head, flute, f)
    solo, sung = duos.performed(flute, sec, beat)
    seen, last, drawn = score.verify(f)
    duos.same(o["id"], seen, solo, sum(len(n.grace) for b in flute for n in b.notes))
    assert abs(last - end) < 1e-3 and len(drawn) == len(flute), (last, end, len(drawn), len(flute))
    parts = continuo.realize(rows, step, flute, bass, continuo.F(beat).limit_denominator(4), o["light"])
    low = parts.pop("vc")
    parts[o["low"]] = [n for n in low if o["low"] != "fag" or n[2] < 68 or n[1] >= 0.45]
    bar = num * 4 / den
    n = int(np.ceil(end / bar))
    left, L = n, []
    for b, v in o["levels"]:
        if left > 0:
            L.append(Section(min(b, left), v))
            left -= b
    if left > 0:
        L.append(Section(left, o["levels"][-1][1]))
    p = Piece(
        o["id"],
        o["title"],
        o["composer"],
        o["collection"],
        o["bpm"],
        (num, den),
        key,
        "",
        "",
        L,
        "fixed",
        beat=beat,
        band=parts,
    )
    fl, acc, dry = render.perform(
        p, parts, sec, [[q, x, m] for q, x, m, _ in solo], o["id"], trim={o["low"]: 1, "piano": -1}
    )
    strong = voice.measured(fl, [n[:3] for n in solo], sec)
    k = 0
    for x in sung:  # each ornament as strong as the note it belongs to
        while k + 1 < len(solo) and solo[k + 1][0] <= x[0] + 0.02:
            k += 1
        x[3] = round(strong[k][3] * (1 if x[1] > 0.2 or x[2] == solo[k][2] else 0.85), 3)
    voiced = voice.live(sung, sec, len(fl) / render.SR)
    render.save(d / "backing.mp3", acc)
    build.sample(d, voiced, acc, solo, sec)
    q, t = build.quarters(sec, end, 0.25)
    lvl, why, pts, rng = level.grade([x[:3] for x in solo], sec, key)
    meta = dict(
        id=o["id"],
        title=o["title"],
        subtitle=o["subtitle"],
        composer=o["composer"],
        collection=o["collection"],
        kids=False,
        level=o.get("level") or lvl,
        bpm=o["bpm"],
        meter=[num, den],
        beat=beat,
        swing=False,
        key=key,
        bars=len(flute),
        duration=round(len(fl) / render.SR, 2),
        instrument="Flauta",
        palette=list(o["palette"]),
        ambience=o["ambience"],
        fire=[],
        about=o["about"],
        rights=o["rights"],
        credits=build.CREDITS,
        parts=[render.INST[i][6] for i in parts],
        band=[[i, round(a, 3), round(b, 3), m] for i, v in parts.items() for a, b, m in v],
        recipe=recipe(o),
        reasons=why,
        points=pts,
        range=rng,
        keyName=score.keyname(key),
        end=end,
        map={"q": q, "t": t},
        solo=strong,
        played=[sung],
    )
    (d / "piece.json").write_text(
        json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    return f"{o['id']:20} nivel {lvl} ({pts}) {meta['duration']:.0f}s {len(flute)} compases {score.keyname(key)} {sum(x.stat().st_size for x in d.iterdir()) / 1e6:.1f} MB  {'; '.join(why)}"


def recipe(o):
    return fingerprint(
        o,
        ("copied.py", "continuo.py", "sonatas.py", "render.py"),
        tuple(HERE / f"{o['abc']}.{x}" for x in ("abc", "chords")),
        "s",
    )


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    todo = [o for o in LIST if len(sys.argv) < 2 or o["id"] in sys.argv[1:]]
    bad = 0
    render.attacks(["flute", "piano", "vc", "fag"])
    with ProcessPoolExecutor(3) as ex:
        for o, r in [(o, ex.submit(one, o)) for o in todo]:
            try:
                print(r.result(), flush=True)
            except Exception as e:
                bad += 1
                import traceback

                print("FAILED", o["id"], type(e).__name__, e, traceback.format_exc()[-700:], flush=True)
    build.index()
    from . import check

    sys.exit(bad + check.main([o["id"] for o in todo]))
