"""Plays a track of clicks through the real audio engine and measures, on the real audio output, whether each click sounds when the cursor thinks it does.
Needs the app served (npx vite preview --port 4173) and:  pip install playwright"""

import base64
import io
import math
import os
import struct
import sys
import wave

from playwright.sync_api import sync_playwright

SR = 44100


def clicks():
    n = SR * 30
    x = [0.0] * n
    for k in range(1, 58):
        for i in range(700):
            x[k * SR // 2 + i] = (
                math.sin(i * 2 * math.pi * 1800 / SR) * math.exp(-i / 90) * 0.8
            )
    b = io.BytesIO()
    w = wave.open(b, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(struct.pack(f"<{n}h", *(int(v * 32767) for v in x)))
    w.close()
    return b.getvalue()


JS = """async ([wav, rate, secs]) => { const e = __stand.e; await e.load(Uint8Array.from(atob(__wav), c => c.charCodeAt(0)).buffer, null); const c = e.ctx; await e.unlock();
 const code = 'registerProcessor("rec", class extends AudioWorkletProcessor { process(i) { const x = i[0][0]; if (x) this.port.postMessage([currentTime, x.slice()]); return true } })';
 if (!window.__rec) { await c.audioWorklet.addModule(URL.createObjectURL(new Blob([code], { type: 'text/javascript' }))); window.__rec = 1 }
 const r = new AudioWorkletNode(c, 'rec'), got = []; r.port.onmessage = m => got.push(m.data); e.volume('band', .9); e.bandGain.connect(r); r.connect(c.destination);
 const from = 3.25; await e.start(n => n ? null : { from, to: 29, rate, count: [0, .4], accents: 2, countLength: .8, tail: .1, clicks: [] }, rate !== 1);
 const p = e.passes[0].play; await new Promise(z => setTimeout(z, secs * 1000)); e.stop(); e.bandGain.disconnect(r); r.disconnect();
 const env = []; for (const [t, x] of got) for (let i = 0; i < x.length; i += 16) { let m = 0; for (let k = i; k < i + 16; k++) m = Math.max(m, Math.abs(x[k])); env.push([t + i / c.sampleRate, m]) }
 const out = []; for (let k = 7; k < 58; k++) { const want = p + (k * .5 - from) / rate; const w = env.filter(v => v[0] > want - .12 && v[0] < want + .12); if (w.length < 400) continue; const top = Math.max(...w.map(v => v[1])); if (top < .02) { out.push(null); continue } out.push((w.find(v => v[1] > top * .5)[0] - want) * 1000) }
 return out }"""
LOOP = (
    JS.replace("[wav, rate, secs]", "[wav, rates, gap]")
    .replace(
        "await e.start(n => n ? null : { from, to: 29, rate, count: [0, .4], accents: 2, countLength: .8, tail: .1, clicks: [] }, rate !== 1);",
        "const all = []; const add = e.add.bind(e); e.add = at => { add(at); const x = e.passes.at(-1); if (!all.includes(x)) all.push(x) }; await e.start(n => n >= rates.length ? null : { from, to: 5.4, rate: rates[n], count: gap ? [0, gap / 2] : [], accents: 2, countLength: gap, tail: .3, clicks: [] }, true);",
    )
    .replace(
        "const p = e.passes[0].play; await new Promise(z => setTimeout(z, secs * 1000)); e.stop();",
        "await new Promise(z => setTimeout(z, 1000 * (1 + rates.reduce((a, r) => a + gap + 2.15 / r, 0)))); e.stop(); delete e.add;",
    )
)
LOOP = (
    LOOP[: LOOP.index("const out = []")]
    + "return all.map(x => [7, 8, 9, 10].map(k => { const want = x.play + (k * .5 - from) / x.rate, w = env.filter(v => v[0] > want - .12 && v[0] < want + .12), top = Math.max(...w.map(v => v[1])); return top < .02 ? null : (w.find(v => v[1] > top * .5)[0] - want) * 1000 })) }"
)
join = "join" in sys.argv
rates = [float(x) for x in sys.argv[1:] if x != "join"] or [
    1,
    0.7,
    0.5,
    1.2,
]  # join: only the solo that joins later
with sync_playwright() as p:
    b = p.chromium.launch(
        channel="chrome",
        args=["--autoplay-policy=no-user-gesture-required", "--mute-audio"],
    )
    g = b.new_page(locale="es-ES")
    g.goto(os.environ.get("BT_URL", "http://127.0.0.1:4173/"))
    g.click(".about .btn")
    g.click("text=Prefiero rellenar un formulario")
    g.fill("input[type=text]", "T")
    g.click("text=Empezar")
    g.click("nav >> text=Biblioteca")
    g.click(".hero")
    g.click(".acts .main")
    while not g.evaluate('window.__stand&&__stand.s.phase=="ready"'):
        g.wait_for_timeout(100)
    g.evaluate("x => { window.__wav = x }", base64.b64encode(clicks()).decode())
    bad = 0  # as numbers it took so much memory that the tab died
    for r in [] if join else rates:
        e = g.evaluate(JS, [None, r, 11])
        miss = e.count(None)
        v = sorted(x for x in e if x is not None)
        h = len(v) // 2
        ok = miss == 0 and len(v) > 5 and abs(v[h]) < 15 and max(map(abs, v)) < 30
        bad += not ok
        print(
            f"{'ok ' if ok else 'BAD'} speed {r}: {len(v)} clicks, median {v[h] if v else 0:+.1f} ms, worst {max(map(abs, v), default=0):.1f} ms, lost {miss}, first {e[0]}, last {e[-1]}"
        )
    for rs, gap in (([0.7, 0.85, 1, 1], 0.8), ([0.8, 0.8, 0.8], 0), ([1, 1, 1], 0)):
        if len(sys.argv) > 1:
            break
        r = g.evaluate(LOOP, [None, rs, gap])
        v = [x for q in r for x in q]
        ok = len(r) == len(rs) and None not in v and max(map(abs, v)) < 30
        bad += not ok
        print(
            f"{'ok ' if ok else 'BAD'} loop {rs} pause {gap}: worst {max((abs(x) for x in v if x is not None), default=0):.1f} ms, lost {v.count(None)}, passes {len(r)}"
        )
    for r in rates if join else []:  # a solo that joins while the music sounds
        e = g.evaluate(
            JS.replace(
                "await e.load(Uint8Array.from(atob(__wav), c => c.charCodeAt(0)).buffer, null);",
                "const raw = Uint8Array.from(atob(__wav), c => c.charCodeAt(0)).buffer; await e.load(raw.slice(0), null);",
            )
            .replace(
                "e.volume('band', .9); e.bandGain", "e.volume('solo', .9); e.soloGain"
            )
            .replace("e.bandGain.disconnect", "e.soloGain.disconnect")
            .replace(
                "const p = e.passes[0].play;",
                "const p = e.passes[0].play; setTimeout(async () => { const s = (await c.decodeAudioData(raw)).getChannelData(0).slice(); await e.join(s) }, 2500);",
            ),
            [None, r, 11],
        )
        v = [x for x in e if x is not None]
        ok = len(v) > 5 and max(map(abs, v)) < 30 and None not in e[e.index(v[0]) :]
        bad += not ok
        print(
            f"{'ok ' if ok else 'BAD'} joining at speed {r}: {len(v)} clicks, worst {max(map(abs, v), default=0):.1f} ms, silent before: {e.count(None)}"
        )
    b.close()
    sys.exit(bad)
