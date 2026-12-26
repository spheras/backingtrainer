"""Baroque sonatas from the editions of Richard Shann (read by denemo.py), for sonatas.py: what is played, how, and what is said of it.
A movement: (name, how it goes, what is said). `levels`: how loud each stretch is (bars, 0-4), as played."""

SHANN = (
    "Work in the public domain. {what} from the edition by Richard Shann (denemo.org), licensed under {licence}. "
    "Our own keyboard part, worked out from the composer’s figures, and our own recording, under the same licence."
)
SA = "Creative Commons Attribution-ShareAlike 4.0 (CC BY-SA 4.0)"
NC = "Creative Commons Attribution-NonCommercial-ShareAlike 4.0 (CC BY-NC-SA 4.0: not to be sold)"

VALENTINE = dict(
    composer="Robert Valentine",
    rights=SHANN.format(what="Flute and bass", licence=SA),
)
WORKS = [
    (
        "valentine-12-5",
        "Sonata in E minor",
        "Op. 12 No. 5",
        dict(VALENTINE, palette=("#1f2d3d", "#6f8fa6", "#f7e3c0"), ambience="stars"),
        [
            (
                "Adagio",
                dict(level=3, key="e", bpm=46, beat=1, levels=[(7, 2), (5, 3), (8, 2), (3, 1)]),
                "A sad and noble song. The two small notes before many of the beats belong to the beat: play them on it and without hurry. The last bars are marked piano, and end on a question.",
            ),
            (
                "Allegro",
                dict(
                    level=3,
                    key="e",
                    bpm=84,
                    beat=1.5,
                    light=1,
                    levels=[(16, 2), (20, 3), (17, 2), (24, 3), (17, 2)],
                ),
                "Three quavers in a bar, but only one step: count in ones. The tune jumps back again and again to the low B; keep that note light and sing the others.",
            ),
            (
                "Largo",
                dict(
                    level=3,
                    key="e",
                    bpm=58,
                    beat=1,
                    levels=[(14, 1), (7, 2), (15, 2), (6, 0)],
                    tempo={37: 46},
                ),
                "The heart of the sonata, over a bass that throbs like a pulse. Each phrase stops to breathe: let the silences last. The six last bars, soft and slower, have a tiny cadenza written out.",
            ),
            (
                "Allegro",
                dict(
                    level=4,
                    key="e",
                    bpm=80,
                    beat=1,
                    light=1,
                    levels=[(20, 3), (20, 2), (24, 2), (25, 3), (24, 1), (25, 3)],
                ),
                "A bold finale with both its repeats. The snap of a short note and a long one is all over the piece: begin it right on the beat, and do not make triplets of it.",
            ),
        ],
    ),
    (
        "valentine-12-3",
        "Sonata in G",
        "Op. 12 No. 3",
        dict(VALENTINE, palette=("#2c4a2e", "#a3b86c", "#fff3cf"), ambience="petals"),
        [
            (
                "Adagio",
                dict(level=3, key="G", bpm=48, beat=1, levels=[(5, 2), (5, 3), (6, 2)]),
                "Garlands of small notes over a bass that keeps walking. They are ornaments that the composer wrote down for you, so play them freely, but let the main notes be heard.",
            ),
            (
                "Allegro",
                dict(
                    level=3,
                    key="G",
                    bpm=100,
                    beat=1,
                    light=1,
                    levels=[(16, 3), (13, 2), (10, 3), (18, 2), (19, 3)],
                ),
                "The flute asks from the second half of the beat and the bass answers. In the passages that keep coming back to the same note, lean on the one that changes.",
            ),
            (
                "Andante",
                dict(level=3, key="g", bpm=72, beat=1, levels=[(13, 1), (14, 2), (9, 2), (11, 1)]),
                "In G minor, with few notes and long bows of breath. Near the end, flute and bass speak by turns, never together: listen to the bass and answer it.",
            ),
            (
                "Allegro",
                dict(
                    level=3, key="G", bpm=117, beat=1.5, light=1, levels=[(16, 3), (16, 2), (37, 3), (37, 2)]
                ),
                "A country gigue to finish, with its repeats. Two swings in a bar: the first of each three notes long, the others short, as if you were skipping.",
            ),
        ],
    ),
]
LIST = [
    dict(
        look,
        light=how.get("light", 0),
        **{k: v for k, v in how.items() if k != "light"},
        id=f"{id}-{k}",
        abc=f"{id}-{k}",
        title=f"{title} · {k}",
        subtitle=f"{opus} · {name}",
        collection="Sonatas",
        low="fag" if how.get("light") else "vc",
        about=about,
    )
    for id, title, opus, look, moves in WORKS
    for k, (name, how, about) in enumerate(moves, 1)
]
