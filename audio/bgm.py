import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR=44100; D=30.0; N=int(SR*D); t=np.arange(N)/SR
def lp(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def saw(f,tt): return 2*((f*tt)%1)-1
def mid(n): return 440*2**((n-69)/12)
bpm=100; beat=60/bpm
def note(f,t0,dur,amp,cut,det=.004,a=.15,r=.4):
    i0=int(t0*SR); n=int((dur+r)*SR); n=min(n,N-i0)
    if n<=0: return np.zeros(N)
    tt=np.arange(n)/SR
    w=(saw(f*(1-det),tt)+saw(f*(1+det),tt)+saw(f,tt))/3
    w=lp(w,cut)*np.minimum(1,tt/a)*np.where(tt<dur,1,np.exp(-(tt-dur)/r*5))
    o=np.zeros(N); o[i0:i0+n]=w*amp; return o
# chord per 5s section: Am, F, C, G, Am, C  (last two brighter)
ch=[(57,60,64),(53,57,60),(48,55,64),(55,59,62),(53,57,60),(48,55,64)]
out=np.zeros(N)
for k,c in enumerate(ch):
    t0=k*5.0
    cut=700 if k<2 else (1400 if k<4 else 2600)
    for nn in c: out+=note(mid(nn),t0,5.2,.10,cut,a=1.0,r=1.5)
    out+=note(mid(c[0]-24),t0,5.0,.28,200,det=0,a=.2,r=.5)        # sub bass
# pulse from 10 s: 8th-note bass pulse + arp
for k in range(2,6):
    c=ch[k]; t0=k*5.0; amp=.18 if k<4 else .14
    for b in range(int(5/(beat/2))):
        tb=t0+b*beat/2; out+=note(mid(c[0]-12),tb,beat/2*.8,amp,500+300*(k>=4),det=0,a=.01,r=.12)
    if k>=2:
        for b in range(int(5/(beat/2))):
            tb=t0+b*beat/2; nn=c[(b%3)]+12
            out+=note(mid(nn),tb,beat/2*.9,.05,1800+1500*(k>=4),a=.005,r=.2)
# fade: soft in, 1.5 s tail out
g=np.minimum(1,t/1.5)*np.minimum(1,(D-t)/1.8)
out*=g; out/=np.max(np.abs(out))
# simple reverb tail via comb delays
rv=np.zeros(N)
for d,a in ((.113,.35),(.197,.28),(.311,.22)):
    k=int(d*SR); rv[k:]+=out[:-k]*a
out=out+lp(rv,3000)*.8
out/=np.max(np.abs(out))
sfx=np.load('sfxmix.npy')
# duck music slightly under loud FX (envelope follower)
e=lp(np.abs(sfx).mean(1),8); duck=1-np.clip(e/ (e.max()+1e-9),0,1)*.45
bg=(out*duck*.42)[:,None]
# tunnel reverb windows (just before each scene change)
wet=np.zeros_like(sfx)
for ch_ in range(2):
    x=sfx[:,ch_]+bg[:,0]*.5
    r=np.zeros(N)
    for d,a in ((.041,.5),(.067,.42),(.097,.34),(.139,.26)):
        k=int(d*SR); r[k:]+=x[:-k]*a
    wet[:,ch_]=lp(r,2500)
win=np.zeros(N)
for kk in (1,2,3,4): win+=np.exp(-((t-6*kk)/.6)**2)
win=np.minimum(win,1)[:,None]
sfx=sfx*(1-.3*win)+wet*.9*win
mix=sfx+bg; mix/=np.max(np.abs(mix))*1.05
wavfile.write('mix.wav',SR,(mix*32767).astype(np.int16)); print('ok')
