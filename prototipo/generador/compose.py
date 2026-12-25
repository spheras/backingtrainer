"""Greensleeves (trad.) - arrangement. Written in A minor, sounding in E minor.
Output: score.json (every note of every part), greensleeves.musicxml"""
import json
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def p(s): return N[s[0]]+(1 if '#' in s else 0)+12*(int(s[-1])+1)
def line(txt,t0):
    out=[];t=t0
    for tok in txt.replace('|',' ').split():
        n,d=tok.split(':');d=float(d)
        if n!='R': out.append([t,d,p(n)+7])
        t+=d
    return out,t
A="""C5:1 D5:.5 E5:.75 F#5:.25 E5:.5 | D5:1 B4:.5 G4:.75 A4:.25 B4:.5 | C5:1 A4:.5 A4:.75 G#4:.25 A4:.5 | B4:1 G#4:.5 E4:1 A4:.5 |
C5:1 D5:.5 E5:.75 F#5:.25 E5:.5 | D5:1 B4:.5 G4:.75 A4:.25 B4:.5 | C5:.75 B4:.25 A4:.5 G#4:.75 F#4:.25 G#4:.5 | A4:2.5 R:.5"""
V="""C5:.5 B4:.25 C5:.25 D5:.5 E5:.5 G5:.25 F#5:.25 E5:.5 | D5:.5 C5:.25 D5:.25 B4:.5 G4:.25 A4:.25 B4:.25 C5:.25 D5:.25 B4:.25 |
C5:.5 D5:.25 C5:.25 A4:.5 A4:.5 B4:.25 A4:.25 G#4:.25 A4:.25 | B4:1 G#4:.5 E4:.5 F#4:.25 G#4:.25 A4:.25 B4:.25 |
C5:.5 E5:.25 D5:.25 C5:.25 D5:.25 E5:.5 A5:.25 G5:.25 F#5:.25 E5:.25 | D5:.5 E5:.25 D5:.25 B4:.5 G4:.25 A4:.25 B4:.25 C5:.25 D5:.25 B4:.25 |
C5:.5 B4:.25 C5:.25 A4:.5 G#4:.5 F#4:.25 G#4:.25 B4:.25 G#4:.25 | A4:2.5 R:.5"""
C=lambda end:"""G5:1.5 G5:.75 F#5:.25 E5:.5 | D5:1 B4:.5 G4:.75 A4:.25 B4:.5 | C5:1 A4:.5 A4:.75 G#4:.25 A4:.5 | B4:1 G#4:.5 E4:1.5 |
G5:1.5 G5:.75 F#5:.25 E5:.5 | D5:1 B4:.5 G4:.75 A4:.25 B4:.5 | C5:.75 B4:.25 A4:.5 G#4:.75 F#4:.25 G#4:.5 | """+end
coda="C5:1 D5:.5 E5:1.5 | D5:1 A4:.5 F#4:1.5 | B4:1 A4:.5 G#4:1.5 | A4:3"
fl,t=line("R:11.5 A4:.5 | "+A+" | "+C("A4:2.5 A4:.5")+" | "+V+" | "+C("A4:3")+" | "+coda,0)
assert t==40*3,t
ch={'Am':'A C E','G':'G B D','C':'C E G','F':'F A C','E':'E G# B','E7':'E G# B D','Em':'E G B','D':'D F# A','A':'A C# E'}
H="""Am Am G G F F E E  Am Am/C G G/B Am F E E  Am C G Em F E Am Am  C C/E G Em Am F E E7  C C/G G Em F E7 Am Am
Am Am/C G G/B Am F E E  Am C G Em F E Am Am  C C/E G Em Am F E E7  C C/G G Em F E7 Am Am  Am C D D E E7 A A""".split()
assert len(H)==80,len(H)
pc=lambda n:N[n[0]]+('#' in n)
parts={k:[] for k in('Piano RH','Piano LH','Arpa','Violines','Violas','Cellos','Contrabajo')}
sh=-5  # A minor -> E minor
vl=[p('E5'),p('C5'),p('A4')]
def near(prev,pcs,lo,hi): return min((x for x in range(lo,hi+1) if x%12 in pcs),key=lambda x:(abs(x-prev),x))
for i,h in enumerate(H):
    t=i*1.5;bar=i//2;root,_,inv=h.partition('/')
    pcs=[pc(x) for x in ch[root].split()];b=pc(inv) if inv else pcs[0]
    bass=b+36 if b>=4 else b+48      # E2..D#3
    last=i>=78
    sec='intro' if bar<4 else 'A' if bar<12 else 'C1' if bar<20 else 'V' if bar<28 else 'C2' if bar<36 else 'coda'
    # piano right hand: chord tones C4..E5 broken in eighths, voice led
    top=near(p('C5') if i==0 else parts['_t'],pcs,p('A4'),p('E5'));parts['_t']=top
    below=[x for x in range(p('G3'),top) if x%12 in pcs][::-1]
    lo2,mid=below[1],below[0]
    if last:
        if i==78:
            for x in(lo2,mid,top): parts['Piano RH'].append([t,3,x+sh])
            parts['Piano LH']+=[[t,3,bass+sh],[t,3,bass+12+sh]]
    elif sec!='intro':
        for k,x in enumerate((lo2,mid,top)): parts['Piano RH'].append([t+k*.5,.5,x+sh])
        parts['Piano LH'].append([t,1.5,bass+sh]) 
        if sec in('C1','C2'): parts['Piano LH'].append([t,1.5,bass+12+sh])
    # harp: intro, variation, coda
    if sec in('intro','V','C2','coda') and not last:
        tones=[x for x in range(bass+12,p('B5')) if x%12 in pcs]
        seq=tones[:6] if sec!='V' else tones[1:7]
        if sec in('intro','V'):
            for k,x in enumerate(seq): parts['Arpa'].append([t+k*.25,.25,x+sh])
            if sec=='intro': parts['Arpa'].append([t,1.5,bass+sh])
        else:
            for k,x in enumerate(seq[1:4]): parts['Arpa'].append([t+k*.5,.5,x+12+sh])
    elif i==78:
        for x in[y for y in range(bass+12,p('E6')) if y%12 in pcs][:7]: parts['Arpa'].append([t,3,x+sh])
    # strings
    if sec in('C1','V','C2','coda'):
        v1=near(vl[0],pcs,p('C5'),p('A5'));v2=near(vl[1],[x for x in pcs if x!=v1%12],p('G4'),v1-2)
        va=near(vl[2],[x for x in pcs if x not in(v1%12,v2%12)] or pcs,p('F3')+1,v2-1);vl=[v1,v2,va]
        d=3 if last else 1.5
        if not(last and i==79):
            if sec!='V': parts['Violines']+=[[t,d,v1+sh],[t,d,v2+sh]]
            parts['Violas'].append([t,d,va+sh]);parts['Cellos'].append([t,d,bass+12+sh])
            if sec in('C2','coda'): parts['Contrabajo'].append([t,d,bass+sh])
