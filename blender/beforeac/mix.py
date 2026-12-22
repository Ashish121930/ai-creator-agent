import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=60.0;N=int(SR*D);r=np.random.default_rng(4);t=np.arange(N)/SR
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'bandpass',fs=SR,output='sos'),x); lp=lambda x,a:sosfilt(butter(2,a,fs=SR,output='sos'),x); hp=lambda x,a:sosfilt(butter(2,a,'highpass',fs=SR,output='sos'),x)
L=np.zeros((N,2)); M=np.zeros((N,2))
def add(B,x,t0,g=1,pan=0):
    i=int(t0*SR); x=x[:max(0,N-i)]; B[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.41; B[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.41
def seg(x,a,b,f=.35): e=np.clip((t-a+f/2)/f,0,1)*np.clip((b+f/2-t)/f,0,1); return x*e
no=lambda:r.normal(size=N)
def swell(f,p): return .6+.4*np.sin(2*np.pi*f*t+p)
def cr(): # crickets
    x=np.zeros(N)
    for f0,rt,p in((4200,2.3,0),(4700,2.9,1),(3900,1.9,2)): x+=np.sin(2*np.pi*f0*t)*(np.sin(2*np.pi*rt*t+p)>.2)*(.5+.5*np.sin(2*np.pi*31*t))
    return lp(x,7000)
night=bp(no(),60,420)*.10*swell(.11,0)+hp(cr(),2500)*.0035; wind=bp(no(),180,900)*swell(.17,1)
for a,b,g in((0,8.15,1),(15.3,24.4,1),(38.1,50.25,1),(53.25,60,1)): 
    s=seg(night,a,b); L[:,0]+=s*g; L[:,1]+=np.roll(s,700)*g
heat=lp(no(),160)*.22*swell(.4,0)+bp(no(),900,3000)*.012*(r.random(N)>.0); fire=np.zeros(N)
for _ in range(70): i=r.integers(int(8.4*SR),int(15*SR)); q=r.normal(size=240)*np.exp(-np.arange(240)/40); fire[i:i+240]+=q*r.uniform(.03,.16)
s=seg(heat,8.15,15.3)+fire; L+=s[:,None]
day=bp(no(),200,1500)*.035*swell(.2,0)
for _ in range(16):
    a=r.uniform(24.6,33.2); f=r.uniform(2800,4300); 
    for k in range(r.integers(2,5)): n=int(.07*SR); q=np.arange(n)/SR; add(L,np.sin(2*np.pi*(f*q+2500*q*q*r.choice([-1,1])*2))*np.hanning(n),a+k*.11,.022,r.uniform(-.8,.8))
L+=seg(day,24.4,33.95)[:,None]
def nb(d,a,b,at,g=1): n=int(d*SR); e=np.minimum(np.arange(n)/(at*SR),1)*np.exp(-np.arange(n)/(d*SR/4)); return bp(r.normal(size=n+2000),a,b)[2000:]*e*g
for a in(24.75,24.95,25.2): add(L,nb(1.0,250,1600,.25),a,.16,r.uniform(-.5,.5)); add(L,nb(.12,900,5000,.002),a+.75,.10)
add(L,nb(1.4,300,1200,.4),28.6,.16,.4); add(L,nb(.09,150,900,.002),29.85,.5,.4); add(L,nb(.9,700,2600,.3),29.8,.05,-.4)
add(L,nb(5,250,1400,2.0),29.2,.16,0)
for k in range(26): add(L,nb(.05+r.random()*.08,1800,9000,.002),34.2+r.random()*2.9,r.uniform(.03,.12),r.uniform(-.4,.4))
for k in range(9): add(L,nb(.16,90,420,.003),34.0+k*.45,.30,.3); add(L,nb(.06,1500,4500,.002),34.18+k*.45,.05,.3)
# gate: creak + iron clang
n=int(1.9*SR); q=np.arange(n)/SR; ph=np.cumsum(330+90*np.sin(q*2.1)+25*np.sin(q*19))/SR; add(L,bp(np.sign(np.sin(2*np.pi*ph))*(.4+.6*np.sin(2*np.pi*13*q)**2),500,2600)*np.hanning(n),38.25,.022,0)
n=int(2.6*SR); q=np.arange(n)/SR; cl=sum(a*np.sin(2*np.pi*f*q)*np.exp(-q*d) for f,a,d in((178,1,2.6),(411,.7,3.5),(733,.5,4.5),(1187,.35,6),(2113,.2,9))); add(L,cl,40.02,.13); add(L,nb(.1,100,2500,.001),40.02,.6)
for a,b,hz_ in((45.05,48.1,3.6),(50.3,53.2,3.6)):
    k=a
    while k<b: add(L,nb(.10,70,380 if a<50 else 520,.004),k+r.uniform(-.03,.03),.24,r.uniform(-.3,.3)); k+=1/hz_
water=bp(no(),250,1400)*(.35+.65*np.clip(np.sin(2*np.pi*.42*t)+.5*np.sin(2*np.pi*.27*t+1),0,2))*.06; L+=seg(water+night*.6,50.25,53.25)[:,None]
n=int(1.4*SR);q=np.arange(n)/SR; add(L,bp(np.sign(np.sin(2*np.pi*np.cumsum(110+20*np.sin(q*4))/SR)),200,900)*np.hanning(n),51.2,.02,.6)
for a in np.sort(r.uniform(15.75,19.0,17)): add(L,nb(.22,500,3500,.01),a,.035,r.uniform(-.8,.8))
add(L,nb(1.6,400,2600,.5),55.75,.12,.3); L[:,0]+=seg(wind,54.8,60,1.2)*.055; L[:,1]+=np.roll(seg(wind,54.8,60,1.2),900)*.055
# music: soft felt piano + warm pad
f0=lambda m:440*2**((m-69)/12)
def pad(ms,a,b,g):
    n=int((b-a+2.5)*SR);q=np.arange(n)/SR;e=np.minimum(q/1.6,1)*np.minimum((n/SR-q)/2.4,1)
    for k,m in enumerate(ms):
        for dt,p in((-.12,-.6),(.0,0),(.13,.6)):
            f=f0(m+dt*.6); x=sum(np.sin(2*np.pi*f*h*q+k+h)/h**1.9 for h in range(1,7)); add(M,x*e*(.9+.1*np.sin(2*np.pi*.2*q+k)),a,g/len(ms),p)
def key(m,a,g=.1,pan=0):
    n=int(3.2*SR);q=np.arange(n)/SR;f=f0(m); x=sum(np.sin(2*np.pi*f*h*(1+.0004*h*h)*q)*np.exp(-q*(1.3+.9*h))/h**1.5 for h in range(1,8)); x*=np.minimum(q/.006,1); add(M,x,a,g,pan)
CH=[((45,52,57,60),0,4.1),((41,48,57,60),4.1,8.15),((38,45,53,57),8.15,11.9),((40,47,52,56),11.9,15.3),((45,52,57,60),15.3,20.0),((41,48,53,57),20.0,24.4),((48,55,60,64),24.4,28.1),((43,50,59,62),28.1,31.3),((41,48,57,60),31.3,33.95),((38,45,53,57),33.95,38.1),((45,52,57,60),38.1,41.6),((40,47,52,55),41.6,45.05),((41,48,57,60),45.05,48.15),((43,50,55,59),48.15,50.4),((45,52,57,60),50.4,53.3),((38,45,50,53),53.3,58.2)]
for ms,a,b in CH: pad(ms,a,b,.13); add(M,(lambda q:np.sin(2*np.pi*f0(ms[0]-12)*q)*np.minimum(q/.02,1)*np.exp(-q*.8))(np.arange(int(3*SR))/SR),a,.10)
beat=.70
for ms,a,b in CH:
    k=0;x=a
    while x<b-.3: key(ms[[1,3,2,3,0,2][k%6]]+12,x,(.075 if 24<a<33.9 else .055)*(1.15 if k%3==0 else .8),[-.3,.3,.1][k%3]); x+=beat; k+=1
ir=r.normal(size=(int(2.6*SR),2))*np.exp(-np.arange(int(2.6*SR))/SR*2.4)[:,None]; ir=np.stack([lp(ir[:,i],3800) for i in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
M=M*.8+.45*np.stack([fftconvolve(M[:,i],ir[:,i])[:N] for i in(0,1)],1); L=L+.16*np.stack([fftconvolve(L[:,i],ir[:,i])[:N] for i in(0,1)],1)
raw=subprocess.run('ffmpeg -v error -i voice.mp3 -af highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120 -f f32le -ar 48000 -ac 1 -'.split(' '),capture_output=True).stdout
v=np.frombuffer(raw,np.float32).astype(float); V=np.zeros(N); V[:len(v)]=v[:N]; V/=np.sqrt((V[np.abs(V)>.02]**2).mean()); 
env=lp(np.abs(V),3.0); duck=1-.45*np.clip(env/.5,0,1)
M/=np.sqrt((M**2).mean()); L/=np.sqrt((L**2).mean()); mix=V[:,None]*.16+M*.030*duck[:,None]+L*.030*(1-.25*np.clip(env/.5,0,1))[:,None]
mix*=np.clip((60-t)/1.4,0,1)[:,None]; mix/=np.abs(mix).max()*1.05; wavfile.write('mix.wav',SR,(mix*32767).astype(np.int16))
