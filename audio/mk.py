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
    u=np.clip((tau-2.0)/3.5,0,1); dv=np.where(tau<=1.7,1,1-3*u**2+2*u**3)
    v=np.where(s5,np.where(tau>=5.5,0,dv),v); return v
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
    x+=v[i]*66/25*(1/200)
    if x>=1:
        x-=1
        for off,g in ((0,1.0),(int(.07*SR),.6)):
            j=i+off; n=min(int(.12*SR),N-j)
            if n>0: clk[j:j+n]+=lp(bp(noise(n),80,700),500)*np.exp(-np.arange(n)/(.03*SR))*(.22*v[i]*g)
# 3 doors
def beeps(t0): return sum(tone(2200,t0+k*.22,.12,.18) for k in range(3))
def hiss(t0,d,a=.35): return hp(noise(),2500)*env(t0,.02,d)*a
def thump(t0): return lp(noise(),90)*env(t0,.03,.25)*.5+tone(60,t0,.4,.25,.15)
doors=beeps(.2)+hiss(1.0,.6)+thump(1.5)+thump(1.65)*.7
doors+=tone(880,.0,.5,.0)  # placeholder
chime=lambda t0:tone(659,t0,.5,.25,.25)+tone(523,t0+.35,.8,.25,.4)
pa=chime(.1)+chime(25.2)
brake=bp(noise(),1800,3600)*np.clip((t-26.5)/1.2,0,1)*(t<29.4)*np.exp(-np.clip(t-28.4,0,9)*1.5)*.1*(0.3+0.7*(v<.7))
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
mono=amb*.6+whine+rumble+clk+doors+pa*.6+brake+open_+tun+fxs
# stereo: pans for passes
L=mono.copy(); R=mono.copy()
pn=sum(np.exp(-((t-(6*k+4.45))/.9)**2) for k in (0,1,3)); L+=passes*(1-pn*.6)*0+passes*.8; R+=passes*(.4+.5*pn)
fade=np.minimum(1,t/.05)*np.minimum(1,(D-t)/.3)
st=np.stack([L,R],1)*fade[:,None]; st/=np.max(np.abs(st))*1.05
np.save('sfxmix.npy',st); wavfile.write('sfx.wav',SR,(st*32767).astype(np.int16)); print('ok')
