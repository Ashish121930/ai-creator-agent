"""small synthesized sound effects, 48 kHz mono float"""
import numpy as np
from scipy.signal import butter,sosfilt,sosfiltfilt
SR=48000; R=np.random.default_rng(7)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a/(SR/2),min(.99,b/(SR/2))],'band',output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x)
def n(d): return R.standard_normal(int(d*SR))
def t(d): return np.arange(int(d*SR))/SR
def nz(x): return x/(np.abs(x).max()+1e-9)
def fade(x,a=.01,b=.05):
    a=min(a,len(x)/SR*.4); b=min(b,len(x)/SR*.4)
    x=x.copy(); a=int(a*SR); b=int(b*SR); x[:a]*=np.linspace(0,1,a); x[-b:]*=np.linspace(1,0,b); return x
def whoosh(d=.5,lo=250,hi=2600):
    T=t(d); x=n(d); o=np.zeros_like(x); N=12
    for i in range(N):
        c=lo*(hi/lo)**(i/(N-1)); w=np.exp(-((T/d-(.15+.55*i/(N-1)))/.18)**2); o+=bp(x,c*.8,c*1.25)*w
    return nz(o*np.sin(np.pi*T/d)**1.2)
def pop(f=420): T=t(.12); return nz(np.sin(2*np.pi*(f*T+900*T*T))*np.exp(-T*42))
def tick(f=3200,d=.05): T=t(d); return nz(bp(n(d),f*.6,f*1.6)*np.exp(-T*170)+.5*np.sin(2*np.pi*f*T)*np.exp(-T*140))
def clack(f=1500): T=t(.16); return nz(bp(n(.16),700,6000)*np.exp(-T*95)+.7*np.sin(2*np.pi*f*T)*np.exp(-T*60)+.8*np.sin(2*np.pi*190*T)*np.exp(-T*38))
def thunk(f=88): T=t(.45); return nz(np.sin(2*np.pi*(f*T-30*T*T))*np.exp(-T*12)+.25*lp(n(.45),700)*np.exp(-T*30))
def metal(fs=(880,1370,2210,3260),d=.7,k=7): T=t(d); return nz(sum(np.sin(2*np.pi*f*T+i)*np.exp(-T*(k+2.5*i))/(1+.5*i) for i,f in enumerate(fs))+.3*hp(n(d),3000)*np.exp(-T*90))
def boing(f=170): T=t(.6); return nz(np.sin(2*np.pi*f*T+3.2*np.sin(2*np.pi*22*T)*np.exp(-T*5))*np.exp(-T*7))
def hiss(d,a=1800,b=8000): return fade(nz(bp(n(d),a,b)),.08,.15)
def liquid(d,rate=34,lo=280,hi=900,rush=.35):
    o=np.zeros(int(d*SR)+SR); k=int(d*rate)
    for _ in range(k):
        s=int(R.uniform(0,d)*SR); L=R.uniform(.03,.11); T=t(L); f=R.uniform(lo,hi); x=np.sin(2*np.pi*(f*T+f*R.uniform(1.5,5)*T*T))*np.exp(-T*R.uniform(25,55))*np.sin(np.pi*np.minimum(1,T/.008)/2)*R.uniform(.2,1); o[s:s+len(x)]+=x
    o=o[:int(d*SR)]; return fade(nz(nz(o)+rush*nz(bp(n(d),350,1600))),.08,.12)
def splash(d=.7): T=t(d); return nz(bp(n(d),500,6500)*np.exp(-T*8)*np.minimum(1,T/.015)+.6*liquid(d,60,400,1600,0)*np.exp(-T*3))
def rumble(d,f=90): return fade(nz(lp(n(d),f,3)),.2,.3)
def glass(): 
    T=t(.9); o=np.zeros(len(T))
    for i in range(26): s=int(R.uniform(0,.16)**1.4*SR); f=R.uniform(2600,9500); L=len(T)-s; o[s:]+=np.sin(2*np.pi*f*T[:L]+i)*np.exp(-T[:L]*R.uniform(14,50))*R.uniform(.3,1)
    return nz(o+1.1*nz(hp(n(.9),2500)*np.exp(-T*55)))
def beep(f=3100,on=.5,k=1,off=.18): T=t(on); x=fade(np.sign(np.sin(2*np.pi*f*T))*.5+np.sin(2*np.pi*f*T),.004,.01); g=np.zeros(int(off*SR)); return nz(np.concatenate([np.r_[x,g] for _ in range(k)]))
def buzz(d,f=120): T=t(d); return fade(nz(sum(np.sin(2*np.pi*f*h*T)/h for h in(1,2,3,5,7))+.2*n(d)),.03,.05)
def flame(d): x=lp(n(d),420,2); m=1+.6*nz(lp(n(d),7,2)); return fade(nz(x*m+.12*bp(n(d),1500,5000)*(R.random(int(d*SR))>.9993).cumsum()%2),.1,.2)
def ding(f=1320): T=t(1.1); return nz(np.sin(2*np.pi*f*T)*np.exp(-T*4.5)+.4*np.sin(2*np.pi*f*2.01*T)*np.exp(-T*7))
def roar(d): return fade(nz(lp(n(d),260,2)*1.4+.35*bp(n(d),500,2400)),.25,.35)
class Mix:
    def __init__(s,d): s.d=d; s.x=np.zeros(int((d+2)*SR))
    def add(s,at,snd,g=.3): i=int(at*SR); L=min(len(snd),len(s.x)-i); s.x[i:i+L]+=snd[:L]*g; return s
