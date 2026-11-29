# Music for video 2: calm minor strings (0-41s) -> warm major piano (41-62s), chime at rule card (54.3s)
import numpy as np, wave
SR=44100; DUR=62.0; N=int(SR*DUR); out=np.zeros(N)
def m(n): return 440*2**((n-69)/12)
def add(sig,t0):
    i=int(t0*SR); j=min(N,i+len(sig)); out[i:j]+=sig[:j-i]
def piano(f,d,amp):
    t=np.arange(int(d*SR))/SR
    w=sum(a*np.sin(2*np.pi*f*k*t) for k,a in [(1,1),(2,.35),(3,.12),(4,.05)])
    return amp*w*np.minimum(t/0.008,1)*np.exp(-t*2.2)
def strings(f,d,amp):
    t=np.arange(int(d*SR))/SR; vib=1+0.004*np.sin(2*np.pi*5*t)
    ph=2*np.pi*np.cumsum(f*vib)/SR
    w=sum(np.sin(k*ph)/k for k in range(1,7))
    env=np.minimum(t/1.2,1)*np.minimum((d-t)/1.2,1)
    return amp*w*env
def bell(f,amp):
    t=np.arange(int(3*SR))/SR
    w=sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*dk) for r,a,dk in [(1,1,1.6),(2.76,.4,2.5),(5.4,.2,4),(8.9,.08,6)])
    return amp*w
bar=60/62*4
# Section A: Am - F - C - E (minor, calm), strings + soft low piano
progA=[(45,[57,60,64]),(41,[57,60,65]),(48,[55,60,64]),(40,[56,59,64])]
t=0.8;i=0
while t<40.5:
    b,ch=progA[i%4]
    add(strings(m(b),bar+0.6,0.20),t); add(strings(m(b+12),bar+0.6,0.07),t)
    for k,n in enumerate(ch): add(strings(m(n),bar+0.6,0.045),t)
    if i>=2: add(piano(m(ch[-1]+12),2.5,0.05),t+bar/2)
    t+=bar;i+=1
# Section B: C - G/B - Am - F warm piano arpeggios
progB=[(48,[60,64,67,72]),(47,[59,62,67,71]),(45,[57,60,64,69]),(41,[57,60,65,69])]
beat=bar/4; t=41.0;i=0
while t<DUR-2.5:
    b,ch=progB[i%4]
    add(piano(m(b),4,0.22),t); add(strings(m(b),bar,0.06),t)
    for k in range(8): add(piano(m(ch[[0,1,2,3,2,1,2,1][k]]),1.6,0.07),t+k*beat/2)
    t+=bar;i+=1
add(bell(m(84),0.18),54.3); add(bell(m(91),0.10),54.32)
rng=np.random.default_rng(2);L=int(2.4*SR);ir=rng.standard_normal(L)*np.exp(-np.arange(L)/SR*2.8);ir[0]=1
nf=1<<int(np.ceil(np.log2(N+L)));wet=np.fft.irfft(np.fft.rfft(out,nf)*np.fft.rfft(ir,nf),nf)[:N]
mix=0.65*out/np.abs(out).max()+0.35*wet/np.abs(wet).max()
tt=np.arange(N)/SR; mix*=np.minimum(tt/1.5,1)*np.clip((DUR-tt)/3,0,1); mix=mix/np.abs(mix).max()*0.45
st=np.stack([mix,np.roll(mix,int(.012*SR))*.95],1)
with wave.open('music.wav','wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype('<i2').tobytes())
print('ok')
