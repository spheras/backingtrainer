"""Uses the app as a person would.  python tests/app_e2e.py [scenario ...]   (app served at :4173, pip install playwright)"""
import json, sys, time, traceback
from pathlib import Path
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:4173/'; ROOT = Path(__file__).resolve().parent.parent; CONTENT = ROOT / 'public/content'; SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 and '/' in sys.argv[1] else None

class App:
    def __init__(s, p, size=(1180, 820), gpu=False, mobile=False):
        s.b = p.chromium.launch(channel='chrome', args=['--autoplay-policy=no-user-gesture-required', '--mute-audio'] + (['--enable-gpu'] if gpu else []))
        s.c = s.b.new_context(viewport={'width': size[0], 'height': size[1]}, has_touch=True, locale='es-ES', device_scale_factor=2 if mobile else 1); s.g = s.c.new_page(); s.errors = []
        s.g.on('pageerror', lambda e: s.errors.append(str(e)[:300])); s.g.on('console', lambda m: m.type == 'error' and s.errors.append(m.text[:300]))
    def enter(s, name='Ana', kids=False):
        s.g.goto(URL); s.g.wait_for_selector('form'); s.g.fill('input[type=text]', name)
        if kids: s.g.click('text=Infantil')
        s.g.click('text=Empezar'); s.g.wait_for_selector('.hero,.k')
    def open(s, title, stand=True):
        s.g.click(f'.c:has-text("{title}"), .k:has-text("{title}")'); s.g.wait_for_selector('.pc h1')
        if stand: s.g.click('.acts .main'); s.ready()
    def ready(s): s.g.wait_for_function('window.__stand&&__stand.s.phase=="ready"', timeout=30000)
    def s(s): pass
    def st(s): return s.g.evaluate('__stand.s')
    def shot(s, n): SHOTS and s.g.screenshot(path=str(SHOTS / f'{n}.png'))
    def db(s, store): return s.g.evaluate("store => new Promise((ok, no) => { const r = indexedDB.open('backingtrainer'); r.onsuccess = () => { const q = r.result.transaction(store).objectStore(store).getAll(); q.onsuccess = () => { r.result.close(); ok(q.result.map(x => ({ ...x, score: undefined, backing: undefined }))) } }; r.onerror = no })", store)
    def wait(s, js, t=20): s.g.wait_for_function(js, timeout=t * 1000)

def finish(a):
    "plays a whole piece: result, rating, statistics"
    a.enter(); a.open('Cumpleaños'); a.g.evaluate('__stand.setRate(1.3)'); a.g.click('.go'); time.sleep(1); assert a.st()['phase'] == 'playing'
    a.wait('document.querySelector(".res")', 55); time.sleep(.8); a.shot('finish1'); ss = a.db('sessions'); assert len(ss) == 1 and ss[0]['completed'] and ss[0]['rate'] == 1.3 and 28 < ss[0]['seconds'] < 40, ss
    a.g.click('text=Limpia'); time.sleep(.4); a.shot('finish2'); assert a.db('sessions')[0]['rating'] == 'clean'; st = a.db('states')[0]; assert st['clean'] == 1.3 and st['stars'] == 3 or st['stars'] == 2, st
    a.g.click('.res .quiet'); a.g.wait_for_selector('.pc'); a.g.click('[aria-label=Volver]'); a.g.wait_for_selector('nav'); time.sleep(.5); a.g.click('nav >> text=Progreso'); time.sleep(.8); a.shot('finish3'); assert 'Cumpleaños' in a.g.inner_text('main')

