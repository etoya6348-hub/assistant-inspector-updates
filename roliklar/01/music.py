import numpy as np, wave
SR=44100; DUR=55.0; N=int(SR*DUR)
out=np.zeros(N)
def note(f,t0,d,amp):
    n=int(d*SR); t=np.arange(n)/SR
    w=sum(a*np.sin(2*np.pi*f*k*t) for k,a in [(1,1),(2,.35),(3,.12),(4,.05)])
    env=np.minimum(t/0.008,1)*np.exp(-t*2.2)
    i=int(t0*SR); j=min(N,i+n); out[i:j]+=amp*(w*env)[:j-i]
def m(n): return 440*2**((n-69)/12)
bpm=68; beat=60/bpm; bar=4*beat
# C - G/B - Am - F  (soft, hopeful)
prog=[(48,[60,64,67,72]),(47,[59,62,67,71]),(45,[57,60,64,69]),(41,[57,60,65,69])]
melody=[76,74,72,71, 74,72,71,67, 72,71,69,67, 69,67,65,64]
t=1.0; bi=0
while t<DUR-3:
    bassn,ch=prog[bi%4]
    note(m(bassn),t,4,0.22); note(m(bassn+12),t,4,0.08)
    for k in range(8):
        note(m(ch[[0,1,2,3,2,1,2,1][k]]),t+k*beat/2,1.6,0.07)
    if bi>=2 and bi%2==0:
        for k in range(4):
            note(m(melody[(bi//2*4+k)%16]),t+k*beat,2.2,0.10)
    t+=bar; bi+=1
# reverb: convolve with decaying noise IR
rng=np.random.default_rng(1); L=int(2.2*SR)
ir=rng.standard_normal(L)*np.exp(-np.arange(L)/SR*3.0); ir[0]=1
nfft=1<<int(np.ceil(np.log2(N+L)))
wet=np.fft.irfft(np.fft.rfft(out,nfft)*np.fft.rfft(ir,nfft),nfft)[:N]
wet/=np.max(np.abs(wet))+1e-9; dry=out/np.max(np.abs(out))
mix=0.65*dry+0.35*wet
fi=np.minimum(np.arange(N)/(1.5*SR),1); fo=np.clip((DUR-np.arange(N)/SR)/3.0,0,1)
mix*=fi*fo; mix=mix/np.max(np.abs(mix))*0.45
st=np.stack([mix,np.roll(mix,int(0.012*SR))*0.95],1)
with wave.open('music.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype('<i2').tobytes())
print('ok')
