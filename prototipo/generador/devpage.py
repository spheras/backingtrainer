import verovio,json,base64,re,os
verovio.enableLog(verovio.LOG_WARNING)
def lay(w):
    tk=verovio.toolkit();tk.setOptions(dict(pageWidth=w,pageHeight=60000,adjustPageHeight=True,scale=40,header='none',footer='none',breaks='auto',svgViewBox=True,pageMarginLeft=40,pageMarginRight=40,pageMarginTop=60,pageMarginBottom=40,spacingSystem=9,xmlIdSeed=5,multiRestStyle='auto'))
    assert tk.loadFile('greensleeves-flauta.musicxml');assert tk.getPageCount()==1
    tm=tk.renderToTimemap({'includeRests':True,'includeMeasures':True});tm=json.loads(tm) if isinstance(tm,str) else tm
    ev=[[e['qstamp'],(e.get('on') or e.get('restsOn'))[0],1 if e.get('on') else 0] for e in tm if e.get('on') or e.get('restsOn')]
    return tk.renderToSVG(1),ev,tm[-1]['qstamp']
S=json.load(open('score.json'));L={}
for k,w in(('wide',2300),('narrow',1150)):
    svg,ev,end=lay(w);svg=re.sub(r'\bid="([^"]+)"',lambda m:f'id="{k}-{m[1]}"',svg);svg=re.sub(r'(xlink:href|href)="#([^"]+)"',lambda m:f'{m[1]}="#{k}-{m[2]}"',svg)
    svg=re.sub(r'<style.*?</style>',lambda m:re.sub(r'#(?=[a-z])',f'#{k}-',m[0]),svg,flags=re.S)
    L[k]={'svg':svg,'ev':[[q,f'{k}-{i}',o] for q,i,o in ev]}
    on=[q for q,i,o in ev if o];own=[n[0] for n in S['Flauta']]
    assert abs(end-120)<1e-6 and max(min(abs(a-b) for b in on) for a in own)<1e-6,(k,end)
    print(k,'end',end,'notes in score',len(on),'notes played',len(own),'max mismatch',max(min(abs(a-b) for b in on) for a in own))
aud={n:base64.b64encode(open(f'st/{n}.mp3','rb').read()).decode() for n in('flauta','acomp')}
h=open('dev.tpl.html',encoding='utf-8').read()
h=h.replace('/*DATA*/','const LAY='+json.dumps(L)+';const MAP='+open('st/map.json').read()+';const BAND='+json.dumps(sorted([round(n[0],2),n[2],int(k in('Violines','Violas','Cellos','Contrabajo'))] for k in S if k!='Flauta' for n in S[k]))+';const AUD='+json.dumps(aud)+';')
o='dev'
open(o+'/index.html','w',encoding='utf-8').write(h);print(len(h)//1024,'KB')