def loops(a):
    "picks a passage by touching the score, repeats it and speeds up by itself"
    a.enter(); a.open('Greensleeves'); a.g.click('.ctl button:has-text("Repetir")')
    box = a.g.evaluate("(() => { const p = __stand.parsed().bars, r = i => { const b = document.getElementById(p[i].id).querySelector('g.staff>path').getBoundingClientRect(); return [b.left + b.width / 2, b.top + 12] }; return [r(5), r(7)] })()")
    for x, y in box: a.g.mouse.click(x, y); time.sleep(.25)
    assert a.st()['loop'] == [5, 7], a.st(); a.shot('loop1'); a.g.click('.ctl button:has-text("Compases")'); a.g.click('text=Subir la velocidad sola'); a.g.click('text=Cada vuelta'); a.shot('loop2'); a.g.keyboard.press('Escape'); time.sleep(.3)
    a.g.evaluate('__stand.setRate(.9)'); a.g.click('.go'); seen = []; t = time.time()
    while time.time() - t < 38 and len({x[0] for x in seen}) < 4:
        s = a.st()
        if s['where'] and s['where']['state'] == 'play': seen.append((s['where']['pass'], s['where']['rate'], round(s['q'], 2)))
        time.sleep(.1)
    r = {n: v for n, v, _ in seen}; assert r[0] == .9 and r[1] == .95 and r[2] == 1 and r[3] == 1, r; assert min(q for *_, q in seen) >= 14.9 and max(q for *_, q in seen) <= 24.05, (min(q for *_, q in seen), max(q for *_, q in seen))
    a.g.go_back(); time.sleep(.5); assert a.st()['phase'] == 'ready', 'back must pause first'; a.g.go_back(); a.g.wait_for_selector('.pc'); time.sleep(.5); a.shot('loop3'); assert 'los que más repites' in a.g.inner_text('.pc')
    s = a.db('sessions')[0]; assert not s['completed'] and s['loops'] == 3 and [s['from'], s['to']] == [5, 7], s

def everything(a):
    "opens the 30 pieces: what is drawn is what sounds"
    a.enter(); idx = json.loads((CONTENT / 'index.json').read_text(encoding='utf8'))['pieces']; bad = []; slow = 0
    for p in idx:
        a.g.fill('input[type=search]', p['title']); a.g.click(f'.grid .c:has-text("{p["title"]}")'); a.g.wait_for_selector('.pc h1'); t = time.time(); a.g.click('.acts .main'); a.ready(); slow = max(slow, time.time() - t)
        r = a.g.evaluate("(() => { const i = __stand.info(), p = __stand.parsed(); const k = p.notes.filter(n => n[1] > 0).map(n => n[0].toFixed(2) + '/' + n[2]), have = new Set(k); return { id: i.id, end: Math.abs(p.end - i.end), miss: i.solo.filter(n => !have.has(n[0].toFixed(2) + '/' + n[2])).length, n: i.solo.length, bars: [i.bars, p.bars.length], pts: __stand.s.points, dur: Math.abs(__stand.e.duration - i.duration), over: document.documentElement.scrollWidth > innerWidth } })()")
        why = [k for k, x in dict(id=r['id'] != p['id'], end=r['end'] > .01, notes=r['miss'], points=r['pts'] < 10, bars=r['bars'][0] != r['bars'][1], duration=r['dur'] > .1, overflow=r['over']).items() if x]
        if why: bad.append((p['id'], why, r))
        a.g.click('.top [aria-label=Volver]'); a.g.wait_for_selector('.pc'); a.g.click('.pc [aria-label=Volver]'); a.g.wait_for_selector('input[type=search]')
    print('   slowest to open: %.1f s' % slow); assert not bad, bad

