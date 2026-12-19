import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR=44100; D=30.0; N=int(SR*D); t=np.arange(N)/SR
rng=np.random.default_rng(7)
def noise(n=N): return rng.standard_normal(n)
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def env(t0,a,d,t1=None):  # attack/decay bump
    e=np.zeros(N); i0=int(t0*SR); n=int((a+d)*SR); tt=np.arange(min(n,N-i0))/SR
    e[i0:i0+len(tt)]=np.where(tt<a,tt/a,np.exp(-(tt-a)/d*4)); return e
def tone(f,t0,dur,amp=1,dec=None):
    e=np.zeros(N); i0=int(t0*SR); n=int(dur*SR); tt=np.arange(min(n,N-i0))/SR
    w=np.sin(2*np.pi*f*tt)*np.minimum(1,tt/.005)*(np.exp(-tt/dec) if dec else np.minimum(1,(dur-tt)/.01))
    e[i0:i0+len(tt)]=w*amp; return e
# speed profile
def speed(tt):
    v=np.zeros_like(tt)
    a=tt<6; v[a]=np.clip(5.5*2*tt[a]/66,0,1)  # S1 accel (relative)
    v=np.where(tt>=6,1,v)
    s5=tt>=24; tau=tt-24
    u=np.clip((tau-1.7)/4.0,0,1); dv=np.where(tau<=1.7,1,1-3*u**2+2*u**3)
    v=np.where(s5,np.where(tau>=5.7,0,dv),v); return v
