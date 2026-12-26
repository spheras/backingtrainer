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
BOISMORTIER = dict(
    composer="Joseph Bodin de Boismortier",
    rights=SHANN.format(what="Flute and bass, corrected with the print of 1733,", licence=NC),
)
MARCELLO = dict(
    composer="Benedetto Marcello",
    rights=SHANN.format(what="Flute and bass, compared with two old prints,", licence=SA),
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
                    level=4,
                    key="e",
                    bpm=84,
                    beat=1.5,
                    light=1,
                    levels=[(16, 2), (20, 3), (17, 2), (24, 3), (17, 2)],
                ),
                "Three quavers in a bar, but only one step: count in ones. The tune jumps back again and again to the middle B; keep that note light and sing the others.",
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
                "A bold finale with both its repeats. The snap of two very short notes and a long one is all over the piece: begin it right on the beat and go straight to the long note.",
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
                dict(level=4, key="G", bpm=48, beat=1, levels=[(5, 2), (5, 3), (6, 2)]),
                "Garlands of small notes over a bass that keeps walking. They are ornaments that the composer wrote down for you, so play them freely, but let the main notes be heard.",
            ),
            (
                "Allegro",
                dict(
                    level=4,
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
                "In G minor, with few notes and long bows of breath. Near the end, flute and bass speak by turns: listen to the bass and answer it.",
            ),
            (
                "Allegro",
                dict(
                    level=4, key="G", bpm=117, beat=1.5, light=1, levels=[(16, 3), (16, 2), (37, 3), (37, 2)]
                ),
                "A country gigue to finish, with its repeats. Two swings in a bar, each of a crotchet and a quaver or of three equal quavers: lean a little on the first note and let the rest skip.",
            ),
        ],
    ),
    (
        "boismortier-44-2",
        "Sonata in B minor",
        "Op. 44 No. 2",
        dict(BOISMORTIER, palette=("#3b2340", "#a86f8f", "#f6dcc4"), ambience="petals"),
        [
            (
                "Vivace",
                dict(level=4, key="b", bpm=92, beat=1, levels=[(15, 3), (15, 2), (21, 3), (21, 2)]),
                "Proud and lively, with its two repeats. Many notes are held over the beat: feel the beat inside the long note, and let the bass be heard under it. Three quavers and two take turns, always inside the same beat.",
            ),
            (
                "Presto",
                dict(
                    level=4,
                    key="b",
                    bpm=100,
                    beat=1,
                    light=1,
                    levels=[(24, 3), (23, 2), (13, 3), (11, 2), (14, 3)],
                ),
                "A chase: you begin alone and the bass comes in with the same tune three bars later. Listen for it each time it returns, now in your part and now below. Begin well under the speed.",
            ),
            (
                "Aria",
                dict(
                    level=3,
                    key="b",
                    bpm=48,
                    beat=0.5,
                    levels=[(16, 1), (16, 1), (16, 2), (16, 1), (16, 2), (16, 0)],
                ),
                "Affettuoso: with feeling. The same tender tune comes back after each new idea, here written out as it is played. Low notes jump to high ones: do not press, let the air carry them. The last time, almost a whisper.",
            ),
            (
                "Giga",
                dict(
                    level=4,
                    key="b",
                    bpm=105,
                    beat=1.5,
                    light=1,
                    levels=[(17, 3), (17, 2), (20, 2), (12, 3), (20, 2), (12, 3)],
                ),
                "Two swings in every bar. In the second half you go up the stairs and wait, and the bass goes up them after you: count the silence, it is part of the game.",
            ),
        ],
    ),
    (
        "marcello-2-10",
        "Sonata in A minor",
        "Op. 2 No. 10",
        dict(MARCELLO, palette=("#1d3a3a", "#6d9a8b", "#f4e1b8"), ambience="stars"),
        [
            (
                "Largo",
                dict(
                    level=4,
                    key="a",
                    bpm=66,
                    beat=1,
                    levels=[(9, 2), (12, 2), (7, 3), (9, 1), (8, 2), (11, 3), (4, 1)],
                ),
                "It walks with its head high: the short notes are sharp and close to the next one. In the quick groups, tongue the first note and slur the three that follow.",
            ),
            (
                "Allegro",
                dict(
                    level=4,
                    key="a",
                    bpm=92,
                    beat=1,
                    light=1,
                    levels=[
                        (19, 3),
                        (19, 2),
                        (8, 2),
                        (10, 3),
                        (8, 1),
                        (10, 2),
                        (8, 2),
                        (20, 3),
                        (9, 2),
                        (8, 1),
                        (8, 2),
                        (20, 3),
                        (9, 2),
                        (8, 1),
                    ],
                ),
                "Four quick notes climb and the top answers. After each run the bass falls silent and you are alone for a moment: keep the pulse there. The end is said again softly, like an echo.",
            ),
            (
                "Largo",
                dict(level=2, key="a", bpm=96, beat=2, levels=[(9, 1), (5, 2), (7, 1)]),
                "Count in slow halves. Few notes, and every one of them matters: begin each softly, let it grow and lay it down on the next. It ends unfinished, waiting for the Allegro.",
            ),
            (
                "Allegro",
                dict(
                    level=4,
                    key="a",
                    bpm=117,
                    beat=1.5,
                    light=1,
                    levels=[(12, 3), (12, 2), (10, 2), (10, 3), (10, 1), (10, 3)],
                ),
                "Four swings in every bar, with the same little skipping step from start to finish. The old prints have no slurs: where a long note leans on a shorter one, try joining them. In the third bar the old print holds the silence: when you play alone, enjoy it.",
            ),
            (
                "Minuet",
                dict(
                    level=4,
                    key="a",
                    bpm=95,
                    beat=1.5,
                    levels=[(8, 2), (8, 1), (8, 3), (8, 2), (8, 2), (8, 2)],
                ),
                "A tiny quick dance to say goodbye. One step to a bar: the small turn at the beginning is light, and the weight falls on the note after it.",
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