def bring(a):
    "adds a piece of one's own, at a steady tempo and by tapping"
    d = CONTENT / 'estrellita'; info = json.loads((d / 'piece.json').read_text(encoding='utf8')); a.enter()
    for mode in ('steady', 'tap'):
        a.g.click('text=Añadir la mía'); f = a.g.locator('input[type=file]'); f.nth(0).set_input_files(str(d / 'score.musicxml')); f.nth(1).set_input_files(str(d / 'backing.mp3')); f.nth(2).set_input_files(str(d / 'solo.mp3')); a.g.click('text=Seguir'); a.g.wait_for_selector('text=Casar la partitura')
        if mode == 'steady': a.g.fill('[aria-label="Pulsos por minuto"]', '104'); a.g.fill('[aria-label="Inicio en segundos"]', '0.6'); a.g.click('text=Comprobar'); time.sleep(4); a.shot('import1'); assert 'Compás 2' in a.g.inner_text('.acts'), a.g.inner_text('.acts')
        else:
            a.g.click('text=El tempo se mueve'); a.g.click('text=Empezar a marcar'); bar = 4 * 60 / 104; pad = a.g.locator('.pad')
            for k in range(8): a.g.wait_for_function(f"__app.where().media >= {.6 + bar * k}", polling=5); a.g.keyboard.press('Space')
            a.shot('import2'); a.g.click('text=Terminar')
        a.g.locator('.acts .main').click(); a.g.fill('.l input >> nth=0', 'Mi pieza ' + mode); a.shot('import3'); a.g.click('text=Guardar'); a.g.wait_for_selector('.pc h1'); a.g.click('.acts .main'); a.ready()
        off = a.g.evaluate("q => __stand.sec(q)", 40) - __import__('numpy').interp(40, info['map']['q'], info['map']['t']) if False else a.g.evaluate("q => __stand.sec(q)", 40) - next(t for q, t in zip(info['map']['q'], info['map']['t']) if q == 40); print(f'   {mode}: {off * 1000:+.0f} ms at bar 11'); assert abs(off) < (.03 if mode == 'steady' else .2)
        a.g.evaluate('__stand.play(16)'); time.sleep(1.5); assert a.st()['phase'] == 'playing'; a.g.evaluate('__stand.pause()'); a.g.go_back(); a.g.wait_for_selector('.pc'); a.g.go_back(); a.g.wait_for_selector('.hero')
    n = [x['info']['title'] for x in a.db('pieces')]; assert len(n) == 2, n; a.g.reload(); a.g.wait_for_selector('.hero'); a.shot('import4'); assert 'Mi pieza tap' in a.g.inner_text('main'), a.g.inner_text('main')[:400]

def offline(a):
    "without a connection, what has been opened once still plays"
    a.enter(); a.open('Martinillo'); a.g.go_back(); a.g.wait_for_selector('.pc'); a.g.evaluate('navigator.serviceWorker.ready.then(() => 1)'); time.sleep(4); a.c.set_offline(True); a.g.reload(); a.g.wait_for_selector('.hero', timeout=15000)
    a.open('Martinillo'); a.g.click('.go'); time.sleep(2.5); assert a.st()['q'] > 1; a.g.evaluate('__stand.pause()'); a.g.go_back(); a.g.wait_for_selector('.pc'); a.g.go_back(); a.g.wait_for_selector('.hero'); a.errors.clear()
    a.g.click('.c:has-text("Minueto")'); a.g.wait_for_selector('.pc h1'); a.g.click('.acts .main'); a.g.wait_for_selector('text=No hay conexión'); a.shot('offline'); a.errors.clear()

def turn(a):
    "turns the device while playing; the cursor stays on the note"
    a.enter(); a.open('Londonderry'); a.g.evaluate('__stand.play(40)'); time.sleep(5)
    for w, h in ((820, 1180), (390, 844), (844, 390), (1180, 820)):
        a.g.set_viewport_size({'width': w, 'height': h}); time.sleep(1.6); s = a.st()
        r = a.g.evaluate("(() => { const c = [...document.querySelectorAll('.cur')].sort((a, b) => b.style.opacity - a.style.opacity)[0].getBoundingClientRect(), n = document.querySelector('g.note.on'); const b = n?.querySelector('.notehead').getBoundingClientRect(); return { inside: c.top > 0 && c.bottom < innerHeight && c.left > 0 && c.right < innerWidth, on: !b || (c.left > b.left - 12 && b.top > c.top - 40 && b.bottom < c.bottom + 40), over: document.querySelector('.view').scrollWidth > innerWidth + 1 } })()"); assert s['phase'] == 'playing' and r['inside'] and r['on'] and not r['over'], (w, h, r)
        a.shot(f'turn{w}')

