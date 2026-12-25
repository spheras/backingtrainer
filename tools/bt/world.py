"""Songs from many places whose melody comes from the scores of Wikipedia (scores/world.txt), with chords and a band of our own.
To add one: a block in world.txt (id, page, metre key [minor] pickup, melody, chords by bars) and a line in LIST."""
from pathlib import Path
from . import folk
from .abc import STEP
from .folk import KIDS, WORLD, CELT, XMAS, OLD

SRC = Path(__file__).resolve().parent.parent / 'scores' / 'world.txt'
RIGHTS = 'Melodía tradicional o de dominio público. Partitura consultada en Wikipedia, «{}» ({}, CC BY-SA 4.0). Acordes y arreglo propios, CC BY-SA 4.0.'
LANG = dict(de='en alemán', it='en italiano', es='en español', eu='en euskera', ca='en catalán', pt='en portugués')
K = dict(kids=1)

# id | title | collection | style | bpm (quarters) | subtitle | about | options, as in folk.py
LIST = [
    ('patitos', 'Todos mis patitos', KIDS, 'kidsband', 112, 'Alle meine Entchen', 'Los patitos nadan en el lago con la cabeza en el agua. Empieza subiendo la escala, nota a nota.', K),
    ('hans', 'Juanito el pequeño', KIDS, 'kidsband', 100, 'Hänschen klein', 'Juanito se va solo a recorrer el mundo con su bastón y su sombrero… y vuelve porque mamá llora.', K),
    ('abejita', 'Zum, zum, zum, abejita', KIDS, 'kidsband', 92, 'Summ, summ, summ', 'Una abeja que zumba alrededor. Cinco notas y muchas ganas.', K),
    ('cucu', 'Cucú, llaman del bosque', KIDS, 'waltz', 132, 'Kuckuck, Kuckuck', 'El cuco anuncia la primavera con sus dos notas. ¿Las oyes al empezar?', K),
    ('pajaros', 'Ya están aquí los pájaros', KIDS, 'kidsband', 126, 'Alle Vögel sind schon da', 'Mirlos, tordos, pinzones y estorninos: han vuelto todos.', K),
    ('zorro', 'Zorro, devuelve el ganso', KIDS, 'kidsband', 138, 'Fuchs, du hast die Gans gestohlen', '¡Zorro, me has robado el ganso! Devuélvelo o vendrá el cazador.', K),
    ('hansel-gretel', 'Hansel y Gretel', KIDS, 'kidsband', 132, 'Hänsel und Gretel', 'Se perdieron en el bosque y encontraron una casita de mazapán. Solo cinco notas.', K),
    ('corderito', 'María tenía un corderito', KIDS, 'kidsband', 120, 'Mary Had a Little Lamb', 'La primera canción que grabó Edison en su fonógrafo. Con tres notas casi la tienes.', K),
    ('avinon', 'En el puente de Aviñón', KIDS, 'kidsband', 100, 'Sur le pont d’Avignon', 'En el puente de Aviñón todos bailan, todos bailan. Ellos saludan así, ellas también.', K),
    ('fuente-clara', 'En la fuente clara', KIDS, 'kidsband', 92, 'À la claire fontaine', 'Una canción francesa muy antigua: hace tiempo que te quiero, nunca te olvidaré.', K),
    ('chinche', 'Una chinche en la pared', KIDS, 'kidsband', 116, 'Auf der Mauer, auf der Lauer', 'Hay una chinche al acecho en la pared. En cada vuelta se canta con una letra menos.', K),
    ('copo', 'Copo de nieve', KIDS, 'waltz', 112, 'Schneeflöckchen, Weißröckchen', 'Copo de nieve, faldita blanca, ¿cuándo vas a caer?', K),
    ('ratoncito', 'Tic, tac, hace el reloj', KIDS, 'jig', 126, 'Hickory Dickory Dock', 'El ratón sube por el reloj, da la una… y baja corriendo.', K),
    ('humpty', 'Humpty Dumpty', KIDS, 'jig', 108, 'Canción de cuna inglesa', 'El huevo que se cayó del muro y nadie supo recomponer.', K),
    ('aranita', 'La araña pequeñita', KIDS, 'jig', 132, 'Itsy Bitsy Spider', 'La araña sube por el canalón, llega la lluvia y la baja. Y vuelta a empezar.', K),
    ('duende', 'Baila un duende en casa', KIDS, 'kidsband', 108, 'Es tanzt ein Bi-Ba-Butzemann', 'Se sacude, se menea y echa el saquito a su espalda. Saltos y corcheas.', K),
    ('cuco-burro', 'El cuco y el burro', KIDS, 'kidsband', 132, 'Carl Friedrich Zelter, 1810', 'Se pelean por ver quién canta mejor. Al final cantan los dos a la vez.', dict(by='Carl Friedrich Zelter', kids=1)),
    ('adios-invierno', 'Adiós, invierno', KIDS, 'waltz', 138, 'Winter, ade!', 'Separarse duele, pero de ti, invierno, me despido riendo.', K),
    ('pajarito', 'Viene volando un pajarito', KIDS, 'waltz', 116, 'Kommt ein Vogel geflogen', 'Se posa en mi pie con una carta de mamá en el pico.', K),
    ('farolillo', 'Voy con mi farolillo', KIDS, 'jig', 120, 'Laterne, Laterne', 'Se canta en noviembre, por la calle, con farolillos de papel. Arriba brillan las estrellas y aquí abajo nosotros.', K),
    ('mambru', 'Mambrú se fue a la guerra', KIDS, 'jig', 144, 'Malbrough s’en va-t-en guerre', 'Qué dolor, qué dolor, qué pena. Una melodía francesa del siglo XVIII que canta media Europa.', K),
    ('alouette', 'Alouette', KIDS, 'kidsband', 138, 'Popular del Canadá francés', 'Alondra, gentil alondra. En cada estrofa se añade una parte más.', K),
    ('copa-arbol', 'En la copa del árbol', KIDS, 'lullaby', 96, 'Rock-a-bye Baby', 'Una nana que mece el viento. Muy suave, sin despertar a nadie.', K),
    ('naranjas', 'Naranjas y limones', KIDS, 'waltz', 160, 'Oranges and Lemons', 'Las campanas de las iglesias de Londres conversan entre ellas.', K),
    ('hejo', 'Hejo, engancha el carro', KIDS, 'reel', 126, 'Canon popular', 'El viento trae lluvia y hay que recoger el trigo. Se canta en canon, y suena a tormenta.', K),
    ('atardecer', 'Qué bien se está al atardecer', KIDS, 'waltz', 116, 'O wie wohl ist mir am Abend', 'Suenan las campanas para ir a descansar. Al final las tocas tú.', K),
    ('gallo-muerto', 'El gallo ha muerto', KIDS, 'kidsband', 132, 'Le coq est mort', 'Ya no cantará más cocodí, cocodá. Un canon triste que da mucha risa.', K),
    ('llueve-pastora', 'Llueve, pastora', KIDS, 'jig', 120, 'Il pleut, il pleut, bergère · 1780', 'Recoge tus blancas ovejas y ven a mi cabaña, que ya truena.', dict(by='Louis-Victor Simon', kids=1)),
    ('trencito-suabo', 'El trenecito de Suabia', KIDS, 'kidsband', 108, 'Auf de schwäbsche Eisebahne', 'Trula, trula, trulalá: un tren con muchas estaciones y una cabra atada al último vagón.', K),
    ('tannenbaum', 'Oh, abeto', XMAS, 'carol', 92, 'O Tannenbaum', 'Verde en verano y verde en invierno. Una de las canciones de Navidad más conocidas del mundo.', K),
    ('campanita', 'Suena, campanita', XMAS, 'carol', 100, 'Kling, Glöckchen, klingelingeling', 'Dejadme entrar, niños, que hace mucho frío. Campanitas en cada estribillo.', K),
    ('cae-la-nieve', 'Cae la nieve', XMAS, 'carol', 84, 'Leise rieselt der Schnee · Eduard Ebel, 1895', 'La nieve cae despacio y el lago está quieto. Toca como si no quisieras despertarlo.', dict(by='Eduard Ebel')),
    ('o-du-frohliche', 'O du fröhliche', XMAS, 'carol', 104, 'Himno siciliano', 'Nació en Sicilia como canto a la Virgen y acabó cerrando las misas de Navidad alemanas.', {}),
    ('venid-ninos', 'Venid, niñitos', XMAS, 'carol', 96, 'Ihr Kinderlein, kommet · 1794', 'Venid todos al portal. Cinco notas casi siempre y un salto para llegar arriba.', dict(by='Johann A. P. Schulz', kids=1)),
    ('todos-los-anos', 'Todos los años igual', XMAS, 'carol', 96, 'Alle Jahre wieder · 1842', 'Todos los años vuelve el Niño a la tierra. Tranquila y muy fácil.', dict(by='Friedrich Silcher', kids=1)),
    ('venid-pastores', 'Venid, pastores', XMAS, 'carol', 132, 'Kommet, ihr Hirten', 'Un villancico de Bohemia con aire de danza y sonido de gaita.', K),
    ('san-nicolas', 'Estemos alegres', XMAS, 'kidsband', 138, 'Lasst uns froh und munter sein', 'Se canta la víspera de San Nicolás, con el plato preparado para los regalos.', K),
    ('dulces-campanas', 'Dulces campanas', XMAS, 'carol', 100, 'Süßer die Glocken nie klingen', 'Nunca suenan las campanas tan dulces como en Navidad. Balanceo de tres en tres.', {}),
    ('quieto', 'Quieto, quieto, quieto', XMAS, 'carol', 88, 'Still, still, still', 'Una nana de Navidad de Salzburgo: que el Niño quiere dormir.', {}),
    ('jose-querido', 'José, querido José', XMAS, 'carol', 108, 'Joseph, lieber Joseph mein · siglo XIV', 'María le pide a José que la ayude a mecer al Niño. Tiene más de seiscientos años.', dict(by='Anónimo')),
    ('maria-espinos', 'María entre los espinos', XMAS, 'carol', 88, 'Maria durch ein Dornwald ging', 'María atraviesa un bosque de espinos que no ha florecido en siete años… y brotan rosas.', {}),
    ('angeles-campos', 'Los ángeles en nuestros campos', XMAS, 'carol', 126, 'Les anges dans nos campagnes', 'Con el «Gloria» más largo de Francia. Reserva aire para él.', {}),
    ('ha-nacido', 'Ha nacido el Niño', XMAS, 'carol', 116, 'Il est né le divin enfant', 'Tocad, oboes; sonad, gaitas. Un villancico francés para bailar.', K),
    ('antorcha', 'Una antorcha, Jeannette, Isabelle', XMAS, 'vals', 176, 'Un flambeau, Jeannette, Isabelle', 'De Provenza, del siglo XVII. Dos lecheras corren al pueblo con antorchas a dar la noticia.', {}),
    ('buey-burro', 'Entre el buey y el burro gris', XMAS, 'carol', 84, 'Entre le bœuf et l’âne gris', 'Duerme el Niño, y mil ángeles alrededor. En modo menor y muy recogida.', {}),
    ('tres-barcos', 'Vi venir tres barcos', XMAS, 'jig', 138, 'I Saw Three Ships', 'Tres barcos entran a puerto la mañana de Navidad. Un villancico inglés que se mueve como el mar.', K),
    ('gloucester', 'La ronda de Gloucestershire', XMAS, 'vals', 160, 'Gloucestershire Wassail', 'De puerta en puerta, brindando a la salud de todos, vacas incluidas.', {}),
    ('ciudad-david', 'En la ciudad del rey David', XMAS, 'carol', 88, 'Once in Royal David’s City · 1849', 'Con ella empieza cada Nochebuena el concierto del King’s College de Cambridge, a una sola voz.', dict(by='Henry John Gauntlett')),
    ('hija-sion', 'Hija de Sión, alégrate', XMAS, 'carol', 116, 'Georg Friedrich Händel, 1747', 'Händel la escribió para recibir a un héroe; luego se quedó a vivir en la Navidad.', dict(by='Georg Friedrich Händel')),
    ('en-belen', 'En Belén ha nacido', XMAS, 'carol', 92, 'Zu Bethlehem geboren · 1638', 'Una melodía sencilla, casi una nana, impresa en Colonia en 1638.', dict(by='Anónimo')),
    ('angel-del-cielo', 'Un ángel del cielo', XMAS, 'carol', 104, 'Mennyből az angyal', 'El villancico que se canta en Hungría alrededor del árbol.', K),
    ('oh-salvador', 'Oh, Salvador, abre los cielos', XMAS, 'carol', 120, 'O Heiland, reiß die Himmel auf · 1666', 'Un canto de Adviento en modo antiguo, el dórico. Firme y con frases largas.', dict(by='Anónimo')),
    ('reyes-magos-marcha', 'La marcha de los Reyes Magos', XMAS, 'reel', 112, 'Popular de Provenza', 'Esta mañana me encontré la comitiva de tres grandes reyes. Bizet la usó en La arlesiana.', {}),
    ('adeste', 'Adeste fideles', XMAS, 'carol', 104, 'Venid, fieles', 'Para tocarla cuando esté toda la familia. Sonido lleno, de órgano.', {}),
    ('ha-brotado', 'Ha brotado una rosa', XMAS, 'air', 92, 'Es ist ein Ros entsprungen', 'Una rosa en mitad del invierno. Se conoce sobre todo en la armonía de Michael Praetorius, de 1609.', dict(by='Anónimo')),
    ('tu-bajas', 'Bajas de las estrellas', XMAS, 'carol', 108, 'Tu scendi dalle stelle · 1754', 'El villancico más querido de Italia, con el balanceo de los gaiteros que bajan de la montaña.', dict(by='Alfonso María de Ligorio')),
    ('mesias', 'Mesias sarritan', XMAS, 'carol', 92, 'Villancico vasco', 'El Mesías tantas veces prometido. Una de las melodías de Navidad más bonitas del País Vasco.', {}),
    ('hator', 'Hator, hator', XMAS, 'carol', 120, 'Villancico vasco', 'Ven, ven a casa, chico, a comer castañas asadas, a celebrar la Nochebuena con padre y madre.', {}),
    ('goiko-mendian', 'Goiko mendian', WORLD, 'jig', 126, 'Popular vasca', 'Allá arriba en el monte hay nieve. Alegre, con un salto que conviene preparar.', {}),
    ('pello-joxepe', 'Pello Joxepe', WORLD, 'reel', 104, 'Popular vasca', 'Pello Joxepe está en la taberna cuando le dicen que ha sido padre. Él no lo ve tan claro.', {}),
    ('taberna', 'Aita-semeak', WORLD, 'vals', 160, 'Popular vasca', 'El padre y los hijos están en la taberna; la madre y las hijas, jugando a las cartas.', {}),
    ('agur-jaunak', 'Agur, jaunak', WORLD, 'air', 92, 'Popular vasca', 'El saludo solemne del País Vasco. Se escucha de pie.', {}),
    ('maitia', 'Maitia, nun zira?', WORLD, 'air', 100, 'Canción de amor de Zuberoa', 'Amada, ¿dónde estás, que no te veo? Una conversación entre dos enamorados, toda en frases largas.', {}),
    ('mananitas', 'Las mañanitas', 'Fiesta', 'vals', 112, 'Popular mexicana', 'Estas son las mañanitas que cantaba el rey David. En México se despierta así a quien cumple años.', K),
    ('cucaracha', 'La cucaracha', 'Fiesta', 'vals', 156, 'Popular mexicana', 'Ya no puede caminar porque le faltan las dos patitas de atrás. Cuidado con las tres notas de entrada.', K),
    ('matilda', 'Waltzing Matilda', WORLD, 'reel', 116, 'Christina Macpherson, 1895', 'El himno que Australia no tiene oficialmente: un vagabundo, una charca y una oveja.', dict(by='Christina Macpherson')),
    ('wellerman', 'Wellerman', WORLD, 'reel', 176, 'Canción de balleneros', 'Pronto llegará el barco con azúcar, té y ron. Nació en Nueva Zelanda y dio la vuelta al mundo en 2021.', {}),
    ('santa-lucia', 'Santa Lucía', WORLD, 'vals', 126, 'Teodoro Cottrau, 1849', 'Un barquero invita a pasear por la bahía de Nápoles a la luz de la luna.', dict(by='Teodoro Cottrau', times=1)),
    ('arirang', 'Arirang', WORLD, 'air', 104, 'Popular coreana', 'La canción que comparten todos los coreanos. Solo usa cinco sonidos distintos.', {}),
    ('viento-primavera', 'El viento de primavera', WORLD, 'air', 84, 'Tavaszi szél vizet áraszt', 'El viento de primavera desborda los ríos, y cada pájaro busca pareja. De Hungría.', {}),
    ('varmland', 'Oh, Värmland', WORLD, 'air', 100, 'Ack Värmeland, du sköna', 'Una melodía sueca muy parecida a la del Moldava, de Smetana. También la tocó Miles Davis.', dict(times=1)),
    ('hevenu', 'Hevenu shalom aleichem', WORLD, 'reel', 132, 'Canción hebrea', 'Os traemos la paz. Sube un escalón en cada frase.', {}),
    ('bella-ciao', 'Bella ciao', WORLD, 'reel', 144, 'Popular italiana', 'Una mañana me desperté… Tres notas de carrerilla y a cantar.', {}),
    ('carmanola', 'La carmañola', WORLD, 'jig', 168, 'París, 1792', 'Se cantaba y se bailaba en corro durante la Revolución francesa.', {}),
    ('tambor-rey', 'El rey mandó tocar el tambor', WORLD, 'air', 108, 'Le roi a fait battre tambour', 'Una historia de reyes, celos y un ramo de flores envenenado. Francesa y muy triste.', {}),
    ('lobo', 'He visto al lobo', OLD, 'reel', 138, 'Ai vist lo lop · popular occitana', 'He visto bailar al lobo, al zorro y a la liebre. En modo menor, para flauta y tambor.', dict(by='Anónimo')),
    ('stella-splendens', 'Stella splendens', OLD, 'reel', 132, 'Llibre Vermell de Montserrat, siglo XIV', 'La bailaban en corro los peregrinos que velaban en Montserrat. Tiene más de seis siglos.', dict(by='Anónimo', times=1)),
    ('hombre-armado', 'El hombre armado', OLD, 'vals', 168, 'L’homme armé, siglo XV', 'Hay que temer al hombre armado. Decenas de compositores escribieron misas sobre esta canción.', dict(by='Anónimo')),
    ('granaderos', 'Los granaderos británicos', OLD, 'reel', 144, 'The British Grenadiers', 'Una marcha del siglo XVIII para pífano y tambor: la flauta está en su casa.', {}),
    ('chica-atras', 'La chica que dejé atrás', CELT, 'reel', 168, 'The Girl I Left Behind Me', 'La tocaban los pífanos cuando el regimiento se marchaba del pueblo.', {}),
    ('auld-lang-syne', 'Por los viejos tiempos', CELT, 'air', 72, 'Auld Lang Syne', 'La canción de despedida del año, con letra de Robert Burns. Las notas cortas van antes que las largas.', {}),
    ('lavanda', 'Lavanda azul', WORLD, 'vals', 126, 'Lavender Blue', 'Lavanda azul, lavanda verde: cuando yo sea rey, tú serás la reina. Inglesa, del siglo XVII.', K),
    ('rosa-silvestre', 'La rosa silvestre', WORLD, 'air', 88, 'Heidenröslein · 1829', 'Un muchacho vio una rosa en el brezal. Los versos son de Goethe.', dict(by='Heinrich Werner')),
    ('tengo-que-irme', 'Tengo que irme del pueblo', WORLD, 'reel', 120, 'Muss i denn · popular de Suabia', 'Y tú te quedas aquí, tesoro mío. Elvis la cantó a su manera como Wooden Heart.', {}),
    ('pensamientos', 'Los pensamientos son libres', WORLD, 'vals', 138, 'Die Gedanken sind frei', 'Nadie puede adivinarlos: pasan volando como sombras en la noche.', {}),
    ('llego-mayo', 'Ha llegado mayo', WORLD, 'vals', 126, 'Der Mai ist gekommen', 'Los árboles brotan; quien quiera, que se quede en casa. Canción de caminantes.', dict(by='Justus Wilhelm Lyra')),
    ('labrador', 'En marzo, el labrador', WORLD, 'vals', 144, 'Im Märzen der Bauer', 'El labrador engancha los caballos y prepara la tierra. Popular de Moravia.', K),
    ('tierra-hermosa', 'No hay tierra más hermosa', WORLD, 'air', 80, 'Kein schöner Land', 'Para el final del día, bajo los tilos, cuando se juntan los amigos.', {}),
    ('buena-luna', 'Luna, qué callada vas', WORLD, 'air', 84, 'Guter Mond, du gehst so stille', 'Alguien le cuenta sus penas a la luna, que pasa tranquila entre las nubes.', {}),
    ('si-fuera-pajaro', 'Si yo fuera un pajarito', WORLD, 'vals', 108, 'Wenn ich ein Vöglein wär', 'Y tuviera dos alas, volaría hasta ti.', K),
    ('anita', 'Anita de Tharau', WORLD, 'vals', 116, 'Ännchen von Tharau · 1827', 'Una declaración de amor para toda la vida.', dict(by='Friedrich Silcher')),
    ('santo-dios', 'Santo Dios, te alabamos', OLD, 'carol', 116, 'Großer Gott, wir loben dich · Viena, 1774', 'Un himno para tocar con el sonido más ancho que tengas.', dict(by='Anónimo')),
]


