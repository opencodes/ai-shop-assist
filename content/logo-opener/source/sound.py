"""Original synthesised sound for the opener. python3 sound.py OUT.wav"""
import sys,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
R=48000;N=int(R*4);rng=np.random.default_rng(4);mix=np.zeros((N,2))
def add(x,t,g=1,pan=0):
    i=int(t*R);x=x[:N-i];mix[i:i+len(x)]+=np.outer(x,[g*np.sqrt((1-pan)/2),g*np.sqrt((1+pan)/2)])
def mallet(f,d=1.4,dec=5):
    t=np.arange(int(d*R))/R
    return (np.sin(2*np.pi*f*t)*np.exp(-dec*t)+.35*np.sin(2*np.pi*3.93*f*t)*np.exp(-22*t)+.12*np.sin(2*np.pi*9.2*f*t)*np.exp(-50*t))*np.minimum(1,t/.002)
def thump(f=70):
    t=np.arange(int(.45*R))/R;return np.sin(2*np.pi*(f*t+18*(1-np.exp(-18*t))/18))*np.exp(-9*t)*np.minimum(1,t/.003)
def whoosh(d,peak,lo,hi):
    n=int(d*R);x=rng.standard_normal(n);t=np.arange(n)/n;out=np.zeros(n);B=8
    for b in range(B):                                   # band sweeps upward by crossfading fixed bands
        c=lo*(hi/lo)**(b/(B-1));y=sosfilt(butter(2,[c*.75,c*1.33],'band',fs=R,output='sos'),x)
        out+=y/np.std(y)*np.exp(-((t*(B-1)-b)/1.1)**2)
    return out*np.where(t<peak,(t/peak)**2,((1-t)/(1-peak))**1.6)
C,E,Gn,A,D=523.25,659.26,783.99,880,587.33
add(mallet(C),.10,.55,.15);add(thump(90),.10,.4)         # small block
add(mallet(Gn),.36,.6,-.15);add(thump(65),.36,.55)       # tall bar
add(whoosh(1.0,.55,250,3500),.75,.13)                    # field closes to the tile
add(thump(55),1.36,.6)
for i,f in enumerate([C,D,E,Gn,A,2*C]):add(mallet(f,.9,8),1.6+i*.075,.2,-.4+i*.16)   # letters
t=np.arange(N-int(1.4*R))/R                              # soft chord underneath
for k,f in enumerate([C/4,C/2,Gn/2,E,2*D]):
    for det,pn in((.998,-.6),(1.002,.6)):add(np.sin(2*np.pi*f*det*t+k)*(1-np.exp(-3*t))*np.exp(-.55*t),1.4,.085/(1+.25*k),pn)
for f,g in((2*C,.5),(4*C,.16),(2*Gn,.2)):add(mallet(f,1.6,3),2.5,g,.25)             # dot lands on the i
n=int(1.3*R);ir=rng.standard_normal((n,2))*np.exp(-5*np.arange(n)/R)[:,None];ir/=np.sqrt((ir**2).sum(0))
hp=sosfilt(butter(2,300,'high',fs=R,output='sos'),mix,axis=0)
mix+=.22*np.stack([fftconvolve(hp[:,c],ir[:,c])[:N] for c in(0,1)],1)
f=int(.7*R);mix[-f:]*=(np.cos(np.linspace(0,np.pi,f))[:,None]+1)/2
mix*=10**(-2.5/20)/np.abs(mix).max()
wavfile.write(sys.argv[1],R,(mix*32767).astype(np.int16))
