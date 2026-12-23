import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=61.0;N=int(SR*D);r=np.random.default_rng(4);t=np.arange(N)/SR
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'bandpass',fs=SR,output='sos'),x); lp=lambda x,a:sosfilt(butter(2,a,fs=SR,output='sos'),x); hp=lambda x,a:sosfilt(butter(2,a,'highpass',fs=SR,output='sos'),x)
L=np.zeros((N,2)); M=np.zeros((N,2)); FX=np.zeros((N,2))
def add(B,x,t0,g=1,pan=0):
    i=int(t0*SR); x=x[:max(0,N-i)]; B[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.41; B[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.41
def env(*K): return np.interp(t,[k[0] for k in K],[k[1] for k in K])
no=lambda n=N:r.normal(size=n)
sw=lambda f,p:.55+.45*np.sin(2*np.pi*f*t+p)
def nb(d,a,b,at,g=1): n=int(d*SR); e=np.minimum(np.arange(n)/(at*SR),1)*np.exp(-np.arange(n)/(d*SR/4)); return bp(no(n+2000),a,b)[2000:]*e*g
# wind: outdoor howl (two gliding resonances) and a low indoor moan
def howl(seed,f0,f1):
    q=np.random.default_rng(seed); k=np.interp(t,np.linspace(0,D,28),q.uniform(f0,f1,28)); x=q.normal(size=N); y=np.zeros(N); B_=2048; 
    from numpy.fft import rfft,irfft
    w=np.hanning(B_); fr=np.fft.rfftfreq(B_,1/SR)
    for i in range(0,N-B_,B_//2): c=k[i]; y[i:i+B_]+=irfft(rfft(x[i:i+B_]*w)*np.exp(-((fr-c)/(c*.16))**2))
    return y
hw=howl(1,320,620)*.5+howl(2,520,1050)*.30; base=bp(no(),90,700)*.55
EW=env((0,.10),(8.7,.12),(9.2,.30),(17.9,.30),(18.1,1.),(24.4,1.),(24.7,.22),(30.9,.22),(31,1.05),(41.3,1.05),(45,.75),(47,.35),(51.2,.45),(51.35,.50),(54,.62),(57.38,.75),(57.44,.10),(58.22,.12),(58.27,1.5),(58.5,.9),(59.15,1.1),(59.45,4.6),(60.3,4.6),(61,3.5))
for ch,s in((0,0),(1,1500)): L[:,ch]+=np.roll((hw*sw(.13,ch)+base*sw(.09,1+ch)),s)*EW*.9
# fire
def fire(a,b,g,e=None):
    n=int((b-a)*SR); x=lp(no(n),150)*.9+bp(no(n),500,2600)*.05; 
    for _ in range(int((b-a)*16)): i=r.integers(0,max(1,n-900)); m=r.integers(60,700); x[i:i+m]+=r.normal(size=m)*np.exp(-np.arange(m)/(m/5))*r.uniform(.15,1.5)*(r.random()**2)
    f=np.minimum(np.minimum(np.arange(n)/(.08*SR),1),(n-np.arange(n))/(.12*SR)); add(L,x*f*(e(np.arange(n)/SR+a) if e else 1),a,g,.05)
fire(0,8.95,.55,lambda q:np.interp(q,[0,6.9,8.6],[1,1,.12])); fire(8.95,18.1,.05); fire(24.9,30.95,.42); fire(45.2,51.3,.40,lambda q:np.interp(q,[45,46.4,49,51.3],[.5,1.2,1,.3]))
# rakes in the ash
for i in range(2):
    k=0
    while 1:
        a=(np.pi*(2*k)-i*2.4)/1.9+.35; k+=1
        if a>8.6: break
        if a<0: continue
        n=int(1.15*SR); e=np.sin(np.pi*np.minimum(np.arange(n)/n,1))**1.3; add(FX,(bp(no(n),700,3800)*.5+bp(no(n),160,420)*.5)*e*(1+.4*np.sin(2*np.pi*23*np.arange(n)/SR)),a,.16,-.35+.7*(1-i))
n=int(2.3*SR); add(FX,hp(no(n),3000)*np.sin(np.pi*np.arange(n)/n)**.8,6.5,.045)
def thud(a,g,f=58,d=5.): n=int(1.8*SR);q=np.arange(n)/SR; add(FX,np.sin(2*np.pi*(f*q+16*np.exp(-q*18)/18*-1))*np.exp(-q*d),a,g); add(FX,nb(.35,40,240,.002),a,g*1.1)
# breath
def breath(a,g,p=0): add(FX,nb(1.1,500,2600,.22),a,g,p); add(FX,nb(.5,1200,5000,.18)[::-1],a-.62,g*.35,p)
for a,g in((10.0,.075),(12.6,.085),(15.5,.05),(29.6,.10)): breath(a,g)
for a in(11.0,11.12,11.22,11.35,16.2,16.31,16.45): add(FX,nb(.05,1500,5000,.002),a,.05)
# the river: groaning ice, the arches going one after another
for a in(18.3,19.0,19.7,20.4): 
    n=int(1.3*SR);q=np.arange(n)/SR;f=r.uniform(70,130); add(FX,bp(np.sign(np.sin(2*np.pi*np.cumsum(f+30*np.sin(q*5+a)+r.normal(size=n)*20)/SR)),80,900)*np.hanning(n),a,.10,r.uniform(-.6,.6))
for a in np.r_[18.9,19.5,20.35,20.62,20.8,r.uniform(20.7,23,9)]: add(FX,nb(.22,900,7000,.0008),a,.34,r.uniform(-.6,.6)); add(FX,nb(.30,120,700,.001),a,.30)
T0=20.3+.35
for o,p in zip((1.75,.95,.30,1.35,2.25),(-.6,-.3,0,.3,.6)):
    add(FX,nb(1.6,30,170,.10),T0+o,.95,p); 
    for k in range(26): add(FX,nb(r.uniform(.06,.22),120,1500,.002),T0+o+r.uniform(0,1.1),r.uniform(.05,.22),p+r.uniform(-.2,.2))
    add(FX,nb(1.9,300,5200,.16),T0+o+.85,.42,p); thud(T0+o+.9,.35,44)
# up through the ceiling
n=int(1.25*SR);q=np.arange(n)/n; add(FX,bp(no(n),200,2400)*np.sin(np.pi*q**1.6)**2,24.45,.30); thud(25.45,.16,66)
# castle doors: stone grinding, a refrigerator seal letting go, and its hum
add(FX,nb(.16,60,380,.004),41.52,.9); n=int(.20*SR);q=np.arange(n)/SR; add(FX,np.sin(2*np.pi*(180*q-300*q*q))*np.exp(-q*22),41.52,.35)
n=int(2.2*SR);q=np.arange(n)/SR; add(FX,(bp(no(n),45,260)*.9+bp(no(n),500,1500)*.12*(1+np.sin(2*np.pi*11*q)))*np.sin(np.pi*np.minimum(q/2.2,1))**.6,41.55,.50); thud(43.62,.30,50)
hum=(np.sin(2*np.pi*60*t)*.5+np.sin(2*np.pi*120*t)*.8+.35*np.sin(2*np.pi*180*t)+.12*np.sin(2*np.pi*360*t))*env((0,0),(42.1,0),(42.8,1),(45.0,1),(45.9,0),(61,0)); L+=hum[:,None]*.055; n=int(2.6*SR); add(FX,hp(no(n),2500)*np.hanning(n),42.0,.035)
# heat going into the wall
n=int(3.0*SR);q=np.arange(n)/SR; add(FX,sum(np.sin(2*np.pi*f*q*(1+.02*q))/k for k,f in enumerate((110,165,220,277),1))*np.sin(np.pi*q/3)**1.5,45.7,.045); n=int(2.4*SR);q=np.arange(n)/SR; add(FX,bp(no(n),200,1200)*np.linspace(1,0,n)**2,48.6,.10)
# window: glass slides away, hinges, SLAM, and the storm breaks in
for k,f in enumerate((2093,2637,3136,4186)): n=int(1.2*SR);q=np.arange(n)/SR; add(FX,np.sin(2*np.pi*f*q)*np.exp(-q*4.5)*np.minimum(q/.003,1),53.75+k*.085,.022,.2*k-.3)
n=int(.8*SR); add(FX,bp(no(n),1800,6000)*np.hanning(n),53.7,.05)
for a,d,f in((54.45,1.2,390),(55.7,.55,520),(57.02,.38,610)): n=int(d*SR);q=np.arange(n)/SR; ph=np.cumsum(f+70*np.sin(q*3.1+a)+22*np.sin(q*21))/SR; add(FX,bp(np.sign(np.sin(2*np.pi*ph))*(.35+.65*np.sin(2*np.pi*14*q)**2),500,2800)*np.hanning(n),a,.030)
S1=51.3+6.12; S2=51.3+6.95
add(FX,nb(.35,50,2600,.001),S1,4.2); thud(S1,1.6,62,6); add(FX,nb(.10,900,6000,.001),S1+.05,.35); 
add(FX,nb(.45,60,3000,.001),S2,2.3); thud(S2,1.1,70,7); add(FX,nb(.9,250,3800,.02),S2,.8); add(FX,nb(2.6,250,3000,.35),59.1,1.0); add(FX,nb(.25,100,1600,.001),S2+.22,.55,-.5); add(FX,nb(.25,100,1600,.001),S2+.27,.55,.5)
# music: low strings, a slow clock, a held breath
f0=lambda m:440*2**((m-69)/12)
def pad(ms,a,b,g,br=2.2):
    n=int((b-a+2.2)*SR);q=np.arange(n)/SR;e=np.minimum(q/1.3,1)*np.minimum((n/SR-q)/2.2,1)
    for k,m in enumerate(ms):
        for dt,p in((-.10,-.6),(.0,0),(.11,.6)):
            f=f0(m+dt); vib=1+.0025*np.sin(2*np.pi*(4.6+k*.3)*q+k); ph=2*np.pi*np.cumsum(f*vib)/SR; x=sum(np.sin(ph*h+k+h)/h**br for h in range(1,9)); add(M,x*e*(.85+.15*np.sin(2*np.pi*.23*q+k)),a,g/len(ms),p)
def tick(a,g=.05,f=1900): n=int(.09*SR);q=np.arange(n)/SR; add(M,(np.sin(2*np.pi*f*q)+.5*np.sin(2*np.pi*f*1.51*q))*np.exp(-q*75),a,g,.15); add(M,nb(.03,2000,8000,.001),a,g*1.2,.15)
def key(m,a,g=.1,pan=0): n=int(3.4*SR);q=np.arange(n)/SR;f=f0(m); x=sum(np.sin(2*np.pi*f*h*(1+.0004*h*h)*q)*np.exp(-q*(1.2+.9*h))/h**1.5 for h in range(1,8)); add(M,x*np.minimum(q/.006,1),a,g,pan)
def sub(m,a,g=.12,d=.7): n=int(3.2*SR);q=np.arange(n)/SR; add(M,np.sin(2*np.pi*f0(m)*q)*np.minimum(q/.02,1)*np.exp(-q*d),a,g)
CH=[((38,45,50,53),0,4.6),((36,43,48,55),4.6,8.8),((38,45,53,57),8.9,13.5),((34,41,50,53),13.5,18.0),((38,45,50,51),18.1,20.4),((37,44,49,52),20.4,24.3),((41,48,53,57),24.7,29.2),((40,47,52,53),29.3,31),((38,45,53,57),31,35.8),((43,50,55,58),36,40.3),((41,48,53,60),41.5,44.9),((38,45,50,53),45,48.6),((36,43,51,55),48.6,51.3),((34,41,50,53),51.4,55.5),((33,40,49,52),55.5,57.5)]
for ms,a,b in CH: pad(ms,a,b,.15); sub(ms[0]-(0 if ms[0]<37 else 12)+0,a,.16)
bt=.75;k=0;x=0.0
while x<57.4:
    if not(20.3<x<24.4): tick(x,.034 if k%2 else .05,1700 if k%2 else 2000)
    k+=1;x+=bt
for ms,a,b in CH:
    k=0;x=a+.02
    while x<b-.4: key(ms[[3,2,1,2][k%4]]+12,x,.040,[-.3,.25][k%2]); x+=bt*2; k+=1
for a,g in((7.0,.20),(20.9,.30),(41.5,.24),(S2,.34)): sub(26,a,g,1.1)
ir=no(2*int(2.4*SR)).reshape(-1,2)*np.exp(-np.arange(int(2.4*SR))/SR*2.6)[:,None]; ir=np.stack([lp(ir[:,i],3600) for i in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
wet=lambda B,g:B+g*np.stack([fftconvolve(B[:,i],ir[:,i])[:N] for i in(0,1)],1)
M=wet(M,.5); FX=wet(FX,.20)
raw=subprocess.run('ffmpeg -v error -i voice.mp3 -af highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120 -f f32le -ar 48000 -ac 1 -'.split(' '),capture_output=True).stdout
v=np.frombuffer(raw,np.float32).astype(float); V=np.zeros(N); i=int(.8*SR); V[i:i+len(v)]=v[:N-i]; V/=np.sqrt((V[np.abs(V)>.02]**2).mean())
e=np.clip(lp(np.abs(V),3.)/.5,0,1); M/=np.sqrt((M**2).mean()); L/=np.sqrt((L**2).mean())
mix=V[:,None]*.16+M*.027*(1-.40*e)[:,None]+L*.024*(1-.35*e)[:,None]+FX*.26*(1-.25*e)[:,None]
mix*=(np.clip(t/.25,0,1)*np.clip((61-t)/.9,0,1))[:,None]; pk=np.abs(mix); th=.62; mix=np.sign(mix)*np.where(pk>th,th+(1-th)*np.tanh((pk-th)/(1-th)),pk); mix/=np.abs(mix).max()*1.05; wavfile.write('mix.wav',SR,(mix*32767).astype(np.int16))
g=lambda B:20*np.log10(np.sqrt((B**2).mean())+1e-9); print('voice',g(V[:,None]*.16),'music',g(M*.027),'amb',g(L*.024),'fx',g(FX*.26))
B_=[('hook',.8,8.6),('river',20.3,24.1),('doors',41.5,44.6),('slam',57.3,57.7),('snow',58.5,59.3)]; m_=M*.027*(1-.4*e)[:,None]+L*.024*(1-.35*e)[:,None]+FX*.26*(1-.25*e)[:,None]
sb=lambda x:sosfilt(butter(2,[400,4000],'bandpass',fs=SR,output='sos'),x.mean(1))
for n_,a,b in B_: s_=slice(int(a*SR),int(b*SR)); print(n_,'voice-over-rest in the speech band: %.1f dB'%(20*np.log10(np.sqrt((sb(V[:,None]*np.ones(2)*.16)[s_]**2).mean()/(sb(m_)[s_]**2).mean()))))
