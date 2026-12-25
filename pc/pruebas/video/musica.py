import numpy as np, wave, sys
R=44100; D=float(sys.argv[1]); N=int(R*(D+1)); bpm=96; b=60/bpm; rng=np.random.default_rng(7); L=np.zeros(N); Rr=np.zeros(N)
f=lambda n:440*2**((n-69)/12)
def pon(t,s,v,p=0.0):
    i=int(t*R)
    if i>=N: return
    s=s[:N-i]; L[i:i+len(s)]+=s*v*np.cos((p+1)*np.pi/4)*1.2; Rr[i:i+len(s)]+=s*v*np.sin((p+1)*np.pi/4)*1.2
def env(n,a,d): t=np.arange(n)/R; return np.minimum(1,t/a)*np.minimum(1,(n/R-t)/d).clip(0)
def pad(n,d):
    t=np.arange(int(d*R))/R; s=sum(np.sin(2*np.pi*f(n)*k*(1+q)*t+rng.random()*6)*g for q in(-.0022,0,.0025) for k,g in((1,1),(2,.32),(3,.12),(4,.04))); return s*env(len(t),.9,1.1)
def pluck(n):
    t=np.arange(int(1.5*R))/R; return (np.sin(2*np.pi*f(n)*t)+.45*np.sin(4*np.pi*f(n)*t)*np.exp(-t*6)+.18*np.sin(6*np.pi*f(n)*t)*np.exp(-t*11))*np.exp(-t*3.6)*np.minimum(1,t/.004)
def kick(): t=np.arange(int(.32*R))/R; return np.sin(2*np.pi*(48*t+26*(1-np.exp(-t*26))/9))*np.exp(-t*11)
def hat(): t=np.arange(int(.06*R))/R; x=rng.standard_normal(len(t)); return np.diff(x,prepend=0)*np.exp(-t*75)
def palma(): t=np.arange(int(.2*R))/R; x=rng.standard_normal(len(t)); return np.convolve(np.diff(x,prepend=0),np.ones(5)/5,'same')*np.exp(-t*24)
AC=[(50,[62,66,69,73]),(47,[59,62,66,69]),(43,[59,62,67,71]),(45,[57,61,64,71])]; mel=[78,76,73,74,76,69,71,73]
bar=4*b; nb=int(D/bar)+1; K,H,C=kick(),hat(),palma()
for k in range(nb):
    t=k*bar; ba,ac=AC[k%4]; ult=t>D-2*bar
    for j,n in enumerate(ac): pon(t,pad(n,bar+1.0),.03,(-.5,.5,-.2,.2)[j])
    tt=np.arange(int(bar*R))/R; pon(t,(np.sin(2*np.pi*f(ba-12)*tt)+.25*np.sin(2*np.pi*f(ba)*tt))*env(len(tt),.03,.3),.13)
    if k>=1:
        o=ac+[ac[1]+12,ac[2]+12]; pa=[0,2,3,1,4,2,5,3]
        for i in range(8): pon(t+i*b/2+(b*.03 if i%2 else 0),pluck(o[pa[(i+k)%8]]+12*(k%8>=4 and i%4==0)),.062*(1 if i%2==0 else .7),.6*np.sin(i*1.7+k))
    if k>=2 and not ult:
        for i in range(4): pon(t+i*b,K,.34 if i%2==0 else .24)
        for i in range(8): pon(t+i*b/2+b*.02,H,.028 if i%2 else .014,.3)
        for i in (1,3): pon(t+i*b,C,.07,-.1)
    if k>=6 and k%2==0 and not ult:
        for i in range(4): pon(t+i*b*1.5,pluck(mel[(k//2*4+i)%8]),.075,.15)
# eco y sala
for X in(L,Rr):
    d=int(b*.75*R); X[d:]+=X[:-d]*.24
r=np.zeros((2,int(1.8*R))); te=np.arange(r.shape[1])/R; r=rng.standard_normal(r.shape)*np.exp(-te*3.4); r=np.array([np.convolve(q,np.ones(9)/9,'same') for q in r])
from scipy.signal import fftconvolve
S=np.stack([X+fftconvolve(X,q)[:N]*.018 for X,q in((L,r[0]),(Rr,r[1]))]); S=np.tanh(S/np.abs(S).max()*1.5)*.8; n=int(D*R); S=S[:,:n]; fa=int(3.2*R); S[:,-fa:]*=np.linspace(1,0,fa)**1.4
w=wave.open("musica.wav","wb"); w.setparams((2,2,R,0,"NONE","")); w.writeframes((S.T*32000).astype("<i2").tobytes()); print("rms",np.sqrt((S**2).mean()),"pico",np.abs(S).max())
