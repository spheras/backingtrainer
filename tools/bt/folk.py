"""Traditional tunes from the Nottingham Music Database, each with a band of its own.
To add one: a line in LIST. Key, length, levels and the way it grows are worked out here."""

import math
import zlib
from pathlib import Path

from . import abc, level
from .music import Piece
from .music import Section as S

SRC = Path(__file__).resolve().parent.parent / "scores" / "nottingham.abc"
RIGHTS = "Melodía tradicional o de dominio público, tomada de la Nottingham Music Database (Eric Foxley; edición de Jukedeck, GPL-3.0). Arreglo propio, GPL-3.0."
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
    "vals": [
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
    "vals": "petals",
    "air": "fireflies",
    "carol": "snow",
    "kidsband": "confetti",
}
KIDS, WORLD, CELT, DANCE, XMAS, OLD = (
    "Primeros pasos",
    "Canciones del mundo",
    "Irlanda y Escocia",
    "Bailes",
    "Navidad",
    "Música antigua",
)

# title in the database | id | title | collection | style | bpm (quarters) | subtitle | about | options: n (which one of that title), order (parts to play), key (fixed), kids, times
LIST = [
    (
        "Polly Put the Kettle on",
        "polly",
        "Polly pon la tetera",
        KIDS,
        "kidsband",
        116,
        "Popular inglesa",
        "Una canción de corro para el té de las cinco. Notas cortas y alegres.",
        dict(kids=1, order="A"),
    ),
    (
        "Nick Nack Paddy Whack",
        "nick-nack",
        "Este viejo",
        KIDS,
        "kidsband",
        132,
        "This Old Man",
        "La canción de contar que se canta en todos los colegios ingleses. Pocas notas y muy seguidas.",
        dict(kids=1),
    ),
    (
        "Grand Old Duke of York",
        "duque-york",
        "El viejo duque de York",
        KIDS,
        "kidsband",
        120,
        "Popular inglesa",
        "Diez mil soldados suben la cuesta y la vuelven a bajar. La melodía hace lo mismo.",
        dict(kids=1),
    ),
    (
        "Pop Goes the Wheezle",
        "comadreja",
        "Pop, la comadreja",
        KIDS,
        "jig",
        108,
        "Pop Goes the Weasel",
        "La melodía de las cajas de sorpresas. Espera el «pop».",
        dict(kids=1),
    ),
    (
        "She'll be Coming Round the Mountain",
        "montana-vendra",
        "Vendrá por la montaña",
        KIDS,
        "kidsband",
        168,
        "She'll Be Coming 'Round the Mountain",
        "Cuando venga, vendrá en seis caballos blancos. Ideal para tocar en grupo.",
        dict(kids=1),
    ),
    (
        "John Brown's Body",
        "gloria-aleluya",
        "Gloria, gloria, aleluya",
        KIDS,
        "jig",
        120,
        "John Brown's Body",
        "Himno, marcha y canción de excursión, todo con la misma melodía.",
        dict(kids=1),
    ),
    (
        "Saints",
        "santos-faciles",
        "Los santos, para empezar",
        KIDS,
        "kidsband",
        160,
        "When the Saints, versión fácil",
        "La melodía sola, sin adornos. Cuando te salga, prueba la versión con swing.",
        dict(kids=1),
    ),
    (
        "Oh Susanna",
        "oh-susana",
        "Oh, Susana",
        WORLD,
        "reel",
        92,
        "Stephen Foster, 1848",
        "Vengo de Alabama con el banjo en la rodilla. Ligera y sin correr.",
        dict(by="Stephen Foster", kids=1),
    ),
    (
        "Buffalo Gals",
        "buffalo-gals",
        "Buffalo Gals",
        WORLD,
        "reel",
        160,
        "Popular de Estados Unidos",
        "¿No vas a salir esta noche a bailar a la luz de la luna?",
        {},
    ),
    (
        "Little Brown Jug",
        "jarrita-marron",
        "La jarrita marrón",
        WORLD,
        "reel",
        168,
        "Joseph Winner, 1869",
        "Una canción de taberna que Glenn Miller convirtió en éxito de baile.",
        dict(by="Joseph Winner", order="AB"),
    ),
    (
        "Drunken Sailor",
        "marinero-borracho",
        "El marinero borracho",
        WORLD,
        "reel",
        168,
        "Saloma marinera",
        "¿Qué haremos con el marinero borracho? Se cantaba tirando de las cuerdas del barco.",
        dict(minor=1),
    ),
    (
        "Golden Slippers",
        "zapatillas-oro",
        "Zapatillas de oro",
        WORLD,
        "reel",
        168,
        "James A. Bland, 1879",
        "Una de las canciones que más se tocan en los bailes populares americanos.",
        dict(by="James A. Bland"),
    ),
    (
        "Turkey in the Straw",
        "pavo-paja",
        "Un pavo en la paja",
        WORLD,
        "reel",
        160,
        "Popular de Estados Unidos",
        "La has oído en mil dibujos animados. Corcheas seguidas: empieza despacio.",
        {},
    ),
    (
        "Old Joe Clark 1",
        "old-joe-clark",
        "Old Joe Clark",
        WORLD,
        "reel",
        168,
        "Popular de los Apalaches",
        "Un clásico del violín americano, con un sabor un poco antiguo.",
        {},
    ),
    (
        "Boil 'Em Cabbage Down",
        "hervir-coles",
        "A hervir las coles",
        WORLD,
        "reel",
        96,
        "Popular de Estados Unidos",
        "Suele ser lo primero que aprenden los violinistas de baile.",
        {},
    ),
    (
        "Cripple Creek",
        "cripple-creek",
        "Cripple Creek",
        WORLD,
        "reel",
        160,
        "Popular de los Apalaches",
        "Corta y pegadiza. Las síncopas, muy marcadas.",
        {},
    ),
    (
        "Marching Through Georgia",
        "por-georgia",
        "Marchando por Georgia",
        WORLD,
        "reel",
        176,
        "Henry Clay Work, 1865",
        "Una marcha de la guerra de Secesión que dio la vuelta al mundo.",
        dict(by="Henry Clay Work", n=1),
    ),
    (
        "Daisy Daisy",
        "daisy",
        "Una bicicleta para dos",
        WORLD,
        "vals",
        168,
        "Daisy Bell, 1892",
        "La primera canción que cantó un ordenador, en 1961. Un vals ligero.",
        dict(by="Harry Dacre"),
    ),
    (
        "Korybushka",
        "korobushka",
        "Korobéiniki",
        WORLD,
        "reel",
        152,
        "Popular rusa",
        "El baile ruso que todo el mundo conoce por un videojuego de piezas que caen.",
        dict(minor=1),
    ),
    (
        "Blow the Wind Southerly",
        "viento-sur",
        "Sopla, viento del sur",
        WORLD,
        "vals",
        126,
        "Popular de Northumbria",
        "Una chica pide al viento que le devuelva a su marinero. Frases largas.",
        dict(order="AB"),
    ),
    (
        "Waters of Tyne",
        "aguas-tyne",
        "Las aguas del Tyne",
        WORLD,
        "air",
        92,
        "Popular de Northumbria",
        "No puedo llegar hasta mi amor: el río nos separa. Muy cantada.",
        {},
    ),
    (
        "Blaydon Races",
        "blaydon",
        "Las carreras de Blaydon",
        WORLD,
        "jig",
        168,
        "George Ridley, 1862",
        "El himno oficioso de Newcastle. Mucho humor.",
        dict(by="George Ridley"),
    ),
    (
        "Keel Row",
        "keel-row",
        "The Keel Row",
        WORLD,
        "reel",
        138,
        "Popular de Northumbria",
        "Suena a pasos de baile: puntillos bien cortos.",
        dict(n=1),
    ),
    (
        "The Leaving of Liverpool",
        "adios-liverpool",
        "Adiós a Liverpool",
        WORLD,
        "reel",
        104,
        "Canción de marineros",
        "La despedida de los que se embarcaban para California.",
        {},
    ),
    (
        "Rosin The Beau",
        "rosin-beau",
        "Rosin the Beau",
        CELT,
        "jig",
        150,
        "Popular irlandesa",
        "Una melodía tan querida que ha tenido decenas de letras.",
        {},
    ),
    (
        "Rattling Bog",
        "rattling-bog",
        "The Rattling Bog",
        CELT,
        "reel",
        176,
        "Popular irlandesa",
        "En el pantano hay un árbol, en el árbol una rama, en la rama un nido… y cada vez más rápido.",
        {},
    ),
    (
        "Ye Banks and Braes",
        "ye-banks",
        "Riberas del Doon",
        CELT,
        "air",
        96,
        "Ye Banks and Braes",
        "Letra de Robert Burns sobre un aire escocés. Tranquila, con el sonido redondo.",
        {},
    ),
    (
        "Mairie's Wedding",
        "boda-mairi",
        "La boda de Mairi",
        CELT,
        "reel",
        176,
        "Popular escocesa",
        "Paso a paso vamos todos hacia la boda. Una marcha muy alegre.",
        {},
    ),
    (
        "The Minstrel Boy",
        "minstrel-boy",
        "El joven trovador",
        CELT,
        "reel",
        144,
        "The Minstrel Boy",
        "El trovador se va a la guerra con el arpa a la espalda.",
        {},
    ),
    (
        "Bonnie Dundee",
        "bonnie-dundee",
        "Bonnie Dundee",
        CELT,
        "vals",
        150,
        "Popular escocesa",
        "Sir Walter Scott le puso letra. Tiene aire de jinete.",
        {},
    ),
    (
        "Scotland the Brave",
        "scotland-brave",
        "Escocia la valiente",
        CELT,
        "reel",
        160,
        "Marcha de gaitas",
        "La marcha de las gaitas por excelencia. Puntillos con carácter.",
        dict(times=1),
    ),
    (
        "Scots Wha Hae",
        "scots-wha-hae",
        "Scots Wha Hae",
        CELT,
        "air",
        104,
        "Popular escocesa",
        "Durante mucho tiempo fue el himno de Escocia. Solemne, sin prisa.",
        dict(times=1),
    ),
    (
        "All Those Endearing Young Charms",
        "endearing",
        "Si todos tus encantos",
        CELT,
        "air",
        96,
        "Believe Me, If All Those Endearing Young Charms",
        "Una canción de amor de Thomas Moore sobre una melodía irlandesa.",
        {},
    ),
    (
        "Planxty Irwin",
        "planxty-irwin",
        "Planxty Irwin",
        CELT,
        "vals",
        132,
        "Turlough O’Carolan",
        "Del arpista ciego más famoso de Irlanda, para el coronel John Irwin.",
        dict(by="Turlough O’Carolan"),
    ),
    (
        "Kelvingrove",
        "kelvingrove",
        "Kelvingrove",
        CELT,
        "vals",
        126,
        "Popular escocesa",
        "Vámonos a pasear a Kelvingrove. Un vals tranquilo y con pocas notas.",
        {},
    ),
    (
        "Road to Dundee",
        "camino-dundee",
        "El camino de Dundee",
        CELT,
        "vals",
        132,
        "Popular escocesa",
        "Un encuentro en el camino, una noche de invierno.",
        dict(times=1),
    ),
    (
        "Hector the Hero",
        "hector",
        "Hector the Hero",
        CELT,
        "vals",
        116,
        "James Scott Skinner, 1903",
        "Un lamento por un general amigo, escrito por el gran violinista escocés.",
        dict(by="James Scott Skinner", order="AB", times=1),
    ),
    (
        "Bonny Lass of Fyfie",
        "fyvie",
        "La muchacha de Fyvie",
        CELT,
        "reel",
        160,
        "Popular escocesa",
        "Una compañía de dragones irlandeses y un capitán enamorado.",
        {},
    ),
    (
        "Haste To The Wedding",
        "haste-wedding",
        "Deprisa a la boda",
        CELT,
        "jig",
        168,
        "Jig",
        "La jig que se toca en todas las bodas. Buena para empezar con el género.",
        {},
    ),
    (
        "Irish Washerwoman",
        "lavandera",
        "La lavandera irlandesa",
        CELT,
        "jig",
        156,
        "Jig",
        "La jig más conocida del mundo. Muchos saltos: despacio y ligero.",
        {},
    ),
    (
        "Swallowtail",
        "golondrina",
        "La cola de golondrina",
        CELT,
        "jig",
        156,
        "Swallowtail Jig",
        "En modo menor, misteriosa y muy tocada en las sesiones.",
        {},
    ),
    (
        "Off She Goes",
        "off-she-goes",
        "Allá va",
        CELT,
        "jig",
        162,
        "Off She Goes",
        "Una jig de saltitos que se deja querer desde el primer día.",
        {},
    ),
    (
        "Garry Owen",
        "garryowen",
        "Garryowen",
        CELT,
        "jig",
        162,
        "Jig de Limerick",
        "De canción de taberna a marcha de caballería.",
        {},
    ),
    (
        "Cock of the North",
        "cock-north",
        "El gallo del norte",
        CELT,
        "jig",
        162,
        "Jig escocesa",
        "Un clásico de las gaitas que también conocen los niños.",
        {},
    ),
    (
        "Lannigan's Ball",
        "lannigan",
        "El baile de Lannigan",
        CELT,
        "jig",
        156,
        "Jig",
        "Un baile que acaba como tiene que acabar. En modo menor.",
        {},
    ),
    (
        "Tenpenny Bit",
        "diez-peniques",
        "La moneda de diez peniques",
        CELT,
        "jig",
        156,
        "Tenpenny Bit",
        "Jig de las sesiones irlandesas, con sabor antiguo.",
        {},
    ),
    (
        "The Connaught Man's Rambles",
        "connacht",
        "Las andanzas del hombre de Connacht",
        CELT,
        "jig",
        156,
        "Jig",
        "Una jig luminosa, muy flautística.",
        {},
    ),
    (
        "The Lark In The Morning",
        "alondra-manana",
        "La alondra por la mañana",
        CELT,
        "jig",
        150,
        "Jig en cuatro partes",
        "Dos amigos músicos la aprendieron de una alondra, dicen.",
        dict(times=1),
    ),
    (
        "Harvest Home",
        "cosecha",
        "La cosecha",
        CELT,
        "reel",
        150,
        "Harvest Home, hornpipe",
        "Se bailaba al terminar la siega. Arpegios limpios.",
        {},
    ),
    (
        "Sailor's Hornpipe",
        "hornpipe-marinero",
        "El baile del marinero",
        DANCE,
        "reel",
        150,
        "College Hornpipe",
        "La que silba Popeye. Un estudio de dedos disfrazado de fiesta.",
        {},
    ),
    (
        "Soldiers' Joy",
        "alegria-soldado",
        "La alegría del soldado",
        DANCE,
        "reel",
        152,
        "Reel",
        "De las más antiguas del repertorio: ya se bailaba en 1760.",
        {},
    ),
    (
        "Fisher's Hornpipe",
        "fisher",
        "El hornpipe de Fisher",
        DANCE,
        "reel",
        144,
        "Hornpipe",
        "Arpegios y escalas en Re, sin descanso.",
        {},
    ),
    (
        "Staten Island",
        "staten-island",
        "Staten Island",
        DANCE,
        "reel",
        156,
        "Hornpipe",
        "Escocesa de origen, con nombre neoyorquino.",
        {},
    ),
    (
        "Flowers of Edinburgh",
        "flores-edimburgo",
        "Las flores de Edimburgo",
        DANCE,
        "reel",
        152,
        "Reel escocés",
        "Se toca igual en Escocia, en Irlanda y en América.",
        {},
    ),
    (
        "Red Haired Boy",
        "pelirrojo",
        "El chico pelirrojo",
        DANCE,
        "reel",
        152,
        "Red Haired Boy",
        "Una de las reinas de las sesiones, a los dos lados del Atlántico.",
        {},
    ),
    (
        "King of the Fairies",
        "rey-hadas",
        "El rey de las hadas",
        DANCE,
        "reel",
        144,
        "Danza irlandesa",
        "Dicen que si la tocas tres veces, el rey aparece. En modo menor.",
        {},
    ),
    (
        "Drowsy Maggie",
        "drowsy-maggie",
        "Maggie la dormilona",
        DANCE,
        "reel",
        152,
        "Reel irlandés",
        "De dormilona no tiene nada. Vueltas y vueltas sobre el Mi.",
        {},
    ),
    (
        "Rigs O' Mallow",
        "mallow",
        "Los juerguistas de Mallow",
        DANCE,
        "reel",
        168,
        "Polca",
        "Sencilla y muy rítmica: perfecta para la primera fiesta.",
        {},
    ),
    (
        "The White Cockade",
        "escarapela",
        "La escarapela blanca",
        DANCE,
        "reel",
        160,
        "Reel escocés",
        "El distintivo de los jacobitas, convertido en baile.",
        {},
    ),
    (
        "Petronella",
        "petronella",
        "Petronella",
        DANCE,
        "reel",
        152,
        "Contradanza",
        "Un baile de figuras de 1820 que aún se baila igual.",
        {},
    ),
    (
        "John Peel",
        "john-peel",
        "John Peel",
        DANCE,
        "reel",
        144,
        "Popular de Cumbria",
        "Las mañanas de caza de un vecino de Cumbria.",
        {},
    ),
    (
        "Jenny Lind",
        "jenny-lind",
        "La polca de Jenny Lind",
        DANCE,
        "reel",
        160,
        "Polca",
        "Dedicada a la soprano a la que llamaban el ruiseñor sueco.",
        {},
    ),
    (
        "The Swiss Boy",
        "chico-suizo",
        "El chico suizo",
        DANCE,
        "reel",
        160,
        "Polca",
        "Aire de los Alpes para bailar.",
        {},
    ),
    (
        "Nonesuch",
        "nonesuch",
        "Nonesuch",
        OLD,
        "reel",
        132,
        "John Playford, 1651",
        "Del primer libro inglés de bailes. Suena a salón con velas.",
        dict(by="Anónimo"),
    ),
    (
        "Staines Morris",
        "staines-morris",
        "Danza de Staines",
        OLD,
        "reel",
        138,
        "Danza morris, siglo XVI",
        "Para bailar en mayo, con cascabeles en los tobillos.",
        dict(by="Anónimo"),
    ),
    (
        "Hole in the Wall",
        "agujero-muro",
        "Un agujero en el muro",
        OLD,
        "air",
        104,
        "Henry Purcell, 1695",
        "Un hornpipe lento de Purcell que se convirtió en baile de salón.",
        dict(by="Henry Purcell", order="AABB"),
    ),
    (
        "Jig from the Water Music",
        "musica-acuatica",
        "Giga de la Música acuática",
        OLD,
        "jig",
        156,
        "Georg Friedrich Händel, 1717",
        "Se estrenó en una barca por el Támesis, para el rey.",
        dict(by="Georg Friedrich Händel", order="AABB"),
    ),
    (
        "O'Carolan's Concerto",
        "concierto-carolan",
        "El concierto de O’Carolan",
        OLD,
        "reel",
        138,
        "Turlough O’Carolan",
        "El arpista irlandés quiso escribir como los italianos que admiraba.",
        dict(by="Turlough O’Carolan", times=1),
    ),
    (
        "Huntsman's Chorus",
        "coro-cazadores",
        "El coro de los cazadores",
        OLD,
        "reel",
        152,
        "Carl Maria von Weber, El cazador furtivo",
        "El coro más famoso de la primera gran ópera romántica alemana.",
        dict(by="Carl Maria von Weber"),
    ),
    (
        "The Holly and the Ivy",
        "acebo-hiedra",
        "El acebo y la hiedra",
        XMAS,
        "carol",
        116,
        "Villancico inglés",
        "De todos los árboles del bosque, el acebo lleva la corona.",
        {},
    ),
    (
        "God rest you, merry gentlemen",
        "dios-os-guarde",
        "Dios os guarde, caballeros",
        XMAS,
        "carol",
        132,
        "Villancico inglés",
        "El villancico que cantan a la puerta de Scrooge. En modo menor.",
        {},
    ),
    (
        "Good Christian Men Rejoice",
        "in-dulci-jubilo",
        "In dulci jubilo",
        XMAS,
        "carol",
        132,
        "Villancico alemán, siglo XIV",
        "Cuenta la leyenda que lo enseñaron los ángeles bailando.",
        {},
    ),
    (
        "Nos Galan",
        "deck-the-halls",
        "Ya llegó la Navidad",
        XMAS,
        "carol",
        152,
        "Deck the Halls",
        "Fa la la la la. Nació como canción galesa de Nochevieja.",
        {},
    ),
    (
        "Ding Dong",
        "ding-dong",
        "Ding dong, alegres campanas",
        XMAS,
        "carol",
        152,
        "Ding Dong Merrily on High",
        "Una danza francesa de 1589 con el «gloria» más largo del mundo: coge aire.",
        {},
    ),
    (
        "The Boar's Head",
        "cabeza-jabali",
        "La cabeza de jabalí",
        XMAS,
        "carol",
        126,
        "Villancico inglés, siglo XV",
        "Se canta todavía en Oxford mientras entra la cena.",
        {},
    ),
    (
        "Wassail 2",
        "wassail",
        "Ronda de los buenos deseos",
        XMAS,
        "jig",
        138,
        "Wassail",
        "De casa en casa, con una taza grande y ganas de cantar.",
        {},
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
    sec = lambda q: q * 60 / bpm
    ms = [m for *_, m in notes]
    best = None
    for sh in range(-9, 10):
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
    nm = lambda m: (lambda s: f"{s}{(m - s.count('#') + s.count('b')) // 12 - 1}")(sp[m % 12])

    def sym(c):
        r = 2 if len(c) > 1 and c[1] in "#b" else 1
        root, rest = c[:r], c[r:]
        rest, _, b = rest.partition("/")
        f = lambda x: sp[(abc.STEP[x[0]] + x.count("#") - x.count("b") + sh) % 12]
        return f(root) + rest + ("/" + f(b) if b else "")

    # chords by beats; a bar with one chord is written once
    beat = 1.5 if meter[1] == 8 else 1.0
    per = int(round(bar / beat))
    rows = []
    tonicsym = tonic + ("m" if minor else "")
    chords = chords or [[0, tonicsym]]
    at = lambda q: next((c for a, c in reversed(chords) if a <= q + 1e-6), chords[0][1])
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
    mel, q = [], 0.0

    def put(a, d, m):
        nonlocal q
        if a > q + 1e-6:
            mel.append(f"R:{a - q!r}")
        mel.append(f"{nm(m + sh)}:{d!r}")
        q = a + d

    base = intro * bar
    for r in range(times):
        for i, (a, d, m) in enumerate(notes):
            a += base + r * L
            end = base + (r + 1) * L - (u if r + 1 < times else 0)
            if i == len(notes) - 1 and r + 1 == times:
                d = end - a  # the last one stays
            d = min(d, end - a)
            if d > 1e-6:
                put(a, d, m)
    secs = [S(intro, 0)]
    for r in range(times):
        g = min(8, n) if n % 8 == 0 or n > 12 else n
        c = n // g + (n % g > 0)
        for j in range(c):
            secs.append(
                S(min(g, n - j * g), max(1, min(4, round(1 + 3 * (r * c + j) / max(1, times * c - 1)))))
            )
    z = zlib.crc32(pid.encode())
    pal = PAL.get(style, PAL["reel"])
    key = (k[0].lower() + k[1:].replace("b", "-")) if minor else k.replace("b", "-")
    return Piece(
        id=pid,
        title=name,
        composer=o.get("by", "Tradicional"),
        collection=coll,
        bpm=bpm,
        meter=meter,
        key=key,
        melody=" ".join(mel),
        chords=" | ".join(head + rows * times),
        sections=secs,
        style=style,
        beat=2.0 if meter == (3, 2) else beat,
        kids=bool(o.get("kids")),
        subtitle=subtitle,
        about=about,
        palette=pal[z % len(pal)],
        ambience=AMB.get(style, "fireflies"),
        rubato=0.5 if style in ("air", "vals") else 0.25 if style == "carol" else 0,
        ritard=2 if style in ("air", "vals", "carol") else 1.5,
        rights=rights,
    )


def pieces():
    return [build(r) for r in LIST]
