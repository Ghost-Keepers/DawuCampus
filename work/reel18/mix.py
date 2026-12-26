from pathlib import Path
import wave,numpy as np,os
os.chdir(Path(__file__).resolve().parent)
rate=48000
def read(p):
 with wave.open(str(next(Path().glob(p)))) as f:
  assert f.getframerate()==rate and f.getnchannels()==2
  return np.frombuffer(f.readframes(f.getnframes()),'<i2').astype('f').reshape(-1,2)/32768
score=read('music-80s*.wav')
air=read('music-16s*.wav')
fx=np.zeros_like(score)
def layer(at,a,b,level,fade,tempo=1,pan=0,foot=False):
 raw=air[round(rate*a):round(rate*b)]
 n=int(len(raw)/tempo)
 u=np.linspace(0,len(raw)-1,n)
 seg=np.stack([np.interp(u,np.arange(len(raw)),ch) for ch in raw.T],axis=1)
 if foot:
  v=np.fft.rfftfreq(n,1/rate)
  filt=np.minimum(1,(v/105)**2)/(1+(v/1250)**2)
  seg=np.fft.irfft(np.fft.rfft(seg,axis=0)*filt[:,None],n=n,axis=0)
 w=np.arange(n)
 seg*=np.sin(np.minimum(1,np.minimum(w,n-w-1)/(fade*rate))*np.pi/2)[:,None]**2
 seg*=10**(level/20)/np.max(np.abs(seg))
 off=round(at*rate)
 fx[off:off+n]+=seg*np.array([1-pan,1+pan])
for t,l,r in [(0,-33,1),(10,-30,1.11),(22.8,-31,.91),(36.7,-29,1.06),(50.25,-32,1.2),(66.4,-31,.95),(73,-31,1.16)]:
 layer(t,12,15.99,l,.57,r)
for t in (4.7,9.1,23.25,30.1,36.1,49.3,65.2,72.95):
 layer(t,0,3.5,-36,.62,.98)
for a,b,vol in [(5,9,-26.5),(9,14,-27),(23,28,-27),(30,33,-28),(36,41,-28),(41,43,-27),(49,54,-29),(65,70,-27),(73,76,-28)]:
 for j,t in enumerate(np.arange(a+.27,b-.11,1/1.93)):
  if j%2:layer(t-.10,2.62,2.90,vol-1.2,.065,.91+.047*(j%3),.105,True)
  else:layer(t-.10,3.52,3.774,vol-.25*(j%5),.057,.88+.04*(j%3),-.105,True)
mix=score+fx
print('Mix peak',20*np.log10(abs(mix).max()))
with wave.open('soundtrack.wav','wb') as w:
 w.setparams((2,2,rate,len(mix),'NONE','NONE'))
 w.writeframes(np.rint(mix.clip(-.999,.999)*32767).astype('<i2').tobytes())