del parts['_t']
parts={'Flauta':fl,**parts}
# merge repeated held string notes into longer ones
for k in('Violines','Violas','Cellos','Contrabajo'):
    out=[]
    for n in sorted(parts[k],key=lambda n:(n[2],n[0])):
        if out and out[-1][2]==n[2] and abs(out[-1][0]+out[-1][1]-n[0])<1e-6 and (n[0]%3)>.1 : out[-1][1]+=n[1]
        else: out.append(n[:])
    parts[k]=sorted(out)
json.dump(parts,open('score.json','w'))
from music21 import stream,note,chord,meter,key,tempo,instrument,layout,clef,metadata,duration
s=stream.Score();s.metadata=metadata.Metadata(title='Greensleeves',composer='Tradicional inglesa')
for name,notes in parts.items():
    q=stream.Part(id=name);q.partName=name
    q.insert(0,clef.TrebleClef() if name in('Flauta','Piano RH','Violines','Arpa') else clef.AltoClef() if name=='Violas' else clef.BassClef())
    q.insert(0,key.Key('e'));q.insert(0,meter.TimeSignature('6/8'))
    if name=='Flauta': q.insert(0,tempo.MetronomeMark('Andante',50,duration.Duration(1.5)))
    by={}
    for t,d,m in notes: by.setdefault((t,d),[]).append(m)
    for(t,d),ms in sorted(by.items()):
        def mk(m):
            n=note.Note(m)
            if n.pitch.name in('E-','D-','A-','B-','G-'): n.pitch=n.pitch.getEnharmonic()
            if n.pitch.accidental is not None and n.pitch.accidental.alter==0: n.pitch.accidental=None
            return n
        x=mk(ms[0]) if len(ms)==1 else chord.Chord([mk(m).pitch for m in sorted(ms)])
        x.duration=duration.Duration(d);q.insert(t,x)
    q=q.makeNotation();s.insert(0,q)
one=stream.Score();one.metadata=s.metadata
s.makeNotation(inPlace=True) if False else None
s.write('musicxml','greensleeves.musicxml')
one.insert(0,s.parts[0]);one.write('musicxml','greensleeves-flauta.musicxml')
print({k:(len(v),min(n[2] for n in v),max(n[2] for n in v)) for k,v in parts.items()})
for f in('greensleeves.musicxml','greensleeves-flauta.musicxml'):   # rests must be visible, or the timeline loses them
    x=open(f,encoding='utf-8').read().replace(' print-object="no" print-spacing="yes"','');open(f,'w',encoding='utf-8').write(x)
