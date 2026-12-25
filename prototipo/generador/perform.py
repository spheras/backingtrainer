import json,mido,subprocess,random,math,glob,os,re,base64,io,time
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve,butter,sosfilt
from concurrent.futures import ThreadPoolExecutor
T0=time.time();SR=44100;random.seed(7);np.random.seed(7);os.makedirs('st',exist_ok=True)
S=json.load(open('score.json'));EXE=glob.glob('sfizz/**/sfizz_render.exe',recursive=True)[0]
# ---- one tempo map, shared by audio and cursor
def tempo(q):                         # quarters per minute
    b=q/3;x=75.
    if b<4: x*=.96
    if 12<=b<20 or 28<=b<36: x*=1.04
    ph=(b-4)%8
    if 4<=b<36 and ph>7: x*=1-.14*(ph-7)
    if b>=36: x*=1-.42*((b-36)/4)**1.3
    return x
st=.05;grid=np.arange(0,120+st,st);cum=np.concatenate([[0],np.cumsum([st*60/tempo(q) for q in grid[:-1]])])
LEAD=1.0
sec=lambda q:LEAD+float(np.interp(q,grid,cum))
def dyn(q):
    b=q/3;base=.45 if b<4 else .5 if b<12 else .66 if b<20 else .52 if b<28 else .8 if b<36 else .6-.25*(b-36)/4
    return base+.09*math.sin(math.pi*((b%4)/4))
LIB={'Flauta':'vsco/FluteSusVib.sfz','Piano':'sal/Salamander Grand Piano V3.sfz','Arpa':'vsco/Harp.sfz','Violines':'vsco/ViolinEnsSusVib.sfz','Violas':'vsco/ViolaEnsSusVib.sfz','Cellos':'vsco/CelloEnsSusVib.sfz','Contrabajo':'vsco/ContrabassSusVB.sfz'}
def render(name,ev,cc=()):
    m=mido.MidiFile(ticks_per_beat=1000);tr=mido.MidiTrack();m.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo',tempo=1000000))
    L=[(a,1,mido.Message('note_on',note=n,velocity=v)) for a,b,n,v in ev]+[(b,0,mido.Message('note_off',note=n)) for a,b,n,v in ev]+[(t,2,mido.Message('control_change',control=c,value=v)) for t,c,v in cc]
    if name.startswith('Arpa'): tr.append(mido.Message('pitchwheel',pitch=int(8191*12/200)))
    last=0
    for t,_,x in sorted(L,key=lambda z:(round(z[0]*1000),z[1])):
        k=max(0,round(t*1000));tr.append(x.copy(time=k-last));last=k
    tr.append(mido.MetaMessage('end_of_track',time=4000));m.save(f'st/{name}.mid')
    r=subprocess.run([EXE,'--sfz',LIB[name.split('_')[0]],'--midi',f'st/{name}.mid','--wav',f'st/{name}.wav','-s',str(SR),'-p','256','--use-eot'],capture_output=True,text=True)
    if r.returncode: raise SystemExit(name+r.stdout+r.stderr)
    return sf.read(f'st/{name}.wav',always_2d=True)[0]