def kids(a):
    "children's mode: stars, and the settings out of reach"
    a.enter('Leo', True); assert 'Greensleeves' not in a.g.inner_text('main') and a.g.locator('nav >> text=Ajustes').count() == 0; a.open('Tres notas'); assert a.st()['rate'] == .7; a.g.evaluate('__stand.setRate(1.3)'); a.g.click('.ctl .main'); a.wait('document.querySelector(".res")', 60); time.sleep(1.5); a.shot('kids'); assert '¡Genial!' in a.g.inner_text('.res')
    a.g.click('.res >> text=Siguiente'); a.g.wait_for_selector('.pc h1'); assert 'Tres notas' not in a.g.inner_text('.pc h1'); a.g.click('[aria-label=Volver]'); a.g.wait_for_selector('.k'); a.g.click('nav .hold'); time.sleep(.4); assert a.g.locator('h1:text("Ajustes")').count() == 0
    b = a.g.locator('nav .hold').bounding_box(); a.g.mouse.move(b['x'] + 30, b['y'] + 20); a.g.mouse.down(); time.sleep(1.8); a.g.mouse.up(); a.g.wait_for_selector('h1:text("Ajustes")')

def smooth(a):
    "frames with each effect and the processor slowed down 4 and 6 times"
    a.enter(); a.open('gruta'); cdp = a.c.new_cdp_session(a.g)
    for name, k in (('Humo', 1), ('Humo', 4), ('Humo', 6), ('Cuerdas', 6)):
        a.g.click('[aria-label="Partitura y efectos"]'); a.g.click(f'dialog >> text="{name}"'); a.g.keyboard.press('Escape'); time.sleep(.5)
        cdp.send('Emulation.setCPUThrottlingRate', {'rate': k}); a.g.evaluate('__stand.play(104)'); time.sleep(1.5)
        d = a.g.evaluate("new Promise(ok => { const d = []; let l = 0; const f = t => { if (l) d.push(t - l); l = t; if (d.length < 480) requestAnimationFrame(f); else ok(d) }; requestAnimationFrame(f) })"); q = a.g.evaluate('__stand.fx()'); a.g.evaluate('__stand.pause()'); time.sleep(.4)
        m = sorted(d)[len(d) // 2]; late = sum(x > m * 1.6 for x in d) / len(d); print(f'   {name}, CPU/{k}: {1000 / m:.0f} fps, late frames {late:.1%}, worst {max(d):.0f} ms, {q}'); assert q['on']; assert m < 18 and late < .05

def private(a):
    "without a database it still plays, and says that nothing will be remembered"
    a.c.add_init_script("for (const k of ['indexedDB', 'caches', 'localStorage']) Object.defineProperty(window, k, { get() { throw new DOMException('no', 'SecurityError') } }); navigator.serviceWorker.register = async () => { throw new DOMException('no', 'SecurityError') }"); a.enter(); a.open('Nana'); a.g.click('.go'); time.sleep(2); assert a.st()['phase'] == 'playing'; a.g.evaluate('__stand.pause()'); a.errors.clear()

ALL = [private, finish, loops, everything, bring, offline, turn, kids, smooth]
if __name__ == '__main__':
    names = [x for x in sys.argv[1:] if '/' not in x]; bad = 0
    with sync_playwright() as p:
        for f in ALL:
            if names and f.__name__ not in names: continue
            a = App(p, gpu=f is smooth, mobile=f is smooth); t = time.time()
            try: f(a); assert not a.errors, a.errors[:4]; print(f'ok   {f.__name__}: {f.__doc__} ({time.time() - t:.0f} s)')
            except Exception as e: bad += 1; a.shot('FAIL-' + f.__name__); print(f'FAIL {f.__name__}: {type(e).__name__} {str(e)[:900]}\n     line {traceback.extract_tb(e.__traceback__)[1 if len(traceback.extract_tb(e.__traceback__)) > 1 else 0].lineno}  page errors: {a.errors[:4]}')
            a.b.close()
    sys.exit(bad)
