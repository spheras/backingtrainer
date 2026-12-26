"""The duets of two old books: Devienne's method and Telemann's canonic sonatas. Only what `duos.py` needs to make them; the notes are in scores/abc."""

DEVIENNE = dict(
    composer="François Devienne",
    rights="Work in the public domain. Public domain transcription in the PDMX collection, compared bar by bar for this app with an old German edition of Devienne’s method (Bavarian State Library), which gives the slurs and the ornaments.",
)
METHOD = [  # key, work: colours and ambience, movements: name, pulse, speed of the quarter, level, about
    (
        "C",
        dict(palette=("#2b4a6b", "#8fb7c9", "#ffedc4"), ambience="confetti"),
        [
            (
                "Allegro",
                2,
                152,
                3,
                "Two slurred, two short: that is the whole duet, and the two flutes take turns at it. Keep the short notes light and it dances by itself.",
            ),
            (
                "Allegretto",
                1,
                100,
                3,
                "The upper part leans on notes tied over the bar line while the lower one keeps walking in quavers. Listen to those quavers: they tell you when to move.",
            ),
            (
                "Allegretto",
                1.5,
                108,
                2,
                "A lullaby that decided to skip. Feel two beats in the bar, not six; the small note before the last one of each half is the expressive one.",
            ),
        ],
    ),
    (
        "G",
        dict(palette=("#2f5a3c", "#9dbd6f", "#fff3c9"), ambience="petals"),
        [
            (
                "Allegro",
                2,
                152,
                3,
                "The quavers are slurred in pairs from beginning to end: lean on the first of each two and let go of the second. The two parts are equally busy.",
            ),
            (
                "Grazioso",
                1,
                108,
                2,
                "A minuet in E minor full of sighs: two slurred notes and a short one. In the second half the tune darkens for a moment with an F natural and an E flat.",
            ),
            (
                "Allegretto",
                1,
                100,
                3,
                "A clockwork toy: what one flute leaves empty, the other fills. The rests matter as much as the notes, so count and do not wait to hear your partner.",
            ),
        ],
    ),
    (
        "D",
        dict(palette=("#7a3b2e", "#d99a5b", "#ffe9c2"), ambience="stars"),
        [
            (
                "Allegro",
                2,
                144,
                4,
                "Both flutes run together, a third apart, like two friends arm in arm. The dots ask for a clear tongue without cutting the note too short.",
            ),
            (
                "Grazioso",
                1,
                108,
                3,
                "B minor, with long low notes in the second part while the first comes down in quavers over them. Watch the A sharps: they are what gives the piece its colour.",
                "b",
            ),
            (
                "Allegretto",
                1,
                80,
                3,
                "An echo game in semiquavers: when one flute stops, the other answers. Practise it slowly until each answer comes in without a gap.",
            ),
        ],
    ),
    (
        "A",
        dict(palette=("#54306b", "#b08ac9", "#ffe6d6"), ambience="fireflies"),
        [
            (
                "Allegro moderato",
                1,
                108,
                4,
                "One of the most elaborate of the eighteen: dotted upbeats, a run of semiquavers and triplets for both at once. Three sharps, so go over the G sharps first.",
            ),
            (
                "Adagio",
                1,
                60,
                3,
                "F sharp minor, slow and serious. The tune climbs to the high notes softly; the lower part rocks in quavers slurred two by two and carries the time.",
                "f#",
            ),
            (
                "Allegretto",
                1,
                84,
                4,
                "An easy tune above, and a second flute that never sits still. It is well worth learning the lower part: it is the study hidden in the duet.",
            ),
        ],
    ),
    (
        "F",
        dict(palette=("#24505a", "#7fb8a8", "#fdf0c8"), ambience="petals"),
        [
            (
                "Moderato",
                2,
                132,
                3,
                "It comes in like a small overture. In the middle the first flute begins alone and the second joins a bar later: do not lose the count in that silence.",
            ),
            (
                "Andante",
                1,
                63,
                3,
                "D minor. Quaver, crotchet, quaver: the long note falls off the beat and has to sing. In the second half, small questions with a rest after each one.",
                "d",
            ),
            (
                "Presto",
                1.5,
                132,
                3,
                "Over in half a minute, and one breath of air per phrase is enough. Count one to the bar and let the short notes spring.",
            ),
        ],
    ),
    (
        "B flat",
        dict(palette=("#6b2f45", "#d18a86", "#ffeed4"), ambience="stars"),
        [
            (
                "Allegro",
                2,
                138,
                4,
                "The longest of these Allegros, almost a sonata movement: a theme in crotchets, triplets that light up the end of each half, and trills to close.",
            ),
            (
                "Andante",
                1.5,
                75,
                4,
                "G minor, and heartfelt. The slurs are long and full of small notes: breathe after them, at the rests, and never in the middle.",
                "g",
            ),
            (
                "Menuet",
                1,
                126,
                4,
                "Two minuets: the first in B flat, a second one in E flat with triplets, and then the first again, this time without repeats. The return is written out here.",
            ),
        ],
    ),
]
TELEMANN = dict(
    composer="Georg Philipp Telemann",
    rights="Old edition in the public domain: XIIX Canons mélodieux, ou VI Sonates en duo, by Telemann (Paris, 1738), copied note by note for this app and compared bar by bar with the edition by Johan Tufvesson.",
)
CANONS = [  # key, colours, movements: name, pulse, speed of the quarter, level, about, and the key when it is another one
    (
        "G major",
        dict(palette=("#1f4a4a", "#6fb0a0", "#ffeec2"), ambience="stars"),
        [
            (
                "Vivace",
                1,
                112,
                4,
                "The second flute plays exactly the same as the first, one bar later. Two big beats in the bar: hold the tied note without counting it, and the runs will fall into place.",
            ),
            (
                "Adagio",
                1,
                46,
                4,
                "E minor. Dotted rhythms and wide leaps that sound like sighs. Make the short notes really short and late, and let the other flute finish its sentence in your silences.",
            ),
            (
                "Allegro",
                1,
                108,
                4,
                "A country dance with a tune that keeps coming back. As the second flute goes one bar behind, every accent of yours is heard twice: play them clearly.",
            ),
        ],
    ),
    (
        "G minor",
        dict(palette=("#2d2f55", "#8387bd", "#f6e6d8"), ambience="fireflies"),
        [
            (
                "Presto",
                2,
                152,
                5,
                "The two flutes go three bars apart, long enough to forget the other one. The held notes are there so that the answer can be heard: do not cover it.",
            ),
            (
                "Largo",
                1,
                54,
                4,
                "A rest in the middle of the storm, in B flat major. The quavers rock in pairs around one note; when they stop, a long note takes over while the other flute goes on moving: keep its pitch steady.",
            ),
            (
                "Vivace",
                1.5,
                96,
                4,
                "A quick dance of three quavers felt in one. Look for the bars with one short note and two slurred ones: that small push is what makes it dance.",
            ),
        ],
    ),
    (
        "D major",
        dict(palette=("#7d3f21", "#e0a24f", "#fff0c9"), ambience="confetti"),
        [
            (
                "Spirituoso",
                1,
                88,
                5,
                "It opens like a trumpet call, and one bar later the second flute repeats it. There are repeated notes, long scales and trills: do not start faster than you can play the semiquavers.",
            ),
            (
                "Larghetto",
                1.5,
                60,
                4,
                "A gentle song in A major. The rests at the start of the bar are part of the tune: they are the places where the other flute says something.",
                "A",
            ),
            (
                "Allegro assai",
                1.5,
                138,
                5,
                "A jig with four beats of three quavers. Only one bar separates the two flutes, so they are always treading on each other’s heels. Tongue lightly and look ahead.",
            ),
        ],
    ),
    (
        "D minor",
        dict(palette=("#3b2a3f", "#a5718a", "#f8e3cf"), ambience="fireflies"),
        [
            (
                "Vivace ma moderato",
                1,
                92,
                4,
                "Lively, but not too much, says Telemann. The small notes before the long ones lean on the harmony, and the slurs change places all the time: read them carefully before the notes.",
            ),
            (
                "Piacevole non largo",
                1,
                60,
                4,
                "Pleasant and not too slow, in G minor. It is the most ornate of the slow movements: count in quavers at first, so that the small values fall where they should.",
            ),
            (
                "Presto",
                2,
                160,
                4,
                "It starts in the middle of the bar, like a gavotte. Halfway through it moves to D major and the sun comes out; then the opening returns.",
            ),
        ],
    ),
    (
        "A major",
        dict(palette=("#2c5b32", "#93c06a", "#fff4c4"), ambience="petals"),
        [
            (
                "Vivace",
                1,
                96,
                5,
                "The tune slurs across the beat, as if it tripped on purpose. The second flute comes in three bars later; from then on it is a conversation at full speed.",
            ),
            (
                "Cantabile",
                1,
                60,
                4,
                "To be sung, in B minor. Each phrase starts just before the bar and rests on a long note; the trills belong to the tune and should not hurry it.",
            ),
            (
                "Scherzando",
                1.5,
                102,
                5,
                "A joke in 6/8: semiquavers jump around a note that keeps still, and it sounds like two flutes in one. In the middle the sharps go away, to A minor and C major, and then they come back.",
            ),
        ],
    ),
    (
        "A minor",
        dict(palette=("#5a2638", "#c27a6a", "#ffe8cd"), ambience="stars"),
        [
            (
                "Vivace",
                1,
                84,
                5,
                "Short motifs that break off, with silences for the other flute to fill in. Play it with somebody: on your own it is full of holes, and together there is none left.",
            ),
            (
                "Soave",
                1.5,
                66,
                4,
                "Sweetly, in B flat major. Waves of semiquavers slurred in pairs over a slow swing of four beats. It has the only p and f that Telemann wrote in the whole book.",
            ),
            (
                "Allegro assai",
                1.5,
                108,
                4,
                "Three quavers felt in one, and two silent bars that must be counted. The middle section goes to A major and climbs to the high notes.",
            ),
        ],
    ),
]
LIST = [
    dict(
        DEVIENNE,
        **look,
        id=f"devienne-duos-{w}-{k}",
        abc=f"devienne-duo-{3 * w + k - 3}",
        title=f"Duets in {key} major · {k}",
        subtitle=f"New Method, 1794 · No. {3 * w + k - 3}, {name}",
        beat=beat,
        bpm=bpm,
        level=level,
        about=about,
        **({"key": other[0]} if other else {}),
    )
    for w, (key, look, moves) in enumerate(METHOD, 1)
    for k, (name, beat, bpm, level, about, *other) in enumerate(moves, 1)
] + [
    dict(
        TELEMANN,
        **look,
        id=f"telemann-canon-{n}-{k}",
        abc=f"telemann-canon-{n}-{k}",
        title=f"Canonic Sonata No. {n} · {k}",
        subtitle="{key} · " + name,  # that of the movement
        beat=beat,
        bpm=bpm,
        level=level,
        about=about,
        **({"key": other[0]} if other else {}),
    )
    for n, (key, look, moves) in enumerate(CANONS, 1)
    for k, (name, beat, bpm, level, about, *other) in enumerate(moves, 1)
]
