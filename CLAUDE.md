# BackingTrainer 2

App para practicar un instrumento solista (sobre todo flauta) leyendo la partitura mientras suena el acompañamiento. Textos de la app en español.
La versión nueva vive en `app/` (la app) y `tools/` (la fábrica de piezas). `src/`, `resources/` y el resto de la raíz son la versión antigua de Ionic: no se tocan.

## Abrir y probar
- `abrir-app.cmd`: compila y sirve por https en el ordenador y en la wifi. El cambio de velocidad y el micrófono solo funcionan con https o localhost.
- Node portátil: `export PATH=/e/BackingTrainer/.tools/node:$PATH`. En `app/`: `npm run dev | build | check | test`.
- Pruebas de extremo a extremo (Python con playwright y Chrome instalado; sirven `dist/` en el puerto 4173): `python tests/app_e2e.py [escenario]` (`PART=1/3` reparte `everything`) y `python tests/sync_e2e.py [join]`. `smooth` mide fotogramas: solo vale con el ordenador desocupado.
- El oído se mide con grabaciones simuladas: en `tools/`, `python -m bt.earcases DIR [pieza ...]`; en `app/`, `node tests/ear_bench.mjs DIR`. Lo que no puede empeorar es «right marked as mistake».

## Crear y revisar partituras
- Agente `creador-de-temas` (skill `crear-pieza`): una obra nueva de principio a fin. Agente `revisor-partituras` (skill `revisar-partitura`): la mira alguien que no la ha hecho.
- `python -m bt.check [id ...]` revisa lo que abre la app; todos los generadores lo pasan al terminar. `bt/tidy.py` corta silencios y notas para que se vea cada pulso y pone las alteraciones que faltan, sin cambiar lo que suena; `python -m bt.tidy` lo aplica a lo ya hecho sin grabar. `python -m bt.look <id> <carpeta>` lo dibuja en PNG. Un fallo nuevo se convierte en una regla y en un caso de `tools/tests/notation_test.py`.

## Añadir una pieza
1. En `tools/bt/pieces.py`, un `add(...)` con melodía, acordes, secciones y estilo (campos en `Piece`, `music.py`; estilos en `arrange.py`).
2. En `tools/`: `.venv/Scripts/python -m bt.build <id>` (con `PYTHONIOENCODING=utf-8`). Genera `app/public/content/<id>/` y `index.json`. Falla si lo que suena no coincide con la partitura o si una nota mantenida no se oye.
3. En `app/`: `npm run build`.
- `bt/folk.py`: melodías populares de la Nottingham Music Database (`scores/nottingham.abc`), una línea en `LIST` cada una; tonalidad, secciones y banda se deducen. `bt/lied.py`: canciones de OpenScore (CC0) con su piano original; `python -m bt.lied <carpeta de MusicXML> <id>` guarda lo necesario en `scores/songs`. `bt/world.py`: canciones de muchos países; melodía (de Wikipedia, CC BY-SA) y acordes en `scores/world.txt`, y una línea en `LIST`. Las tres se graban con `bt.build <id>`.
- Una pieza pesa 1-3 MB (su acompañamiento y una muestra de 22 segundos) y GitHub Pages admite 1 GB en total: van unos 530 MB. Los estudios y los dúos, que no llevan grabación, casi nada. Grabar todo otra vez también engorda el repositorio.
- Fuentes nuevas: licencia compatible y autores con los derechos vencidos en España (fallecidos antes de 1987, 80 años). Colección Essen, no: su licencia no deja.
- Tocar `arrange.py` o `render.py` da por caducadas todas las piezas de `bt.build`: sin ids, las graba todas otra vez.
- `bt/legacy.py` trae el catálogo de 2017 (rama `origin/compositions`): `python -m bt.legacy <carpeta> [id ...]`. Despliega las repeticiones en el orden en que suena el MIDI, corta por movimientos y acepta acompañamiento en mp3. El usuario también puede añadir sus MusicXML, con o sin audio, desde la propia app.
- `alone`: pieza para uno, sin acompañamiento (`backing.mp3` no existe). `duo`: dos flautas sin grabación (`score.musicxml` y `score2.musicxml`, `solo` y `second`): se elige voz y la app toca la otra.
- `bt/duos.py`: dúos y estudios copiados a mano de ediciones antiguas (`scores/abc/*.abc`, notación en `copied.py`): una línea en `LIST` cada uno y `python -m bt.duos [id ...]`. No pesan casi nada. `python -m bt.copied archivo.abc [lectura.mxl]` comprueba los compases y los compara con lo que leyó una máquina (Audiveris). Los espacios del texto separan las barras de las corcheas. `played` es lo que suena (adornos, picados, respiraciones); `solo`, lo que está escrito.
- `bt/ly.py`: pasa LilyPond sencillo (Mutopia y otros) a `scores/abc`; `part=N` coge un movimiento. `bt/sonatas.py`: sonatas barrocas con flauta y bajo originales y teclado nuestro: acordes en `scores/abc/*.chords` (los propone `python -m bt.continuo` y se corrigen a mano). El teclado que escribió un editor moderno tiene derechos aunque quien lo subió diga CC0: no se usa.
- La flauta no se graba: `audio/voice.ts` la toca en el momento con nueve notas reales (`assets/flute.mp3`, de `python -m bt.voice`) y la fuerza de cada nota, que `bt/voice.py` mide en la interpretación de la fábrica (cuarto número de cada nota de `solo`). Los dos archivos son el mismo instrumento: lo que cambie en uno, cambia en el otro.
- `tools/samples/` (sonidos y sfizz) y `app/public/content/` no están en git.

