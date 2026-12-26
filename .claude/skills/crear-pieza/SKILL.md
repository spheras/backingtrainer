---
name: crear-pieza
description: Añade una obra nueva al catálogo de BackingTrainer, de la idea a la pieza terminada y revisada (elección, derechos, partitura, acompañamiento, textos, comprobación). Usar cuando se pidan temas nuevos, una obra concreta, estudios, dúos, o completar una que está recortada.
argument-hint: "[obra, autor o tipo de pieza]"
---

# Crear una pieza

El detalle de cada módulo está en `CLAUDE.md`. Aquí está el orden y lo que ha costado aprender. Todo se ejecuta en `tools/` con `.venv/Scripts/python` y `PYTHONIOENCODING=utf-8`.

## 1. ¿Merece estar?

- Un profesor la pondría, o da gusto tocarla. Flauta travesera; nivel medio (3–4) primero.
- **Entera**: la obra o el movimiento completo, con todas sus estrofas y repeticiones. Nunca «la parte famosa».
- Dos minutos es lo normal, pero no se descarta por corta si es así de corta.
- No está ya: buscar el título y el autor en `app/public/content/index.json`.
- Ante la duda, no. El catálogo no se llena.

## 2. ¿Se puede?

Leer [fuentes.md](fuentes.md) antes de descargar nada. Sin fuente clara y licencia compatible, no hay pieza. La fuente y su licencia se escriben en `rights`.

## 3. Elegir el camino

| Lo que hay | Camino | Orden |
|---|---|---|
| Melodía popular | `bt/folk.py` (Nottingham) o `scores/world.txt` + `bt/world.py` | `bt.build <id>` |
| Canción con piano original | `bt/lied.py` (OpenScore) | `bt.lied <carpeta> <id>` y `bt.build <id>` |
| Estudio, obra para flauta sola o dúo | `scores/abc/*.abc` + `bt/duos.py` | `bt.copied`, `bt.duos <id>` |
| Sonata con bajo | `scores/abc/*.abc` y `*.chords` + `bt/sonatas.py` | `bt.continuo`, `bt.sonatas <id>` |
| LilyPond | `bt/ly.py` a ABC, y uno de los dos anteriores | |
| Arreglo propio | `bt/pieces.py`: `add(...)` | `bt.build <id>` |

Copiar una entrada parecida del mismo archivo y cambiarla. No inventar notas ni «recordar» una melodía: se copian de la fuente. La armonía de un arreglo propio sí es nuestra; se comprueba con la melodía nota por nota en los tiempos fuertes.

Una copia a mano se compara siempre con la lectura de una máquina (Audiveris, en `.tools/audiveris`), porque cada una se equivoca en sitios distintos.

## 4. Lo que hay que escribir

- Título en español y subtítulo con el original, el opus o el catálogo.
- Comentario de una o dos frases: algo cierto sobre la obra y, si se puede, qué cuidar al tocarla. Sin adjetivos de relleno.
- Inglés: una línea en `tools/texts/en.txt`. Si la obra tiene varios movimientos (`obra-1`, «Obra · 1»…), otra en `tools/texts/works.txt`.
- Autor nuevo: su estilo en `app/src/core/eras.ts` y, si hay un retrato de dominio público, en `app/src/core/portraits.ts`.
- Colores y ambiente que evoquen la pieza, distintos de los de sus vecinas.
- Pulso (`beat`): 1.5 en 6/8, 9/8 y 12/8; 2 en 2/2 y 3/2.

## 5. Construir y revisar

1. Construir con sus ids. **Nunca `bt.build` sin ids**, ni tocar `arrange.py` o `render.py` de paso: da por caducado todo el catálogo. Una pieza tarda de medio minuto a varios; si es larga, en segundo plano y sin límite de tiempo.
2. El validador pasa solo al terminar. Ningún ERROR y ningún WARNING sin explicar.
3. Revisión de alguien que no la haya hecho: el agente `revisor-partituras`. Si no se puede lanzar, seguir el skill `revisar-partitura` y decirlo.
4. En `app/`: `npm run test`, `npm run build` y, con `dist/` servido, `python tests/app_e2e.py catalogue`.

## 6. Entregar

Decir qué se ha añadido, de dónde sale, el nivel, la duración, cuánto ocupa y qué queda dudoso. Dar una muestra corta para que el usuario la oiga: su oído decide. No publicar, no subir nada y no borrar otras piezas si no lo ha pedido.
