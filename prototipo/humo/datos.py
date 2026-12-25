"""Prepares the laboratory's pieces: engraved systems, note times and sound.  tools/.venv/Scripts/python prototipo/humo/datos.py"""
import json, shutil, re
from pathlib import Path
import verovio
R = Path(__file__).resolve().parents[2]; OUT = Path(__file__).parent
for pid, zoom in (('la-manana', 1.5), ('greensleeves', 1.5), ('rey-montana', 1.5)):
    src = R / 'app/public/content' / pid; k = verovio.toolkit(); info = json.loads((src / 'piece.json').read_text(encoding='utf8'))
    k.setOptions(dict(breaks='auto', scale=round(zoom * 40), pageWidth=round(1120 * 100 / (zoom * 40)), pageHeight=100, adjustPageHeight=True, pageMarginLeft=30, pageMarginRight=30, pageMarginTop=25, pageMarginBottom=25,
        header='none', footer='none', svgViewBox=True, svgRemoveXlink=True, spacingLinear=.28, spacingNonLinear=.58, justificationSystem=0, font='Leipzig', minLastJustification=.6, mnumInterval=0))
    k.loadData(re.sub(r'<part-name[^>]*>[^<]*</part-name>', '<part-name print-object="no"></part-name>', (src / 'score.musicxml').read_text(encoding='utf8')))
    k.renderToMIDI(); ev = []
    for e in k.renderToTimemap({'includeMeasures': True, 'includeRests': True}):
        if e.get('on'): ev.append(dict(q=e['qstamp'], ids=[k.getNotatedIdForElement(i) or i for i in e['on']]))
        elif e.get('restsOn'): ev.append(dict(q=e['qstamp'], ids=[]))
    for a, b in zip(ev, ev[1:] + [dict(q=info['end'])]): a['end'] = b['q']
    d = dict(title=info['title'], composer=info['composer'], palette=info['palette'], map=info['map'], end=info['end'], events=ev, band=info['band'], systems=[k.renderToSVG(i + 1) for i in range(k.getPageCount())])
    (OUT / f'{pid}.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
    for f in ('backing', 'solo'): shutil.copy(src / f'{f}.mp3', OUT / f'{pid}-{f}.mp3')
    print(pid, len(ev), len(d['systems']))
shutil.copy(R / 'app/src/assets/paper.webp', OUT / 'paper.webp')
