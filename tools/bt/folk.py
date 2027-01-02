"""Traditional tunes from the Nottingham Music Database, each with a band of its own.
To add one: a line in LIST. Key, length, levels and the way it grows are worked out here."""

import math
import zlib
from pathlib import Path

from . import abc, level
from .music import Piece
from .music import Section as S

SRC = Path(__file__).resolve().parent.parent / "scores" / "nottingham.abc"
RIGHTS = "Traditional or public domain tune, taken from the Nottingham Music Database (Eric Foxley; Jukedeck edition, GPL-3.0). Our own arrangement, GPL-3.0."
PAL = {
    "jig": [
        ("#174a3a", "#5fa84f", "#ffe36e"),
        ("#12343b", "#2c7a7b", "#ffd9a0"),
        ("#22301f", "#6f8f5a", "#f4ecc8"),
    ],
    "reel": [
        ("#5b2a1a", "#c8743c", "#ffe0a8"),
        ("#0b3350", "#1f8a9e", "#ffe08a"),
        ("#3a2418", "#b06a3b", "#ffd9a0"),
    ],
    "slow_waltz": [
        ("#2b2050", "#7a5cc4", "#ffc2d4"),
        ("#5b2a4a", "#c86b7a", "#ffe0b0"),
        ("#1b2a55", "#7c8fd0", "#fff0cc"),
    ],
    "air": [
        ("#17414a", "#4f9a8c", "#fff0bf"),
        ("#1c2b3a", "#5f8191", "#f6e7c8"),
        ("#3a1f3d", "#a5678e", "#ffe6d0"),
    ],
    "carol": [
        ("#16324f", "#5f9ac0", "#fff3d6"),
        ("#4a1f2b", "#b3474f", "#ffe6b8"),
        ("#1b2a55", "#7c8fd0", "#fff0cc"),
    ],
    "kidsband": [
        ("#0b3350", "#1f8a9e", "#ffe08a"),
        ("#5b2a4a", "#e06c5a", "#ffd28a"),
        ("#174a3a", "#5fa84f", "#ffe36e"),
    ],
}
AMB = {
    "jig": "fireflies",
    "reel": "sparks",
    "slow_waltz": "petals",
    "air": "fireflies",
    "carol": "snow",
    "kidsband": "confetti",
}
KIDS, WORLD, CELT, DANCE, XMAS, OLD = (
    "First steps",
    "Songs of the world",
    "Ireland and Scotland",
    "Dances",
    "Christmas",
    "Early music",
)