v=speed(t); v=lp(v,20,1)
# 1 station ambience (fades as train leaves, returns at the end)
stn=np.clip(1-t/7,0,1)+np.clip((t-25)/4,0,1)
amb=(lp(noise(),300)*.5+bp(noise(),300,1800)*.18*(1+.5*np.sin(2*np.pi*.3*t)))*stn
# 2 running: motor whine + rumble + wind + rail clacks
ph=np.cumsum(200+1300*v)/SR; whine=(np.sin(2*np.pi*ph)+.4*np.sin(4*np.pi*ph+1))*(.05*v**.7)
whine+= (np.sin(2*np.pi*np.cumsum(90+260*v)/SR))*.04*v
rumble=lp(noise(),160)*.45*(.15+v)+bp(noise(),400,2500)*.12*v**1.5
clk=np.zeros(N); x=0.0
for i in range(0,N,SR//200):
    x+=v[i]*66/25*(1/200)   # a joint every 25 m
    if x>=1: x-=1; j=i; n=min(int(.05*SR),N-j); clk[j:j+n]+=bp(noise(n),200,3000)*np.exp(-np.arange(n)/(.008*SR))*(.5*v[i])
# 3 doors
def beeps(t0): return sum(tone(2200,t0+k*.22,.12,.18) for k in range(3))
def hiss(t0,d,a=.35): return hp(noise(),2500)*env(t0,.02,d)*a
def thump(t0): return lp(noise(),120)*env(t0,.005,.18)*1.2+tone(70,t0,.3,.5,.1)
doors=beeps(.2)+hiss(1.0,.6)+thump(1.5)+thump(1.65)*.7
doors+=tone(880,.0,.5,.0)  # placeholder
chime=lambda t0:tone(659,t0,.5,.25,.25)+tone(523,t0+.35,.8,.25,.4)
pa=chime(.1)+chime(25.2)
brake=bp(noise(),1800,3600)*np.clip((t-26.2)/1.5,0,1)*(t<29.4)*np.exp(-np.clip(t-28.4,0,9)*1.5)*.1*(0.3+0.7*(v<.7))
brake+=hiss(29.2,.5,.3)
open_=hiss(29.55,.45,.4)+beeps(29.5)*0+thump(29.72)*.7+chime(29.45)*.5
# 4 passes (oncoming) & tunnels
def whoosh(t0,w=1.4):
    e=np.exp(-((t-t0)/(w/2))**2); return (bp(noise(),150,1200)*e*.7+hp(noise(),1500)*e*.2)
passes=sum(whoosh(6*k+3.95+.5) for k in (0,1,3))
tun=sum((lp(noise(),700)*np.exp(-((t-6*k)/.5)**2)*.5) for k in (1,2,3,4))
# 5 FX
fxs=np.zeros(N)
hit=14.9
fxs+=(np.clip((t-12.6)/2.3,0,1)*(t<hit))*(np.sin(2*np.pi*np.cumsum(2200-900*np.clip((t-12.6)/2.3,0,1))/SR))*.06
fxs+=(lp(noise(),180)*env(hit,.01,1.6)*3.0+bp(noise(),200,3000)*env(hit,.005,.5)*.6+tone(45,hit,1.2,1.0,.5))
sh=np.clip((t-19.75)/.4,0,1)*(t<22.4)*np.exp(-np.clip(t-22,0,1)*5)
fxs+=sh*(np.sin(2*np.pi*np.cumsum(300+120*np.sin(2*np.pi*3*t))/SR)*.08)
fxs+=hp(noise(),1500)*env(20.75,.005,.35)*.5+lp(noise(),300)*env(20.75,.005,.4)*.9+tone(1200,20.75,.5,.15,.15)
fxs+=(np.clip((t-19.3)/1.4,0,1)*(t<20.75))*(np.sin(2*np.pi*np.cumsum(1800-700*np.clip((t-19.3)/1.4,0,1))/SR))*.05
from scipy.signal import fftconvolve
# --- tunnel reverb on the train layer (wet while train is inside a tunnel)
train=whine+rumble+clk+tun
irn=int(1.3*SR); ir=noise(irn)*np.exp(-np.arange(irn)/SR*4.2); ir=lp(ir,3500); ir/=np.sqrt((ir**2).sum())
wet=fftconvolve(train,ir)[:N]*1.0
tw=np.zeros(N)
for k in range(5):
    a=6*k; b=6*k+3.2
    tw+=np.clip(np.minimum((t-a+.2)/.3,(b-t)/.8),0,1)*(k>0 or True)
    if k<4: c=6*k+4.6; d=6*k+7.0; tw+=np.clip(np.minimum((t-c)/.5,(d-t)/.6),0,1)
tw=np.clip(tw,0,1); tw[t>=27]=0
trainmix=train*(1-.55*tw)+wet*.9*tw
# --- BGM: dark synthwave, 96 bpm, A minor -> brighter finish
BPM=96; beat=60/BPM; bar=beat*4
def saw(f,tt): return 2*((f*tt)%1)-1
def note(f,t0,dur,amp,cut=1500,atk=.05,rel=.4,detune=True):
    out=np.zeros(N); i0=int(t0*SR); n=int((dur+rel)*SR); n=min(n,N-i0)
    if n<=0: return out
    tt=np.arange(n)/SR
    w=saw(f,tt)+(saw(f*1.006,tt)+saw(f*.994,tt) if detune else 0)
    e=np.minimum(1,tt/atk)*np.where(tt<dur,1,np.exp(-(tt-dur)/rel*5))
    out[i0:i0+n]=lp(w,cut,2)*e*amp; return out
mid=lambda m:440*2**((m-69)/12)
chords=[[57,60,64],[53,57,60],[48,55,60],[55,59,62]]   # Am F C G
chords2=[[53,57,60],[48,52,55],[55,59,62],[48,52,55]]  # F C G C (warmer)
bgm=np.zeros(N)
pad=np.zeros(N)
for b in range(12):
    t0=b*bar
    if t0>=D: break
    sect=0 if t0<10 else (1 if t0<20 else 2)
    ch=(chords if sect<2 else chords2)[b%4] if t0<27.4 else [48,52,55]
    cut=[700,1300,2200][sect]
    for m in ch: pad+=note(mid(m),t0,bar*(1 if t0<27.4 else 3),.05,cut,atk=.4,rel=.8)
    root=ch[0]-12
    for q in range(4):
        tq=t0+q*beat
        if tq>=D-.2: continue
        # sub-bass pulse
        amp=[.0,.55,.8][sect] if q%2==0 or sect>0 else .35
        amp=max(amp,.3) if sect==0 else amp
        tt=np.arange(int(.5*SR))/SR; i0=int(tq*SR); n=min(len(tt),N-i0)
        bgm[i0:i0+n]+=np.sin(2*np.pi*mid(root)*tt[:n])*np.exp(-tt[:n]*4.5)*amp*.35
        if sect>=1:
            for e8 in range(2):
                te=tq+e8*beat/2
                hh=int(.05*SR); i1=int(te*SR); n1=min(hh,N-i1)
                if n1>0: bgm[i1:i1+n1]+=hp(noise(hh),6000)[:n1]*np.exp(-np.arange(n1)/(.012*SR))*(.05 if sect==1 else .035)*(1 if e8==0 else .6)
    if sect>=1 and t0<27.4:
        for k16 in range(16):
            tn=t0+k16*beat/4; m=ch[[0,1,2,1][k16%4]]+(12 if sect==1 else 24)
            pad+=note(mid(m),tn,beat/4*.9,.018 if sect==1 else .022,2500+k16*80,atk=.005,rel=.12,detune=False)
# riser into section 2 and 3
for r0 in (8.0,18.0):
    e=np.clip((t-r0)/2.0,0,1)*(t<r0+2.0)
    pad+=hp(noise(),1500)*e**2*.06
# final tail (decay) and mix
tailfade=np.clip((D-t)/1.8,0,1)**1.2
bgm=(lp(pad,6000)+bgm)*tailfade
bgm=bgm/np.max(np.abs(bgm))*.55
# light echo on pad for space
bgm+=np.concatenate([np.zeros(int(.375*SR)),bgm[:-int(.375*SR)]])*.25
mono=amb*.6+trainmix*1.0+doors+pa*.6+brake+open_+fxs
mono=mono*1.0+bgm*.9
# stereo: pans for passes
L=mono.copy(); R=mono.copy()
pn=sum(np.exp(-((t-(6*k+4.45))/.9)**2) for k in (0,1,3)); L+=passes*(1-pn*.6)*0+passes*.8; R+=passes*(.4+.5*pn)
fade=np.minimum(1,t/.05)*np.minimum(1,(D-t)/1.0)
st=np.stack([L,R],1)*fade[:,None]; st/=np.max(np.abs(st))*1.05
wavfile.write('sfx2.wav',SR,(st*32767).astype(np.int16)); print('ok')
