"""Mix the original three-minute cue with the outdoor air and birds only."""
from pathlib import Path
import os,numpy as np,wave
os.chdir(Path(__file__).parent.resolve())
def read(p):
 with wave.open(str(p)) as w:
  assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(48000,2,2)
  return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype('f')/32768
m=read(next(Path().glob('music-180s-*.wav')))
a=read(next(Path('../reel18').glob('music-16s-*.wav')))
amb=np.zeros_like(m)
def place(t,src,tempo,peak,fade,flip):
 n=int(len(src)/tempo)
 pos=np.arange(n)*tempo
 s=np.stack([np.interp(pos,np.arange(len(src)),q) for q in src.T],1)
 j=np.arange(n)
 s*=np.sin(np.minimum(1,np.minimum(j,n-1-j)/(48000*fade))*np.pi/2)[:,None]**2
 s*=10**(peak/20)/np.max(np.abs(s))
 k=round(t*48000)
 amb[k:k+n]+=s[:,::-1] if flip else s
for t,p,r in [(1,-38,.97),(16,-34,1.21),(34.2,-32,.94),(48.4,-35,1.16),(69,-32,1.04),(78,-36,.91),(151.2,-34,1.12),(158.1,-37,.89)]:
 place(t,a[12*48000:],r,p,.83,r>1)
# Preserve the long quiet notes and the end of the original recording.
v=m*10**(13.2/20)+amb
knee=.72
v=np.sign(v)*(np.minimum(abs(v),knee)+.15*np.tanh(np.maximum(0,abs(v)-knee)/.15))
v[-48000:]*=np.linspace(1,0,48000)[:,None]
with wave.open('mix.wav','wb') as w:
 w.setparams((2,2,48000,len(v),'NONE','NONE'))
 w.writeframes(np.rint(v*32767).astype('<i2').tobytes())
print(len(v)/48000,20*np.log10(abs(v).max()))
