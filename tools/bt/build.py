"""python -m bt.build [id ...]   renders pieces into app/public/content. Without ids, those whose recipe has changed."""
import hashlib, json, sys, time, traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from . import render, score, level
from .arrange import arrange
from .music import line

OUT = render.ROOT.parent / 'app' / 'public' / 'content'
CREDITS = 'Sonidos: Salamander Grand Piano (Alexander Holm, CC BY 3.0) y VSCO 2 Community Edition (Versilian Studios, CC0).'


def quarters(sec, end, step):
    q = np.arange(0, end + 1e-6, step); return [round(float(x), 3) for x in q], [round(sec(x), 4) for x in q]


def package(d, meta, solo, sec, end, step=.25):
    q, t = quarters(sec, end, step); lvl, why, pts, rng = level.grade(solo, sec, meta['key'])
    meta = {**meta, 'level': meta.get('level') or lvl, 'reasons': why, 'points': pts, 'range': rng, 'keyName': score.keyname(meta['key']), 'end': end, 'map': {'q': q, 't': t},
            'solo': [[round(a, 4), round(b, 4), c] for a, b, c in solo], 'files': {'score': 'score.musicxml', 'solo': 'solo.mp3', **({} if meta.get('alone') else {'backing': 'backing.mp3'})}}
    (d / 'piece.json').write_text(json.dumps(meta, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    return meta


def recipe(p): 
    src = ''.join((Path(__file__).parent / f).read_text(encoding='utf-8') for f in ('arrange.py', 'render.py'))
    return hashlib.sha1((repr(p) + src).encode()).hexdigest()[:12]


def one(p):
    t0 = time.time(); d = OUT / p.id; d.mkdir(parents=True, exist_ok=True); solo = p.notes(); parts = p.band or arrange(p)
    score.write(p, d / 'score.musicxml'); _, end, bars = score.verify(d / 'score.musicxml', solo)
    assert abs(end - p.end) < 1e-6 and len(bars) == p.bars, f'{p.id}: the score lasts {end} quarters in {len(bars)} bars, the music {p.end} in {p.bars}'
    sec = render.clock(p); fl, acc, dry = render.perform(p, parts, sec, solo, p.id)
    err = render.onsets(dry, solo, sec); med = float(np.median(err)); p90 = np.percentile(np.abs(err - med), 90)
    assert len(err) >= min(6, len(solo) // 6) and abs(med) < 30, f'{p.id}: flute sounds {med:.0f} ms away from the score ({len(err)} notes measured)'
    render.save(d / 'solo.mp3', fl); render.save(d / 'backing.mp3', acc)
    band = {render.INST[k][6]: 0 for k in parts}
    meta = dict(id=p.id, title=p.title, subtitle=p.subtitle, composer=p.composer, collection=p.collection, kids=p.kids, level=p.level, bpm=p.bpm, meter=list(p.meter), beat=p.beat, swing=p.swing, key=p.key,
                bars=p.bars, duration=round(len(fl) / render.SR, 2), instrument='Flauta', palette=list(p.palette), ambience=p.ambience, fire=[b * p.bar for b in p.fire], about=p.about, rights=p.rights, credits=CREDITS,
                parts=list(band), band=[[k, round(q, 3), round(x, 3), n] for k, v in parts.items() for q, x, n in v], recipe=recipe(p))
    m = package(d, meta, solo, sec, p.end)
    return f"{p.id:20} nivel {m['level']} ({m['points']}) {m['duration']:.0f}s  flauta {med:+.0f}±{p90:.0f} ms ({len(err)}/{len(solo)})  {sum(f.stat().st_size for f in d.iterdir()) / 1e6:.1f} MB  {time.time() - t0:.0f}s  {'; '.join(m['reasons'])}"


def index():
    order = ['Primeros pasos', 'Fiesta', 'Calentar', 'Canciones del mundo', 'Irlanda y Escocia', 'Bailes', 'Navidad', 'Jazz y swing', 'Grandes melodías', 'Canciones de concierto', 'Música antigua', 'Repertorio']
    L = []
    for f in OUT.glob('*/piece.json'):
        m = json.loads(f.read_text(encoding='utf-8')); s = m['solo']; k = max(1, len(s) // 28)
        L.append({x: m[x] for x in ('id', 'title', 'subtitle', 'composer', 'collection', 'kids', 'level', 'duration', 'bpm', 'keyName', 'palette', 'ambience', 'instrument', 'range')} | {'contour': [n[2] for n in s[::k]][:32], 'size': sum(x.stat().st_size for x in f.parent.iterdir()), 'rev': m['recipe']} | ({'alone': True} if m.get('alone') else {}))
    L.sort(key=lambda m: (order.index(m['collection']) if m['collection'] in order else 99, m['level'], m['title']))
    (OUT / 'index.json').write_text(json.dumps({'version': 1, 'pieces': L}, ensure_ascii=False, indent=1), encoding='utf-8'); print(len(L), 'pieces in the index')


def main(ids):
    from . import folk, lied, pieces, world; ALL = pieces.ALL + folk.pieces() + world.pieces() + lied.pieces(ids); assert len({p.id for p in ALL}) == len(ALL)
    def stale(p):
        f = OUT / p.id / 'piece.json'; return not f.exists() or json.loads(f.read_text(encoding='utf-8')).get('recipe') != recipe(p)
    todo = [p for p in ALL if (p.id in ids if ids else stale(p))]; bad = 0
    render.attacks(list(render.INST))
    with ProcessPoolExecutor(3) as ex:
        for p, f in [(p, ex.submit(one, p)) for p in todo]:
            try: print(f.result(), flush=True)
            except Exception as e: bad += 1; print('FAILED', p.id, type(e).__name__, e, flush=True)
    index(); return bad


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main(sys.argv[1:]))