# title in the database | id | title | collection | style | bpm (quarters) | subtitle | about | options: n (which one of that title), order (parts to play), key (fixed), kids, times, mend (a slip of the database, and what it should say; or several), close (the last note is the pick-up of another verse, and is left out at the end), home (it ends where it begins again: one bar more, with the note where it comes to rest)
LIST = [
    (
        "Polly Put the Kettle on",
        "polly",
        "Polly Put the Kettle On",
        KIDS,
        "kidsband",
        116,
        "English traditional",
        "A singing game for five o’clock tea. Short, cheerful notes.",
        dict(tail=4, kids=1, order="A"),
    ),
    (
        "Nick Nack Paddy Whack",
        "nick-nack",
        "This Old Man",
        KIDS,
        "kidsband",
        132,
        "English traditional",
        "The counting song every English school knows. Few notes, close together.",
        dict(tail=4, kids=1, mend=('"G""C"G/2A/2B/2c/2 "G""A7/c+"d2', '"G"G/2A/2B/2c/2 d2')),
    ),
    (
        "Grand Old Duke of York",
        "duque-york",
        "The Grand Old Duke of York",
        KIDS,
        "kidsband",
        120,
        "English traditional",
        "Ten thousand men march up the hill and down again. The tune does the same.",
        dict(tail=4, kids=1, order="ABA"),
    ),
    (
        "Pop Goes the Wheezle",
        "comadreja",
        "Pop Goes the Weasel",
        KIDS,
        "jig",
        108,
        "English traditional",
        "The tune of the jack-in-the-box. Wait for the “pop”.",
        dict(tail=4, kids=1),
    ),
    (
        "She'll be Coming Round the Mountain",
        "montana-vendra",
        "She’ll Be Coming ’Round the Mountain",
        KIDS,
        "kidsband",
        168,
        "American traditional",
        "She’ll be driving six white horses when she comes. Ideal for playing in a group.",
        dict(tail=4, kids=1),
    ),
    (
        "John Brown's Body",
        "gloria-aleluya",
        "Glory, glory, hallelujah",
        KIDS,
        "jig",
        120,
        "John Brown’s Body",
        "A hymn, a march and a hiking song, all on the same tune.",
        dict(tail=4, kids=1),
    ),
    (
        "Saints",
        "santos-faciles",
        "The Saints, to begin with",
        KIDS,
        "kidsband",
        160,
        "When the Saints, easy version",
        "Just the tune, with no frills. Once you have it, try the version with swing.",
        dict(tail=4, kids=1),
    ),
    (
        "Oh Susanna",
        "oh-susana",
        "Oh! Susanna",
        WORLD,
        "reel",
        92,
        "Stephen Foster, 1848",
        "I come from Alabama with my banjo on my knee. Light, and without rushing.",
        dict(by="Stephen Foster", kids=1, tail=4),
    ),
    (
        "Buffalo Gals",
        "buffalo-gals",
        "Buffalo Gals",
        WORLD,
        "reel",
        160,
        "American traditional",
        "Won’t you come out tonight and dance by the light of the moon?",
        dict(tail=4),
    ),
    (
        "Little Brown Jug",
        "jarrita-marron",
        "Little Brown Jug",
        WORLD,
        "reel",
        168,
        "Joseph Winner, 1869",
        "A drinking song that Glenn Miller turned into a dance hit.",
        dict(by="Joseph Winner", order="AB", tail=4),
    ),
    (
        "Golden Slippers",
        "zapatillas-oro",
        "Oh, Dem Golden Slippers",
        WORLD,
        "reel",
        168,
        "James A. Bland, 1879",
        "One of the tunes you hear most at American barn dances.",
        dict(by="James A. Bland", tail=4),
    ),
    (
        "Turkey in the Straw",
        "pavo-paja",
        "Turkey in the Straw",
        WORLD,
        "reel",
        160,
        "American traditional",
        "You have heard it in a thousand cartoons. Non-stop quavers: begin slowly.",
        dict(tail=4),
    ),
    (
        "Old Joe Clark 1",
        "old-joe-clark",
        "Old Joe Clark",
        WORLD,
        "reel",
        168,
        "Appalachian traditional",
        "An American fiddle classic with a slightly ancient flavour.",
        dict(tail=4),
    ),
    (
        "Boil 'Em Cabbage Down",
        "hervir-coles",
        "Bile Them Cabbage Down",
        WORLD,
        "reel",
        96,
        "American traditional",
        "Usually the first thing a square-dance fiddler learns.",
        dict(tail=4),
    ),
    (
        "Cripple Creek",
        "cripple-creek",
        "Cripple Creek",
        WORLD,
        "reel",
        160,
        "Appalachian traditional",
        "Short and catchy. Mark the syncopations clearly.",
        dict(tail=4),
    ),
    (
        "Marching Through Georgia",
        "por-georgia",
        "Marching Through Georgia",
        WORLD,
        "reel",
        176,
        "Henry Clay Work, 1865",
        "A march from the American Civil War that went round the world.",
        dict(tail=4, by="Henry Clay Work", n=1),
    ),
    (
        "Daisy Daisy",
        "daisy",
        "Daisy Bell",
        WORLD,
        "slow_waltz",
        168,
        "A Bicycle Built for Two, 1892",
        "The first song ever sung by a computer, in 1961. A light waltz.",
        dict(by="Harry Dacre", tail=4),
    ),
    (
        "Korybushka",
        "korobushka",
        "Korobeiniki",
        WORLD,
        "reel",
        152,
        "Russian traditional",
        "The Russian dance everyone knows from a video game of falling blocks.",
        dict(up=-9, tail=2),
    ),
    (
        "Blow the Wind Southerly",
        "viento-sur",
        "Blow the Wind Southerly",
        WORLD,
        "slow_waltz",
        126,
        "Northumbrian traditional",
        "A girl asks the wind to bring back her sailor. Long phrases.",
        dict(order="AB", tail=4),
    ),
    (
        "Waters of Tyne",
        "aguas-tyne",
        "The Water of Tyne",
        WORLD,
        "air",
        92,
        "Northumbrian traditional",
        "I cannot get to my love: the river keeps us apart. Make it sing.",
        dict(tail=2),
    ),
    (
        "Blaydon Races",
        "blaydon",
        "Blaydon Races",
        WORLD,
        "jig",
        168,
        "George Ridley, 1862",
        "The unofficial anthem of Newcastle. Full of humour.",
        dict(by="George Ridley", tail=4),
    ),
    (
        "Keel Row",
        "keel-row",
        "The Keel Row",
        WORLD,
        "reel",
        138,
        "Northumbrian traditional",
        "It sounds like dancing feet: keep the dotted rhythms really crisp.",
        dict(n=1, tail=4),
    ),
    (
        "The Leaving of Liverpool",
        "adios-liverpool",
        "Leaving of Liverpool",
        WORLD,
        "reel",
        104,
        "Sailors’ song",
        "The farewell of those who set sail for California.",
        dict(tail=4),
    ),
    (
        "Rosin The Beau",
        "rosin-beau",
        "Rosin the Beau",
        CELT,
        "jig",
        150,
        "Irish traditional",
        "A tune so well loved that it has had dozens of sets of words.",
        dict(tail=4),
    ),
    (
        "Rattling Bog",
        "rattling-bog",
        "The Rattling Bog",
        CELT,
        "reel",
        176,
        "Irish traditional",
        "In the bog there is a tree, on the tree a branch, on the branch a nest… faster every time.",
        dict(tail=4),
    ),
    (
        "Ye Banks and Braes",
        "ye-banks",
        "Ye Banks and Braes",
        CELT,
        "air",
        96,
        "Scottish traditional",
        "Words by Robert Burns to a Scottish air. Calm, with a round sound.",
        dict(tail=4),
    ),
    (
        "Mairie's Wedding",
        "boda-mairi",
        "Mairi’s Wedding",
        CELT,
        "reel",
        176,
        "Scottish traditional",
        "Step we gaily, on we go, all the way to the wedding. A very happy march.",
        dict(tail=4),
    ),
    (
        "The Minstrel Boy",
        "minstrel-boy",
        "The Minstrel Boy",
        CELT,
        "reel",
        144,
        "Irish traditional",
        "The minstrel goes to war with his harp on his back.",
        dict(tail=4, mend=('"D7"A4| G3||', '"D7"A4| "G"G3||')),
    ),
    (
        "Bonnie Dundee",
        "bonnie-dundee",
        "Bonnie Dundee",
        CELT,
        "slow_waltz",
        150,
        "Scottish traditional",
        "Sir Walter Scott gave it words. It rides along like a horseman.",
        dict(tail=4),
    ),
    (
        "Scotland the Brave",
        "scotland-brave",
        "Scotland the Brave",
        CELT,
        "reel",
        160,
        "Pipe march",
        "The most famous pipe march of all. Give the dotted rhythms character.",
        dict(times=1, tail=4),
    ),
    (
        "Scots Wha Hae",
        "scots-wha-hae",
        "Scots Wha Hae",
        CELT,
        "air",
        104,
        "Scottish traditional",
        "For a long time it was Scotland’s anthem. Solemn, unhurried.",
        dict(tail=4, times=1),
    ),
    (
        "All Those Endearing Young Charms",
        "endearing",
        "Believe Me, If All Those Endearing Young Charms",
        CELT,
        "air",
        96,
        "Irish traditional",
        "A love song by Thomas Moore to an Irish tune.",
        dict(tail=4),
    ),
    (
        "Planxty Irwin",
        "planxty-irwin",
        "Planxty Irwin",
        CELT,
        "slow_waltz",
        132,
        "Turlough O’Carolan",
        "By Ireland’s most famous blind harper, for Colonel John Irwin.",
        dict(tail=4, by="Turlough O’Carolan", close=1),
    ),
    (
        "Kelvingrove",
        "kelvingrove",
        "Kelvingrove",
        CELT,
        "slow_waltz",
        126,
        "Scottish traditional",
        "Let us walk to Kelvingrove. A calm waltz with few notes.",
        dict(tail=4),
    ),
    (
        "Road to Dundee",
        "camino-dundee",
        "The Road to Dundee",
        CELT,
        "slow_waltz",
        132,
        "Scottish traditional",
        "A meeting on the road, one winter’s night.",
        dict(tail=4, times=1, mend=('"D7"cAF|G2:|', '"D7"cAF|"G"G2:|')),
    ),
    (
        "Hector the Hero",
        "hector",
        "Hector the Hero",
        CELT,
        "slow_waltz",
        116,
        "James Scott Skinner, 1903",
        "A lament for a friend, a general, by the great Scottish fiddler.",
        dict(tail=4, by="James Scott Skinner", order="AB", times=1),
    ),
    (
        "Bonny Lass of Fyfie",
        "fyvie",
        "The Bonnie Lass o’ Fyvie",
        CELT,
        "reel",
        160,
        "Scottish traditional",
        "A troop of Irish dragoons and a captain in love.",
        dict(tail=4),
    ),
    (
        "Haste To The Wedding",
        "haste-wedding",
        "Haste to the Wedding",
        CELT,
        "jig",
        168,
        "Jig",
        "The jig played at every wedding. A good way into the style.",
        dict(tail=4),
    ),
    (
        "Irish Washerwoman",
        "lavandera",
        "The Irish Washerwoman",
        CELT,
        "jig",
        156,
        "Jig",
        "The best-known jig in the world. Plenty of leaps: slow and light.",
        dict(tail=4),
    ),
    (
        "Swallowtail",
        "golondrina",
        "Swallowtail Jig",
        CELT,
        "jig",
        156,
        "Jig",
        "In a minor key, mysterious, and played at every session.",
        dict(tail=4),
    ),
    (
        "Off She Goes",
        "off-she-goes",
        "Off She Goes",
        CELT,
        "jig",
        162,
        "Jig",
        "A bouncy jig that is easy to love from the first day.",
        dict(tail=4),
    ),
    (
        "Garry Owen",
        "garryowen",
        "Garryowen",
        CELT,
        "jig",
        162,
        "Jig from Limerick",
        "From drinking song to cavalry march.",
        dict(tail=4, home=69),
    ),
    (
        "Cock of the North",
        "cock-north",
        "Cock o’ the North",
        CELT,
        "jig",
        162,
        "Scottish jig",
        "A pipers’ classic that children know too.",
        dict(tail=4),
    ),
    (
        "Lannigan's Ball",
        "lannigan",
        "Lanigan’s Ball",
        CELT,
        "jig",
        156,
        "Jig",
        "A ball that ends the way it had to end. In a minor key.",
        dict(tail=4),
    ),
    (
        "Tenpenny Bit",
        "diez-peniques",
        "Tenpenny Bit",
        CELT,
        "jig",
        156,
        "Jig",
        "A jig from the Irish sessions, with an old-time flavour.",
        dict(
            tail=4,
            mend=[
                ('"C""Am"de^f', '"Am"de^f'),
                ('"Am""F"', '"Am"'),
                ('"C""F"', '"C"'),
                ('"G/b""F"', '"G/b"'),
                ('"Am""G"', '"Am"'),
            ],
        ),
    ),
    (
        "The Connaught Man's Rambles",
        "connacht",
        "The Connachtman’s Rambles",
        CELT,
        "jig",
        156,
        "Jig",
        "A bright jig that suits the flute very well.",
        dict(tail=4),
    ),
    (
        "The Lark In The Morning",
        "alondra-manana",
        "The Lark in the Morning",
        CELT,
        "jig",
        150,
        "Jig in four parts",
        "They say two musician friends learned it from a lark.",
        dict(tail=4, times=1, home=74),
    ),
    (
        "Harvest Home",
        "cosecha",
        "Harvest Home",
        CELT,
        "reel",
        150,
        "Hornpipe",
        "It was danced when the harvest was in. Clean arpeggios.",
        dict(tail=4),
    ),
    (
        "Sailor's Hornpipe",
        "hornpipe-marinero",
        "The Sailor’s Hornpipe",
        DANCE,
        "reel",
        150,
        "College Hornpipe",
        "The one Popeye whistles. A finger study dressed up as a party.",
        dict(tail=4),
    ),
    (
        "Soldiers' Joy",
        "alegria-soldado",
        "Soldier’s Joy",
        DANCE,
        "reel",
        152,
        "Reel",
        "One of the oldest in the repertoire: people were already dancing to it in 1760.",
        {"mend": ('"E7"GE', '"Em"GE'), "tail": 4},  # a G sharp under the G of the tune
    ),
    (
        "Fisher's Hornpipe",
        "fisher",
        "Fisher’s Hornpipe",
        DANCE,
        "reel",
        144,
        "Hornpipe",
        "Arpeggios and scales in D, without a rest.",
        dict(tail=4),
    ),
    (
        "Staten Island",
        "staten-island",
        "Staten Island",
        DANCE,
        "reel",
        156,
        "Hornpipe",
        "Scottish by birth, with a New York name.",
        dict(tail=4),
    ),
    (
        "Flowers of Edinburgh",
        "flores-edimburgo",
        "The Flowers of Edinburgh",
        DANCE,
        "reel",
        152,
        "Scottish reel",
        "Played just the same in Scotland, Ireland and America.",
        dict(tail=4),
    ),
    (
        "Red Haired Boy",
        "pelirrojo",
        "Red Haired Boy",
        DANCE,
        "reel",
        152,
        "Reel",
        "One of the queens of the session, on both sides of the Atlantic.",
        dict(tail=4),
    ),
    (
        "King of the Fairies",
        "rey-hadas",
        "King of the Fairies",
        DANCE,
        "reel",
        144,
        "Irish set dance",
        "They say that if you play it three times, the king appears. In a minor key.",
        dict(tail=4),
    ),
    (
        "Drowsy Maggie",
        "drowsy-maggie",
        "Drowsy Maggie",
        DANCE,
        "reel",
        152,
        "Irish reel",
        "There is nothing drowsy about her. Round and round the note E.",
        dict(tail=4, home=64),
    ),
    (
        "Rigs O' Mallow",
        "mallow",
        "The Rakes of Mallow",
        DANCE,
        "reel",
        168,
        "Polka",
        "Simple and very rhythmic: perfect for a first party.",
        dict(tail=4),
    ),
    (
        "The White Cockade",
        "escarapela",
        "The White Cockade",
        DANCE,
        "reel",
        160,
        "Scottish reel",
        "The badge of the Jacobites, turned into a dance.",
        dict(tail=4, mend=('"Em"dB "D7"B:|', '"Em"dB "G"B:|')),
    ),
    (
        "Petronella",
        "petronella",
        "Petronella",
        DANCE,
        "reel",
        152,
        "Country dance",
        "A figure dance from 1820 that is still danced the same way.",
        dict(tail=4),
    ),
    (
        "John Peel",
        "john-peel",
        "John Peel",
        DANCE,
        "reel",
        144,
        "Cumbrian traditional",
        "The hunting mornings of a Cumbrian neighbour.",
        dict(tail=4),
    ),
    (
        "Jenny Lind",
        "jenny-lind",
        "Jenny Lind Polka",
        DANCE,
        "reel",
        160,
        "Polka",
        "Dedicated to the soprano they called the Swedish Nightingale.",
        {"level": 3, "tail": 4},  # the naturals of its second half are only G major
    ),
    (
        "The Swiss Boy",
        "chico-suizo",
        "The Swiss Boy",
        DANCE,
        "reel",
        160,
        "Polka",
        "A breath of the Alps to dance to.",
        dict(tail=4),
    ),
    (
        "Nonesuch",
        "nonesuch",
        "Nonesuch",
        OLD,
        "reel",
        132,
        "John Playford, 1651",
        "From the first English book of dances. It sounds like a candlelit ballroom.",
        dict(tail=4, by="Anonymous"),
    ),
    (
        "Staines Morris",
        "staines-morris",
        "Staines Morris",
        OLD,
        "reel",
        138,
        "Morris dance, 16th century",
        "For dancing in May, with bells around your ankles.",
        dict(tail=4, by="Anonymous"),
    ),
    (
        "Hole in the Wall",
        "agujero-muro",
        "Hole in the Wall",
        OLD,
        "air",
        104,
        "Henry Purcell, 1695",
        "A slow hornpipe by Purcell that became a ballroom dance.",
        dict(tail=4, by="Henry Purcell", order="AABB"),
    ),
    (
        "Jig from the Water Music",
        "musica-acuatica",
        "Jig from the Water Music",
        OLD,
        "jig",
        156,
        "George Frideric Handel, 1717",
        "First heard on a barge on the Thames, for the king.",
        dict(tail=4, by="George Frideric Handel", order="AABB"),
    ),
    (
        "O'Carolan's Concerto",
        "concierto-carolan",
        "O’Carolan’s Concerto",
        OLD,
        "reel",
        138,
        "Turlough O’Carolan",
        "The Irish harper wanted to write like the Italians he admired.",
        dict(tail=4, by="Turlough O’Carolan", times=1),
    ),
    (
        "Huntsman's Chorus",
        "coro-cazadores",
        "Huntsmen’s Chorus",
        OLD,
        "reel",
        152,
        "Carl Maria von Weber, Der Freischütz",
        "The most famous chorus from the first great German Romantic opera.",
        dict(tail=4, by="Carl Maria von Weber"),
    ),
    (
        "The Holly and the Ivy",
        "acebo-hiedra",
        "The Holly and the Ivy",
        XMAS,
        "carol",
        116,
        "English carol",
        "Of all the trees that are in the wood, the holly bears the crown.",
        # The database puts it in F with chords in D, and an F natural in the upbeat: it is the turn of its third bar
        {"mend": ("![K:F]! =Fde", "Ade"), "up": -2, "tail": 4},
    ),
    (
        "God rest you, merry gentlemen",
        "dios-os-guarde",
        "God Rest Ye Merry, Gentlemen",
        XMAS,
        "carol",
        132,
        "English carol",
        "The carol they sing at Scrooge’s door. In a minor key.",
        dict(tail=4),
    ),
    (
        "Good Christian Men Rejoice",
        "in-dulci-jubilo",
        "In dulci jubilo",
        XMAS,
        "carol",
        132,
        "German carol, 14th century",
        "Legend has it that dancing angels taught it.",
        dict(tail=4),
    ),
    (
        "Nos Galan",
        "deck-the-halls",
        "Deck the Halls",
        XMAS,
        "carol",
        152,
        "Welsh carol",
        "Fa la la la la. It started life as a Welsh New Year’s Eve song.",
        dict(tail=4, mend=('A/2B/2c "Bb"', 'A/2=B/2c "Bb"')),
    ),
    (
        "Ding Dong",
        "ding-dong",
        "Ding Dong Merrily on High",
        XMAS,
        "carol",
        152,
        "Branle de l’Official, 1589",
        "A French dance from 1589 with the longest “gloria” in the world: take a good breath.",
        dict(tail=4),
    ),
    (
        "The Boar's Head",
        "cabeza-jabali",
        "The Boar’s Head Carol",
        XMAS,
        "carol",
        126,
        "English carol, 15th century",
        "Still sung in Oxford as the dinner is carried in.",
        dict(tail=4),
    ),
    (
        "Wassail 2",
        "wassail",
        "Here We Come A-wassailing",
        XMAS,
        "jig",
        138,
        "English carol",
        "From house to house, with a big cup and a wish to sing.",
        dict(tail=4),
    ),
]
MAJOR = {
    0: "C",
    1: "Db",
    2: "D",
    3: "Eb",
    4: "E",
    5: "F",
    6: "F#",
    7: "G",
    8: "Ab",
    9: "A",
    10: "Bb",
    11: "B",
}
FIFTHS = {
    n + a: "FCGDAEB".index(n) - 1 + 7 * k
    for n in "FCGDAEB"
    for a, k in (("bb", -2), ("b", -1), ("", 0), ("#", 1), ("##", 2))
}
NAMES = {v: k for k, v in FIFTHS.items()}


