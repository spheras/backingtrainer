"""Can the app tell right notes from wrong ones while its own speaker sounds? mic = flute (with mistakes put in on purpose) + backing through a room"""
import json, sys, numpy as np, soundfile as sf
from scipy.signal import fftconvolve, resample_poly
C='E:/BackingTrainer/app/public/content/'; SR=22050; r=np.random.default_rng(3); N=4096; HOP=512
def load(f): x,s=sf.read(f); x=x.mean(1) if x.ndim>1 else x; return resample_poly(x,SR,s)
n=int(.35*SR); room=r.standard_normal(n)*np.exp(-np.arange(n)/(.07*SR))*.12; room[0]=1; room=fftconvolve(room,np.hanning(9)/4.5)[:n]
W=np.hanning(N); spec=lambda x:np.abs(np.array([np.fft.rfft(W*x[i:i+N]) for i in range(0,len(x)-N,HOP)]))
def score(P,m):
    f0=440*2**((m-69)/12); s=0
    for h,w in ((1,1),(2,.8),(3,.6),(4,.35)):
        b=f0*h*N/SR; lo=int(np.floor(b*2**(-.35/12))); hi=int(np.ceil(b*2**(.35/12)))
        if hi<len(P): s+=w*P[lo:hi+1].max()
    return s
tot={}
for pid in ('la-manana','greensleeves','amazing-grace','rey-montana'):
    d=json.load(open(C+pid+'/piece.json',encoding='utf8')); q,t=d['map']['q'],d['map']['t']; at=lambda x:np.interp(x,q,t); band=load(C+pid+'/backing.mp3'); solo=load(C+pid+'/solo.mp3'); L=min(len(band),len(solo)); band,solo=band[:L],solo[:L]
    notes=[(at(a),at(a+b),m) for a,b,m in d['solo']][:110]; played=solo.copy(); truth=[]
    for a,b,m in notes:
        i,j=int(a*SR),min(L,int(b*SR)); k=r.random(); e=0
        if j-i<1500: truth.append(None); continue
        if k<.12: played[i:j]*=.0; e='-'
        elif k<.30:
            e=int(r.choice([-2,-1,1,2])); src=solo[i:min(L,i+int((j-i)*2**(e/12))+2)]; y=np.interp(np.arange(j-i)*2**(e/12),np.arange(len(src)),src); f=min(300,(j-i)//4); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); played[i:j]=y
        truth.append(e)
    leak=fftconvolve(band,room)[:L]; on=np.zeros(L,bool); 
    for a,b,_ in notes: on[int(a*SR):int(b*SR)+4000]=1
    end=int(notes[-1][1]*SR)+SR; rf=np.sqrt(np.mean(played[:end][on[:end]]**2)); rl=np.sqrt(np.mean(leak[:end]**2)); B=spec(band[:end])
    for db in (None,10,0,-10):                    # flute louder than the speaker by so many dB, at the microphone
        mic=played[:end]+(0 if db is None else leak[:end]*rf/rl*10**(-db/20)); mic=mic+r.standard_normal(end)*rf*.01; M=spec(mic)
        quiet=np.array([not on[i:i+N].any() for i in range(0,end-N,HOP)]); H=np.minimum(np.median(M[quiet]/(B[quiet]+1e-6),0),10) if quiet.sum()>20 else np.zeros(M.shape[1])
        sm=np.convolve(H,np.ones(15)/15,'same') if db is not None else H*0; P=np.maximum(M-1.6*sm*np.maximum(B,np.roll(B,1,0)),0) ; ref=None
        lev=[]; got=[]
        for a,b,m in notes:
            i,j=int((a+.05)*SR/HOP),max(int((a+.05)*SR/HOP)+1,int((b*SR-N)/HOP)); X=np.median(P[i:j],0) if j<=len(P) else None
            if X is None: got.append(None); lev.append(0); continue
            sc=[score(X,m+k) for k in range(-3,4)]; got.append(int(np.argmax(sc))-3); lev.append(max(sc))
        th=.22*np.median([l for l in lev if l]); c=tot.setdefault(db,[0]*6)
        for g,l,e in zip(got,lev,truth):
            if e is None or g is None: continue
            v='-' if l<th else g
            if e==0: c[0]+=1; c[1]+=v==0
            elif e=='-': c[2]+=1; c[3]+=v!=0
            else: c[4]+=1; c[5]+=v!=0
for db,c in tot.items(): print({None:'headphones',10:'flute 10 dB louder',0:'same level',-10:'speaker 10 dB louder'}[db].ljust(22),f'right notes accepted {c[1]}/{c[0]} ({c[1]/c[0]:.0%})  missing ones caught {c[3]}/{c[2]} ({c[3]/c[2]:.0%})  wrong ones caught {c[5]}/{c[4]} ({c[5]/c[4]:.0%})')