env=lambda x:np.sqrt(np.convolve((x**2).mean(1),np.ones(441)/441,'same'))
# ---- attack delay of each instrument: time to reach half of its early peak
def attack(name):
    ns=sorted({n[2] for n in(S[name] if name in S else S['Piano RH'])});ns=ns[::max(1,len(ns)//5)]
    a=render(name+'_atk',[(1+3*i,2.5+3*i,n,75) for i,n in enumerate(ns)]);r=[]
    for i in range(len(ns)):
        s=int((1+3*i)*SR);e=env(a[s-441:s+int(.6*SR)])[441:]
        r.append(np.argmax(e>.5*e.max())/SR)
    return float(np.median(r))
with ThreadPoolExecutor(4) as ex: ATK=dict(zip(LIB,ex.map(attack,LIB)))
print('attack ms',{k:round(v*1000) for k,v in ATK.items()},flush=True)
def events(name):
    keys=['Piano RH','Piano LH'] if name=='Piano' else [name];ev=[]
    sus=name in('Flauta','Violines','Violas','Cellos','Contrabajo')
    for k in keys:
        for q,d,n in S[k]:
            v=dyn(q);j=random.gauss(0,.006 if name!='Flauta' else .004)
            if q%1.5<.01: v+=.05
            if k=='Piano RH': v*=.74
            if k=='Piano LH': v*=.85
            if name=='Arpa': v*=.95
            roll=0
            if k!='Flauta' and q>=117 and name in('Piano','Arpa'): roll=.045*sorted(x[2] for x in S[k] if x[0]==q).index(n)
            a=sec(q)-ATK[name]+j+roll;b=sec(q+d)-ATK[name]+(.05 if sus else -.01)
            if name=='Flauta' and abs((q+d)/3%4-0)<.01: b-=.12     # breath
            ev.append((a,max(a+.08,b),n,int(min(118,max(18,v*127+random.gauss(0,3))))))
    return ev
def pedal():
    cc=[]
    for i in range(8,79):
        t=sec(i*1.5);cc+=[(t-.03,64,0),(t+.06,64,110)]
    return cc+[(sec(119.9),64,0)]
with ThreadPoolExecutor(4) as ex: ST=dict(zip(LIB,ex.map(lambda n:render(n,events(n),pedal() if n=='Piano' else ()),LIB)))
print('rendered %.0fs'%(time.time()-T0),flush=True)
N=int((sec(120)+4)*SR)
def fit(x): x=x[:N];return np.pad(x,((0,N-len(x)),(0,0)))
def level(x):
    e=env(x);return 20*np.log10(np.sqrt((e[e>e.max()*.05]**2).mean())+1e-9)
# ---- synthetic small hall
t=np.arange(int(2.0*SR))/SR;ir=np.random.randn(len(t),2)*np.exp(-6.9*t/1.7)[:,None]
ir=sosfilt(butter(2,[180,5200],'band',fs=SR,output='sos'),ir,axis=0);ir=np.vstack([np.zeros((int(.022*SR),2)),ir]);ir/=np.sqrt((ir**2).sum(0))
MIX={'Flauta':(-21,0,.22),'Piano':(-23.5,-.12,.13),'Arpa':(-27,.35,.25),'Violines':(-28,-.4,.32),'Violas':(-29,.15,.32),'Cellos':(-27,.35,.28),'Contrabajo':(-29,.2,.2)}
def place(n):
    x=fit(ST[n]);g,pan,wet=MIX[n];x=x*10**((g-level(x))/20)
    x=x*np.array([math.cos((pan+1)*math.pi/4),math.sin((pan+1)*math.pi/4)])*1.414
    return x+wet*np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)*1.0
with ThreadPoolExecutor(4) as ex: P=dict(zip(LIB,ex.map(place,LIB)))
flute=P['Flauta'];acc=sum(v for k,v in P.items() if k!='Flauta')
g=.89/np.abs(flute+acc).max();flute*=g;acc*=g
fade=np.ones(N);fade[-SR*2:]=np.linspace(1,0,SR*2)**2;flute*=fade[:,None];acc*=fade[:,None]
# ---- the 2017 way: FluidR3 mp3 notes, fixed tempo, no expression, dry
def old_font(f):
    d={}
    for k,b in re.findall(r'"([A-G]b?\d)": "data:audio/mp3;base64,([^"]+)"',open(f'old/{f}.js').read()):
        d[{'C':0,'Db':1,'D':2,'Eb':3,'E':4,'F':5,'Gb':6,'G':7,'Ab':8,'A':9,'Bb':10,'B':11}[k[:-1]]+12*(int(k[-1])+1)]=b
    return d
OF={k:old_font(k) for k in('acoustic_grand_piano','flute','string_ensemble_1','orchestral_harp')};cache={}
def old(names):
    o=np.zeros((N,2))
    for k in names:
        f='flute' if k=='Flauta' else 'orchestral_harp' if k=='Arpa' else 'acoustic_grand_piano' if 'Piano' in k else 'string_ensemble_1'
        for q,d,n in S[k]:
            if(f,n) not in cache: cache[f,n]=sf.read(io.BytesIO(base64.b64decode(OF[f][n])),always_2d=True)
            x,sr=cache[f,n];assert sr==SR,sr
            i=int((LEAD+q*.8)*SR);L=min(int((d*.8+.1)*SR),len(x),N-i)
            if L<=0: continue
            y=x[:L]*(64/127)
            r=min(L,int(.1*SR));y=y.copy();y[-r:]*=np.linspace(1,0,r)[:,None];o[i:i+L]+=y
    return o
of=old(['Flauta']);oa=old([k for k in S if k!='Flauta']);g=.89/np.abs(of+oa).max();of*=g;oa*=g
r=10**((level(flute+acc)-level(of+oa))/20);r=min(r,1/np.abs(of+oa).max());of*=r;oa*=r
for n,x in dict(flauta=flute,acomp=acc,flauta2017=of,acomp2017=oa).items():
    assert np.isfinite(x).all();sf.write(f'st/{n}.mp3',x,SR,format='MP3',subtype='MPEG_LAYER_III',compression_level=.35);sf.write(f'st/{n}_mix.wav',x,SR)
json.dump({'q':[round(float(x),2) for x in grid[::5]],'t':[round(sec(x),4) for x in grid[::5]],'lead':LEAD},open('st/map.json','w'))
print('levels',{k:round(level(v),1) for k,v in dict(new=flute+acc,old=of+oa).items()},'dur',N/SR,{f:os.path.getsize(f'st/{f}.mp3')//1024 for f in('flauta','acomp','flauta2017','acomp2017')},'%.0fs'%(time.time()-T0))
# ---- check: is every flute / piano note heard when the map says?
def check(x,notes,tt,lab):
    # spectral flux, search +-150ms around the predicted time on isolated note starts
    hop=64;w=1024;m=x.mean(1);fr=np.lib.stride_tricks.sliding_window_view(m,w)[::hop]
    mag=np.concatenate([np.abs(np.fft.rfft(fr[i:i+4000]*np.hanning(w),axis=1)) for i in range(0,len(fr),4000)])
    df=SR/w;err=[]
    for q,d,n in notes:
        if d<.5: continue
        f0=440*2**((n-69)/12);bins=[int(round(f0*h/df)) for h in(1,2)];e=mag[:,bins].sum(1)
        c=int((tt(q)*SR-w/2)/hop);seg=e[max(0,c-60):c+140];lo=seg[:60].min();pk=seg[60:].max()
        if pk<4*lo: continue          # same pitch still ringing: onset not measurable
        err.append((np.argmax(seg>lo+.5*(pk-lo))-60)*hop/SR*1000)
    err=np.array(err);print(lab,'measured',len(err),'of',sum(1 for z in notes if z[1]>=.5),'median %.0f ms'%np.median(err),'p5..p95 %.0f..%.0f'%tuple(np.percentile(err,[5,95])))
check(fit(ST['Flauta']),S['Flauta'],sec,'flute')
check(fit(ST['Arpa']),S['Arpa'],sec,'harp')
