"""score.json -> FL Studio 21 project: one channel, pattern, playlist track and mixer insert per instrument."""
import sys;sys.path.insert(0,'.')
import flp,json,math,random,struct,os
R='C:/Program Files/Image-Line/FL Studio 21/Data/';I=R+'Patches/Packs/Instruments/'
OUT=sys.argv[1];SIG=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (6,8)
S=json.load(open(os.environ.get('SCORE','score.json')));random.seed(7);PPQ=96;BPM=75
u=lambda s:(s+'\0').encode('utf-16-le')
def dyn(q):
    b=(q%24+84)/3 if os.environ.get('SOLO') else q/3;base=.45 if b<4 else .5 if b<12 else .66 if b<20 else .52 if b<28 else .8 if b<36 else .6-.25*(b-36)/4
    return base+.09*math.sin(math.pi*((b%4)/4))
VOL=json.loads(os.environ.get('VOL','{}')) or {'Flauta (guia)':10000,'Piano':6500,'Arpa':7900,'Violines':7500,'Violas':8700,'Cellos':12100,'Contrabajo':10000}
PAN={'Piano':-10,'Arpa':35,'Violines':-40,'Violas':15,'Cellos':35,'Contrabajo':20}
T=[('Flauta (guia)',['Flauta'],'Orchestral/Woodwind Section',0x5AA0E8,1),('Piano',['Piano RH','Piano LH'],'Keyboard/Close Grand',0x9A7B4F,1),
('Arpa',['Arpa'],'Guitar/Classical Acoustic',0x4FB0C6,.9),('Violines',['Violines'],'Orchestral/Strings Section',0x6B4FD0,.9),('Violas',['Violas'],'Orchestral/Strings Section',0x8E5BC0,.9),
('Cellos',['Cellos'],'Orchestral/Strings Section',0x5B8E3C,.95),('Contrabajo',['Contrabajo'],'Orchestral/Strings Section',0x3C6E5B,.95)]
if os.environ.get('TRACKS'): T=[(n,[n],p,0x808080,1) for n,p in json.loads(os.environ['TRACKS'])]
if os.environ.get('SOLO'):   # each part alone, one after another: bars 29-36
    S={p:[[q-84+24*k,d,n] for q,d,n in S[p] if 84<=q<108] for k,t in enumerate(T) for p in t[1]}
fmt,_,ppq,ev=flp.read(R+'Templates/Minimal/Empty/Empty.flp');assert ppq==PPQ
_,_,_,jz=flp.read(R+'Templates/Advanced/Instrumental/Jazz.flp')
a=next(i for i,(e,d) in enumerate(jz) if e==201 and flp.txt(d)=='DirectWave');s=max(i for i in range(a) if jz[i][0]==64);z=next(i for i in range(a,len(jz)) if jz[i][0] in(64,65,99,143))
dw=jz[s:z]
c0=next(i for i,(e,_) in enumerate(ev) if e==64);c1=next(i for i in range(c0,len(ev)) if ev[i][0]==143)
head,rest=ev[:c0],ev[c1:]
def fixed(e,d):
    if e==156:return e,struct.pack('<I',BPM*1000)
    if e==9:return e,b'\x01'          # song mode
    if e==17:return e,bytes([SIG[0]])
    if e==18:return e,bytes([SIG[1]])
    if e==194:return e,u('Greensleeves')
    return e,d
head=[fixed(e,d) for e,d in head]
pats=[];chans=[];names=[];items=b'';END=(168 if os.environ.get('SOLO') else 126)*PPQ;expected={}
for k,(name,parts,preset,col,vol) in enumerate(T):
    rec=[]
    for p in parts:
        for q,d,n in S[p]:
            if name=='Arpa' and n<40: n+=12
            v=dyn(q)+(.05 if q%1.5<.01 else 0);v*=vol*(.92 if p=='Piano RH' else 1)
            if name in('Piano','Arpa') : d=max(d,1.5-q%1.5)              # stands in for the sustain pedal
            L=d*PPQ-(2 if name in('Piano','Arpa') else 0)
            if name.startswith('Flauta') and abs((q+d)/3%4)<.01: L-=14     # breath
            rec.append((round(q*PPQ),max(6,round(L)),n,int(min(127,max(20,v*127+random.gauss(0,3))))))
    rec.sort();expected[name]=rec
    data=b''.join(struct.pack('<IHHIHHBBBBBBBB',t,0x4000,k,L,n,0,120,0,64,0,64,v,128,128) for t,L,n,v in rec)
    pats+=[(65,struct.pack('<H',k+1)),(224,data)]
    names+=[(65,struct.pack('<H',k+1)),(193,u(name)),(150,struct.pack('<I',col)),(157,b'\xff'*4),(158,b'\xff'*4),(164,struct.pack('<I',END))]
    _,_,_,fst=flp.read(I+preset+'.fst');fst=dict(fst)
    for e,d in dw:
        if e==64:d=struct.pack('<H',k)
        elif e==203:d=u(name)
        elif e in(212,213):d=fst[e]
        elif e==22:d=bytes([k+1])
        elif e==219:d=struct.pack('<II',6400+64*PAN.get(name,0),VOL.get(name,10000))+dict((a,b) for a,b in ev[c0:c1])[219][8:]
        elif e==128:d=struct.pack('<I',col)
        chans.append((e,d))
    items+=struct.pack('<IHHIHHHHBBBBii',0,20480,20480+k+1,END,499-k,0,120,64,64,100,128,128,0,END)+struct.pack('<I',k+1)+bytes(24)
out=[];ins=-1
i226=next(i for i,(e,_) in enumerate(head) if e==226)
trk=0
for e,d in rest:
    if e==233:d=items;assert len(d)==60*len(T)
    out.append((e,d))
    if e==238:
        trk+=1
        if trk<=len(T): out.append((239,u(T[trk-1][0])))
    if e==236:
        ins+=1
        if 1<=ins<=len(T): out.append((204,u(T[ins-1][0])))
final=head[:i226]+pats+head[i226:]+chans+names+out
flp.write(OUT,fmt,len(T),PPQ,final)
f2=flp.read(OUT);assert f2[3]==final
json.dump(expected,open('flp_expected.json','w'));print(OUT,os.path.getsize(OUT)//1024,'KB',{k:len(v) for k,v in expected.items()},'DW block',[(e,len(d)) for e,d in dw][:12])