def midi(n): return 12 * (int(n[-1]) + 1) + STEP[n[0]] + n.count('#') - n[1:].count('b')


def read():
    """id -> (page, what folk.build needs)"""
    out = {}
    for block in SRC.read_text(encoding='utf-8').strip().split('\n\n'):
        pid, page, head, mel, ch = block.split('\n'); mt, key, *rest = head.split(); num, den = map(int, mt.split('/')); u = float(rest[-1]); bar = num * 4 / den
        q, d, notes = 0.0, 1.0, []
        for t in mel.split():
            if t == '|': assert abs((q - u) / bar - round((q - u) / bar)) < .001 or notes[-1][0] + notes[-1][1] > q - 1e-6, f'{pid}: a bar line out of place at {q}'; continue
            n, _, x = t.partition(':'); d = float(x) if x else d
            if n != 'R': notes.append([q, d, midi(n)])
            q += d
        bars = [b.split() for b in ch.split('|')]; assert len(bars) == -(-(q - u) // bar), f'{pid}: {len(bars)} bars of chords for {(q - u) / bar} of melody'
        out[pid] = page, (notes, [[u + i * bar + bar * j / len(b), c] for i, b in enumerate(bars) for j, c in enumerate(b)], u + len(bars) * bar, (num, den), (key, 'minor' in rest), u, 1)
    return out


def pieces():
    D = read(); L = []
    for pid, *row in LIST:
        page, data = D.pop(pid); lang, name = page.split(':', 1); L.append(folk.build((None, pid, *row), data, RIGHTS.format(name, LANG[lang])))
    assert not D, f'without a line in LIST: {", ".join(D)}'
    return L