def speller(tonic, minor):
    """pitch class -> name, close to the key: the third of a dominant is a leading note, not a flat"""
    f = FIFTHS[tonic]
    span = range(f - 4, f + 8) if minor else range(f - 3, f + 9)
    span = span if not minor else range(f - 5, f + 7)
    return {(7 * x) % 12: NAMES[x] for x in span if x in NAMES}


def tonics(pc, minor):
    return (MAJOR[(pc + 3) % 12],) if minor else (MAJOR[pc],)


def build(row, data=None, rights=RIGHTS):
    title, pid, name, coll, style, bpm, subtitle, about, o = row
    if not data:
        t = abc.tunes(SRC)[title][o.get("n", 0)]
        if o.get("mend"):
            for was, now in [o["mend"]] if isinstance(o["mend"][0], str) else o["mend"]:
                assert was in "".join(t["parts"].values()), f"{pid}: there is nothing to mend"
                t = {**t, "parts": {k: v.replace(was, now) for k, v in t["parts"].items()}}
        data = abc.read({**t, "Y": o["order"]} if o.get("order") else t)
    notes, chords, total, meter, (tonic, minor), u, square = data
    bar = meter[0] * 4 / meter[1]
    u = float(u)
    minor = bool(o.get("minor", minor))
    assert square > 0.9, f"{pid}: only {square:.0%} of the bar lines are in their place"
    notes = [[float(q) - u, float(d), m] for q, d, m in notes]
    chords = [[float(q) - u, c] for q, c in chords]
    n = math.ceil((float(total) - u) / bar - 0.02)
    L = n * bar
    if o.get(
        "minor"
    ):  # written with the signature of its relative or of another mode: the last note is the one that rules
        tonic = abc.qual(chords[0][1]).split("/")[0].rstrip("m7")
    pc0 = (abc.STEP[tonic[0]] + tonic.count("#") - tonic.count("b")) % 12

    def sec(q):
        return q * 60 / bpm

    ms = [m for *_, m in notes]
    best = None
    for sh in [o["up"]] if "up" in o else range(-9, 10):
        lo, hi = min(ms) + sh, max(ms) + sh
        if lo < 60 or hi > 91:
            continue
        pc = (pc0 + sh) % 12
        k = MAJOR[pc] if not minor else NAMES[FIFTHS[MAJOR[(pc + 3) % 12]] + 3]
        _, _, pts, _ = level.grade(
            [[q, d, m + sh] for q, d, m in notes],
            sec,
            k[0].lower() + k[1:].replace("b", "-") if minor else k.replace("b", "-"),
        )
        w = (
            pts
            + (0.3 * (62 - lo) if lo < 62 else 0)
            + 0.12 * max(0, hi - 81)
            + (0.04 if pts < 5 else 0.3) * abs(sh)
            + 0.02 * max(0, 67 - lo)
        )
        if best is None or w < best[0]:
            best = (w, sh, k)
    _, sh, k = best
    sp = speller(k, minor)

    def nm(m):
        return (lambda s: f"{s}{(m - s.count('#') + s.count('b')) // 12 - 1}")(sp[m % 12])

    def sym(c):
        r = 2 if len(c) > 1 and c[1] in "#b" else 1
        root, rest = c[:r], c[r:]
        rest, _, b = rest.partition("/")

        def f(x):
            return sp[(abc.STEP[x[0]] + x.count("#") - x.count("b") + sh) % 12]

        return f(root) + rest + ("/" + f(b) if b else "")

    # chords by beats; a bar with one chord is written once
    beat = 1.5 if meter[1] == 8 else 1.0
    per = int(round(bar / beat))
    rows = []
    tonicsym = tonic + ("m" if minor else "")
    chords = chords or [[0, tonicsym]]

    def at(q):
        return next((c for a, c in reversed(chords) if a <= q + 1e-6), chords[0][1])

    for b in range(n):
        c = [sym(at(b * bar + k_ * beat)) for k_ in range(per)]
        rows.append(
            c[0]
            if len(set(c)) == 1
            else " ".join(c[::2])
            if per == 4 and c[0] == c[1] and c[2] == c[3]
            else " ".join(c)
        )
    k1 = k + ("m" if minor else "")
    dom = sp[(FIFTHS[k] * 7 + 7) % 12] + "7"
    sub = sp[(FIFTHS[k] * 7 + 5) % 12] + ("m" if minor else "")
    intro = 4 if bar * 60 / bpm < 2.2 else 2
    head = [k1, sub, k1, dom] if intro == 4 else [k1, dom]
    times = o.get("times") or max(1, min(3, math.ceil(52 / sec(L))))
    # a tune that comes home in the middle of its last bar rests one bar more, with everybody on the chord where it ends
    home = rows[-1].split()
    rest = int(len(set(home)) > 1 and home[-1] == k1 and home[0] != k1)
    mel, q = [], 0.0

    def put(a, d, m):
        nonlocal q
        if a > q + 1e-6:
            mel.append(f"R:{a - q!r}")
        mel.append(f"{nm(m + sh)}:{d!r}")
        q = a + d

    base = intro * bar
    for r in range(times):
        last = len(notes) - 1 - (1 if o.get("close") and r + 1 == times else 0)
        for i, (a, d, m) in enumerate(notes[: last + 1]):
            a += base + r * L
            end = base + (r + 1) * L - (u if r + 1 < times else 0)
            if i == last and r + 1 == times:
                d = end - a + rest * bar  # the last one stays
            else:
                d = min(d, end - a)
            if d > 1e-6:
                put(a, d, m)
    home = bool(o.get("home"))
    if home:
        mel.append(f"{nm(o['home'] + sh)}:{bar!r}")
    rows = rows * times
    if o.get("close"):
        rows[-1] = k1
    secs = [S(intro, 0)]
    for r in range(times):
        g = min(8, n) if n % 8 == 0 or n > 12 else n
        c = n // g + (n % g > 0)
        for j in range(c):
            secs.append(
                S(min(g, n - j * g), max(1, min(4, round(1 + 3 * (r * c + j) / max(1, times * c - 1)))))
            )
    secs[-1].bars += rest + home
    # Bars that the band has for itself after the last note, when somebody has written an ending for it
    tail = o.get("tail", 0)
    if tail:
        mel.append(f"R:{tail * bar!r}")
        secs.append(S(tail, 1))
    z = zlib.crc32(pid.encode())
    pal = PAL.get(style, PAL["reel"])
    key = (k[0].lower() + k[1:].replace("b", "-")) if minor else k.replace("b", "-")
    return Piece(
        id=pid,
        title=name,
        composer=o.get("by", "Traditional"),
        collection=coll,
        bpm=bpm,
        meter=meter,
        key=o.get("sign", key),
        melody=" ".join(mel),
        chords=" | ".join(head + rows + [k1] * (rest + home + tail)),
        sections=secs,
        style=style,
        beat=o.get("beat", 2.0 if meter == (3, 2) else beat),
        kids=bool(o.get("kids")),
        level=o.get("level", 0),
        subtitle=subtitle,
        about=about,
        palette=pal[z % len(pal)],
        ambience=AMB.get(style, "fireflies"),
        rubato=0,
        ritard=2 if style in ("air", "slow_waltz", "carol") else 1.5,
        rights=rights,
    )


def pieces():
    return [build(r) for r in LIST]
