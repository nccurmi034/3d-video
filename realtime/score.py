"""Original 96 bpm score and rail ambience for Dawn."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt

sr=48000
t=np.arange(30*sr)/sr
mix=np.zeros((len(t),2))
rng=np.random.default_rng(46)
def note(at,key,level,pan,soft=False):
    start=round(at*sr)
    u=t[:min(len(t)-start,sr*5)]
    phase=2*np.pi*440*2**((key-69)/12)*u
    if soft:
        w=(np.sin(phase)+.48*np.sin(phase*1.003)+.13*np.sin(phase*2))*np.minimum(1,u/.63)*np.minimum(1,np.maximum(0,3.5-u))
    else:
        w=np.minimum(1,u/.009)*np.exp(-1.6*u)*(np.sin(phase)+.46*np.sin(2.002*phase)*np.exp(-u*3)+.18*np.sin(3.01*phase)*np.exp(-u*5))
    mix[start:start+len(u)]+=level*w[:,None]*np.sqrt([1-pan,pan])

chords=[[38,57,61,64,66],[33,52,59,61,64],[35,54,57,61,66],[31,50,57,59,62],
        [38,54,57,61,64],[40,55,59,62,66],[35,54,57,61,66],[33,52,57,59,64],
        [31,50,57,59,66],[33,52,57,61,64],[38,54,57,61,64],[38,57,61,64,69]]
for j,ch in enumerate(chords):
    for k,m in enumerate(ch):note(j*2.5,m,.078 if k==0 else .036,.28+.12*k,True)
    for k,b in enumerate([1,2,3,4,2,3,4,3]):
        if j<3 and k%2 or j==11 and k>2: continue
        note(j*2.5+k*.3125,ch[b]+12,.088 if k%2 else .125,.2+.6*rng.random())
    note(j*2.5,[78,76,73,71,69,71,73,76,78,81,76,74][j],.124,.56)
for delay,amp in ((.313,.21),(.469,.13),(.731,.08)):
    n=round(delay*sr)
    mix[n:]+=mix[:-n,::-1]*amp

def noise(low,high):
    x=sosfilt(butter(3,[low,high],fs=sr,btype='bandpass',output='sos'),rng.normal(size=len(t)))
    return x/x.std()
# Camera crosses the nose near 15.47 seconds.
rush=np.exp(-((t-15.47)/.52)**2)
proximity=np.interp(t,[0,4.8,5.3,9.8,10.2,13.8,14.2,15.5,17.8,18.3,24,29],[.7,1,.15,.16,.92,1,.11,.85,.78,.15,.75,0])
for side in [0,1]:
    rails=noise(54,192)*.054+noise(400,2600)*.011+noise(800,4800)*.025*np.exp(-((t*42%25-3)/.92)**2)
    mix[:,side]+=rails*proximity+noise(95,1260)*.112*rush*(1+(2*side-1)*np.tanh((t-15.47)*4)*.67)
mix*=np.clip(t/.25,0,1)[:,None]*np.clip((30-t)/2.15,0,1)[:,None]
mix=np.tanh(mix*1.38)
wavfile.write(Path(__file__).parent/'frames_dawn/dawn.wav',sr,(mix/mix.max(initial=np.abs(mix).max())*26900).astype(np.int16))
