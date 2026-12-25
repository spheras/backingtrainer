"""python -m bt.legacy <folder with the 2017 catalogue> [id ...]
Brings pieces of the first BackingTrainer (solo in MusicXML + accompaniment in MIDI) and plays them with the new instruments."""
import sys
from pathlib import Path
import mido, numpy as np
from . import render, score, build
from .music import Piece, Section as S

OLD = [
    dict(n='00001', id='mozart-andante', title='Andante en Do', subtitle='KV 315', composer='Wolfgang Amadeus Mozart', key='C', tracks={1: 'piano', 2: 'piano'}, palette=('#174a3a', '#7a9b57', '#ffe9b0'), ambience='petals',
         about='Escrito para flauta y orquesta hacia 1778. Aquí te acompaña el piano, con la obra entera.'),
    dict(n='00006', id='faure-sicilienne', title='Siciliana', subtitle='Op. 78', composer='Gabriel Fauré', key='g', tracks={1: 'piano', 2: 'piano'}, palette=('#12343b', '#2c7a7b', '#ffd9a0'), ambience='fireflies', beat=1.5,
         about='Una danza que se balancea, de la música para Pelléas et Mélisande. Imprescindible en el repertorio de flauta.'),
    dict(n='00007', id='massenet-meditation', title='Meditación de Thaïs', subtitle='Ópera Thaïs, 1894', composer='Jules Massenet', key='D', tracks={1: 'piano', 2: 'piano'}, palette=('#5b2a4a', '#c86b7a', '#ffe0b0'), ambience='petals',
         about='El solo de violín de la ópera, que las flautas adoptaron enseguida. Frases muy largas y agudos en piano.'),
    dict(n='00008', id='chopin-nocturno', title='Nocturno', subtitle='Op. 9 n.º 2', composer='Frédéric Chopin', key='E-', tracks={2: 'harp', 3: 'harp'}, palette=('#0b1f3a', '#4a5fa8', '#ffe3a3'), ambience='stars', beat=1.5,
         about='El nocturno más conocido de Chopin con el arpa en el papel del piano. Los adornos son tuyos: tómate tu tiempo.'),
    dict(n='00010', id='pequenos-cisnes', title='Danza de los pequeños cisnes', subtitle='El lago de los cisnes', composer='Piotr Ilich Chaikovski', key='g', tracks={1: 'pvln', 2: 'pvla'}, palette=('#2b2050', '#7a8fd4', '#ffe9f0'), ambience='bubbles',
         about='Cuatro bailarinas cogidas de las manos. Picado corto, igual y sin correr.'),
    dict(n='00012', id='lago-cisnes', title='El lago de los cisnes', subtitle='Escena, acto II', composer='Piotr Ilich Chaikovski', key='b', tracks={1: 'harp', 2: 'harp'}, palette=('#0b3350', '#3d7fa6', '#fff0c8'), ambience='snow',
         about='El tema del oboe que abre el acto de los cisnes, sobre los arpegios del arpa.'),
]


def track(m, k):
    a, on, out = 0, {}, []
    for e in m.tracks[k]:
        a += e.time
        if e.type == 'note_on' and e.velocity: on.setdefault(e.note, []).append(a)
        elif e.type in ('note_off', 'note_on') and on.get(e.note): s = on[e.note].pop(0); out.append([s / m.ticks_per_beat, max(.05, (a - s) / m.ticks_per_beat), e.note])
    return out


def one(folder, o):
    f = {x.suffix: x for x in Path(folder).iterdir() if x.name.startswith(f"[{o['n']}]")}; m = mido.MidiFile(f['.mid']); d = build.OUT / o['id']; d.mkdir(parents=True, exist_ok=True)
    (d / 'score.musicxml').write_bytes(f['.xml'].read_bytes()); solo, end, bars = score.verify(d / 'score.musicxml')
    solo = [[q, x, n] for q, x, n in solo if x > 0]                            # grace notes stay in the score
    parts = {}
    for k, i in o['tracks'].items(): parts.setdefault(i, []); parts[i] += track(m, k)
    mine = {(round(q, 1), n) for q, _, n in solo}; theirs = {(round(q, 1), n) for q, _, n in track(m, 0)}; same = len(mine & theirs) / len(theirs)
    assert same > .9, f"{o['id']}: score and MIDI agree only on {same:.0%} of the notes"
    sig = [(e.numerator, e.denominator) for t in m.tracks for e in t if e.type == 'time_signature'][-1]
    bpm = 60e6 / next(e.tempo for t in m.tracks for e in t if e.type == 'set_tempo'); bar = sig[0] * 4 / sig[1]; n = int(np.ceil(end / bar))
    secs = [S(4, 2)] + [S(8, [1, 2, 3, 2][i % 4]) for i in range(n // 8)]; left = n - sum(s.bars for s in secs)
    while left < 0: secs.pop(); left = n - sum(s.bars for s in secs)
    if left: secs.append(S(left, 1))
    p = Piece(id=o['id'], title=o['title'], composer=o['composer'], collection='Repertorio', bpm=bpm, meter=sig, key=o['key'], melody='', chords=' | '.join(['C'] * n), sections=secs, style='legacy', beat=o.get('beat', 1), rubato=0, ritard=2, subtitle=o['subtitle'])
    sec = render.clock(p); fl, acc, dry = render.perform(p, parts, sec, solo, p.id); err = render.onsets(dry, solo, sec); med = float(np.median(err)); assert abs(med) < 30, f'{p.id}: {med} ms'
    render.save(d / 'solo.mp3', fl); render.save(d / 'backing.mp3', acc)
    meta = dict(id=p.id, title=p.title, subtitle=p.subtitle, composer=p.composer, collection=p.collection, kids=False, bpm=round(bpm, 1), meter=list(sig), beat=p.beat, swing=False, key=p.key, bars=len(bars), duration=round(len(fl) / render.SR, 2),
                instrument='Flauta', palette=list(o['palette']), ambience=o['ambience'], fire=[], about=o['about'], rights='Obra en dominio público. Transcripción del catálogo de 2017: autoría por revisar antes de publicarla.', credits=build.CREDITS,
                parts=list({render.INST[k][6]: 0 for k in parts}), band=[[k, round(q, 3), round(x, 3), n] for k, v in parts.items() for q, x, n in v], recipe='legacy2')
    m = build.package(d, meta, solo, sec, end); print(f"{p.id:20} nivel {m['level']} ({m['points']}) {m['duration']:.0f}s coincide {same:.0%} flauta {med:+.0f} ms ({len(err)}/{len(solo)}) {'; '.join(m['reasons'])}", flush=True)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for o in OLD:
        if len(sys.argv) < 3 or o['id'] in sys.argv[2:]:
            try: one(sys.argv[1], o)
            except Exception as e: print('FAILED', o['id'], type(e).__name__, e, flush=True)
    build.index()
