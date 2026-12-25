# BackingTrainer 2

App para practicar un instrumento solista (sobre todo flauta) leyendo la partitura mientras suena el acompañamiento. Textos de la app en español.
La versión nueva vive en `app/` (la app) y `tools/` (la fábrica de piezas). `src/`, `resources/` y el resto de la raíz son la versión antigua de Ionic: no se tocan.

## Abrir y probar
- `abrir-app.cmd`: compila y sirve por https en el ordenador y en la wifi. El cambio de velocidad y el micrófono solo funcionan con https o localhost.
- Node portátil: `export PATH=/e/BackingTrainer/.tools/node:$PATH`. En `app/`: `npm run dev | build | check | test`.
- Pruebas de extremo a extremo (Python con playwright y Chrome instalado; sirven `dist/` en el puerto 4173): `python tests/app_e2e.py [escenario]` y `python tests/sync_e2e.py`. `smooth` mide fotogramas: solo vale con el ordenador desocupado.

## Añadir una pieza
1. En `tools/bt/pieces.py`, un `add(...)` con melodía, acordes, secciones y estilo (campos en `Piece`, `music.py`; estilos en `arrange.py`).
2. En `tools/`: `.venv/Scripts/python -m bt.build <id>` (con `PYTHONIOENCODING=utf-8`). Genera `app/public/content/<id>/` y `index.json`. Falla si lo que suena no coincide con la partitura.
3. En `app/`: `npm run build`.
- `bt/legacy.py` convierte piezas del catálogo antiguo. El usuario también puede añadir MusicXML + mp3 desde la propia app.
- `tools/samples/` (sonidos y sfizz) y `app/public/content/` no están en git.

## Lo que no se ve en el código
- Un único reloj: el del audio. Cursor, metrónomo, bucles y efectos salen de `TimeMap` (`core/time.ts`). Nada lleva su propio temporizador.
- `signalsmith-stretch`: necesita `numberOfInputs: 1` (con 0 no suena nada) y solo admite una orden futura pendiente. Por eso `audio/engine.ts` tiene su cola de órdenes.
- La partitura se dibuja en un worker, un SVG por sistema, cada uno en su capa. Juntarlos vuelve a dar tirones.
- El papel (`src/assets/paper.webp`, lo genera `python -m bt.paper`) se desplaza con las notas; el canvas de efectos queda fijo entre ambos (`.glass`). Sobre papel pinta tinta (`Stage.paper`); de noche, luz.
- Todo debe seguir funcionando sin base de datos, sin caché y sin service worker (escenario `private`).