## Catálogo
Filtros con recuento en `core/filter.ts` (una faceta nueva es una entrada en `FACETS`) y orden en `core/catalog.ts`. El filtro a mano (`ui/Bar.vue`) es el del orden elegido (`BAR`), y lo marcado se conserva al cambiar de orden. El estilo de cada autor está en `core/eras.ts` (una prueba avisa si falta alguno). Retratos de compositores: `core/portraits.ts`, un archivo en `assets/people` (de dominio público; los recorta `tools/bt/bust.py`), y la portada los tiñe con los colores de la pieza. Un dibujo hecho para una pieza (grabado sin fondo, de Gemini) va delante del retrato: `python -m bt.scene imagen.png <id> [izquierda arriba lado]` lo deja en `assets/scenes`. Los movimientos de una obra (`obra-1`, «Obra · 1») salen en una sola ficha (`core/works.ts`, `Work.vue`) y se tocan seguidos (`route.suite`); su comentario, en `tools/texts/works.txt`. Los instrumentos (transporte y tesitura cómoda) están en `core/instruments.ts`: cada partitura sale en todos aquellos en los que cabe.

## Idiomas
Español si el navegador está en español; inglés para todos los demás; se puede elegir en Ajustes. El texto se escribe en español dentro de `t('…')` (`core/i18n.ts`) y su traducción es una línea en `core/en.ts`. Listas y datos siguen en español por dentro y se traducen al pintarlos. Título, subtítulo y comentario de cada pieza en inglés: una línea `id|título|subtítulo|comentario` en `tools/texts/en.txt` (`bt.build` avisa si falta). Lo vigilan `tests/i18n.test.ts` y los escenarios `english` y `panels`.

## Modo infantil
Tema claro (`.kids` en `style.css`), portadas con un personaje por canción (`core/friends.ts`, `ui/KidCover.vue`; dibujos de Fluent Emoji, MIT, en `assets/kids`) y notas de colores. Se cambia de un modo a otro con un botón y sin trabas (`childish`, en `state.ts`).

## Añadir un efecto
Un archivo en `app/src/fx/` que cumpla `Effect` (`types.ts`) y una línea en `index.ts`. `Director` pone el lienzo, reparte la calidad y lo quita si falla o va lento. El atril solo cuenta lo que pasa. Papeles, colores de las notas y cursores: `fx/looks.ts` (los papeles se dibujan en `tools/bt/paper.py`; la prueba `looks` exige que los colores se lean en todos).

## Publicar
`npm run build` y `python tools/publish.py [carpeta]`: deja la app en la rama local `gh-pages`, en su carpeta, sin tocar el resto ni subir nada. Las piezas con `private` (derechos de autor vigentes: Rosalina, Married Life, Água de beber, Misty) se quedan fuera; en casa sí están.

## Lo que no se ve en el código
- Se maneja con el dedo: todo control mide al menos 40 px y los gestos del atril (pellizcar, dos toques, mantener y arrastrar) están en `core/touch.ts`. Escenario `touch`.
- Las repeticiones van escritas seguidas (la partitura solo avanza) y donde empieza cada una dice «Rep. 1–19» (`continuo.laid`).
- El marco del cursor mide lo mismo en toda la línea: si siguiera a cada nota, temblaría.
- Un único reloj: el del audio. Cursor, metrónomo, bucles y efectos salen de `TimeMap` (`core/time.ts`). Nada lleva su propio temporizador.
- `signalsmith-stretch`: necesita `numberOfInputs: 1` (con 0 no suena nada) y solo admite una orden futura pendiente, y el audio se le da en un único bloque (en varios se queda mudo). Por eso cada estirador de `audio/engine.ts` tiene su cola de órdenes.
- En MIDI, soltar una nota apaga todas las de su altura, también la que acaba de empezar: `restrike` (`render.py`) suelta cada una antes de que se repita. Y sfizz se salta notas sin avisar si el disco va tarde: `play` repite la toma hasta que dos salgan idénticas.
- Los finales se apagan solos: `farewell` (`render.py`) deja sonar la última nota y la app no da la pieza por acabada hasta que calla (`tail`).
- La flauta guía viene apagada y no se prepara hasta que se pide: la música espera, se ve el porcentaje y sigue desde el mismo compás. Banda y flauta van por dos estiradores que reciben las mismas órdenes para los mismos instantes: `sync_e2e.py join` lo mide.
- Una pieza de cinco minutos ocupa 160 MB de audio ya descomprimido, y el cambio de velocidad necesita otro tanto: solo se prepara si hace falta, y todo se suelta al salir del atril.
- La partitura se dibuja en un worker, un SVG por sistema, cada uno en su capa. Juntarlos vuelve a dar tirones.
- El papel se desplaza con las notas; el lienzo de los efectos queda fijo entre ambos (`.glass`).
- Nada de `mask` en el cursor: la primera vez que se mueve para la pantalla un cuarto de segundo.
- El micrófono y lo que suena se graban con las mismas muestras (`tap.worklet.js`): así el retardo se mide solo y vale a cualquier velocidad. Se juzga al parar, en un worker (`audio/judge.ts`), y ante la duda no se marca nada.
- Todo debe seguir funcionando sin base de datos, sin caché y sin service worker (escenario `private`).
