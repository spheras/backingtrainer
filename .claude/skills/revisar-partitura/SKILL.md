---
name: revisar-partitura
description: Revisa una o varias piezas de BackingTrainer (o todo el catálogo) como lo harían un grabador de partituras y un profesor de flauta. Usar después de crear, copiar o cambiar una pieza, después de tocar cualquier generador de `tools/bt`, y cuando alguien diga que algo se lee raro.
argument-hint: "[id ...] (sin ids, todo el catálogo)"
---

# Revisar partituras

Se revisa lo que abre la app (`app/public/content/<id>/`), no la receta. Todo se ejecuta en `tools/` con `.venv/Scripts/python` y `PYTHONIOENCODING=utf-8`.

## 1. El validador

`python -m bt.check [id ...] [--quick] [--all]` (`--quick` no abre el audio; `--all` enseña también las observaciones).

- **ERROR**: está mal. Se arregla o no se publica.
- **WARNING**: se arregla, o se anota en `EXCUSED` (`bt/check.py`) con el motivo.
- **REMARK**: se valora. Una pieza de una edición antigua puede tenerlas todas y estar perfecta.

| Regla | Qué hacer |
|---|---|
| `rest-hides-beat`, `note-hides-beat`, `unbeamed`, `accidental`, `said-twice`, `tuplet-hidden` | `python -m bt.tidy <id>`; no hay que grabar otra vez. Si vuelve a salir en piezas nuevas, el generador no está llamando a `tidy` |
| `bar-length`, `length`, `tie`, `beam`, `tuplet` | La fuente está mal copiada: comparar ese compás con el original |
| `sound`, `size` | Partitura y ficha no son la misma versión: volver a construir la pieza |
| `key`, `meter`, `beat` | Corregir la tonalidad, el compás o el pulso en la receta |
| `audio`, `ending-cut` | Volver a grabar con `bt.build <id>` |
| `card`, `english`, `files` | Falta un texto (`tools/texts/en.txt`) o un archivo |
| `range`, `too-fast` | Cambiar de tonalidad, de octava o de velocidad. En una obra original no se toca una nota: se descarta o se avisa |
| `bare` | Sin ligaduras ni matices. El validador no sabe si la fuente los tiene: mirarla. Si los tiene, hay que traerlos; si no, decirlo |
| `breath` | Más de 14 segundos sin sitio para respirar: buscar el final de frase y proponer dónde |
| `short`, `ending` | Comprobar con la fuente que la obra está entera |

## 2. Mirarla

`python -m bt.look <id> <carpeta temporal> [compás inicial] [compás final] [--second]` y abrir los PNG con Read. El dibujo es para revisar: el nombre «Flauta» y el número en cada compás los pone él, no la app. El compás de anacrusa es el 0. El validador no ve lo que estorba. Mirar al menos el principio, un paso difícil, un cambio de compás o de armadura y el final:

- ¿Se ve dónde empieza cada pulso sin contar con el dedo?
- ¿Hay notas, matices o textos encima unos de otros? ¿Alguna palabra que no debería estar?
- ¿La ortografía es la de la tonalidad (Fa♯ y no Sol♭ en Re mayor)?
- ¿Las ligaduras y los picados están donde un flautista los necesita?
- En estudios, dúos y sonatas, ¿cada repetición dice «Rep. a–b» con los números que se ven? (Lo pone `continuo.laid`; las demás piezas aún no lo llevan y no es un fallo de la pieza.)

## 3. Compararla con la fuente

Contar compases, repeticiones, estrofas y movimientos. Si falta algo, la pieza no está entera: en este catálogo no se recorta nada. Comparar también, nota a nota, algún compás difícil, los adornos, las ligaduras y los cambios de armadura: ahí es donde una fuente bien leída por una máquina sale mal.

Dónde están las fuentes: `.tools/scans` (ediciones escaneadas), `.tools/mutopia` y `.tools/lluritu` (LilyPond), `scores/abc`, `scores/nottingham.abc`, `scores/world.txt`. Las canciones de OpenScore se descargan por su número (el de `rights`) en MusicXML: `scores/songs/*.json` es un extracto que ya ha perdido adornos, ligaduras y cambios de armadura, y no vale para comparar. Si la fuente no está a mano, decirlo.

En una copia a mano, `python -m bt.copied archivo.abc [lectura.mxl]`.

## 4. Oído de profesor

- El nivel que dice la ficha, ¿es el que diría un profesor? (`bt/level.py` lo calcula; `level=` lo corrige.)
- La velocidad, ¿es la de tocarla de verdad?
- ¿Es idiomática en la flauta? ¿Se la pondrías a un alumno, o la tocarías por gusto?
- El comentario, ¿dice algo útil y cierto?

## 5. Informe

Una línea por pieza: **apta**, **apta con observaciones** o **no apta**. Debajo, solo lo que hay que cambiar: compás, qué pasa y cómo se arregla. Decir siempre qué se ha mirado y qué no: nadie ha oído la pieza hasta que la oye el usuario.

## Si se encuentra un fallo que el validador no vio

Esto lo hace quien lleva el trabajo, no el agente revisor, que solo informa.

Añadir la regla a `bt/check.py` y un caso a `tools/tests/notation_test.py` que la provoque a propósito; arreglarlo en `bt/tidy.py` o en el generador, y pasar `bt.check` a todo el catálogo. Un fallo visto una vez no puede volver.
