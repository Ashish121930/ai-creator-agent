import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=365.6;N=int(SR*D);r=np.random.default_rng(4);t=np.arange(N)/SR
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'bandpass',fs=SR,output='sos'),x); lp=lambda x,a:sosfilt(butter(2,a,fs=SR,output='sos'),x); hp=lambda x,a:sosfilt(butter(2,a,'highpass',fs=SR,output='sos'),x)
L=np.zeros((N,2)); M=np.zeros((N,2)); FX=np.zeros((N,2))
OLD=True
mp=lambda a:a if a<18.02 else a-.2 if a<35.7 else a+4.3
def add(B,x,t0,g=1,pan=0):
    i=int((mp(t0) if OLD else t0)*SR); i=max(0,i); x=x[:max(0,N-i)]; B[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.41; B[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.41
def env(*K): return np.interp(t,[mp(k[0]) if OLD else k[0] for k in K],[k[1] for k in K])
no=lambda n=N:r.normal(size=n)
sw=lambda f,p:.55+.45*np.sin(2*np.pi*f*t+p)
def nb(d,a,b,at,g=1): n=int(d*SR); e=np.minimum(np.arange(n)/(at*SR),1)*np.exp(-np.arange(n)/(d*SR/4)); return bp(no(n+2000),a,b)[2000:]*e*g
# wind: outdoor howl (two gliding resonances) and a low indoor moan
def howl(seed,f0,f1):
    q=np.random.default_rng(seed); k=np.interp(t,np.linspace(0,D,168),q.uniform(f0,f1,168)); x=q.normal(size=N); y=np.zeros(N); B_=2048; 
    from numpy.fft import rfft,irfft
    w=np.hanning(B_); fr=np.fft.rfftfreq(B_,1/SR)
    for i in range(0,N-B_,B_//2): c=k[i]; y[i:i+B_]+=irfft(rfft(x[i:i+B_]*w)*np.exp(-((fr-c)/(c*.16))**2))
    return y
hw=howl(1,320,620)*.5+howl(2,520,1050)*.30; base=bp(no(),90,700)*.55
EW=env((0,.10),(8.7,.12),(9.2,.30),(17.9,.30),(18.1,1.),(24.4,1.),(24.7,.22),(30.9,.22),(31,1.05),(41.3,1.05),(45,.75),(47,.35),(51.2,.45),(51.35,.50),(54,.62),(57.38,.75),(57.44,.10),(58.22,.12),(58.27,1.5),(58.5,.9),(59.15,1.1),(59.45,4.6),(59.4,4.6),(59.6,0))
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

OLD=False
seg=lambda a,b,f=.12:np.clip((t-a)/f,0,1)*np.clip((b-t)/f,0,1)
def swell(a,b,lo,hi,g,p=1.4,pan=0): n=int((b-a)*SR);q=np.arange(n)/n; add(FX,bp(no(n),lo,hi)*np.sin(np.pi*q**p)**2,a,g,pan)
# wind for every new shot: (start,end,outdoor strength)
WN=[(35.6,40.2,.30),(63.6,68.2,1.9),(68.2,70.0,1.7),(70.0,73.7,.45),(73.7,78,.28),(78,83,.16),(83,90,.20),(90,98.2,.18),(98.2,101.2,.55),(101.2,105.2,2.0),(105.2,114.4,.16),(114.4,119.9,1.25),(119.9,125,.10),(125,129.9,.42),(129.9,135.3,.30),(135.3,150,.16),(150,156.6,.28),(156.6,165.5,.30),(165.5,169.3,.75),(169.3,175.8,.22),(175.8,180.7,.55),(180.7,191,.28),(191,200.9,.34),(200.9,205.0,.42),(207.3,214.6,.05),(214.6,225.3,.10),(225.3,229.9,.07),(229.9,234.8,1.9),(234.8,238.3,1.1),(238.3,241.8,2.0),(241.8,244.4,1.5),(244.4,264,.26),(264,266.4,.42),(266.4,289.6,.20),(289.6,298.2,.08),(298.2,304.9,2.0),(304.9,309.7,.9),(309.7,311.45,1.7),(311.45,316.6,.18),(316.6,318.0,.85),(318,324.4,.12),(324.4,326.7,.6),(326.7,331,.08),(331,334,.2),(334,339.2,.35),(339.2,350.9,.10),(350.9,354.8,.40),(354.8,358.7,.18),(362.7,365.6,1.1)]
EN=sum(seg(a-.05,b+.05,.10)*g for a,b,g in WN)
for ch,s_ in((0,0),(1,1500)): L[:,ch]+=np.roll((hw*sw(.13,ch)+base*sw(.09,1+ch)),s_)*EN*.9
# fires, torches, coals
for a,b,g in((78,83,.16),(83,90,.42),(90,98.2,.62),(98.2,101.2,.36),(101.2,105.2,.10),(105.2,106.6,.75),(106.6,114.4,.24),(129.9,135.3,.05),(150,156.6,.05),(169.3,175.8,.55),(180.7,184.4,.60),(184.4,191,.50),(191,196.4,.42),(196.4,200.9,.36),(200.9,205.1,.32),(244.4,264,.12),(264,289.6,.07),(293.1,298.2,.42),(350.9,354.8,.42),(354.8,358.7,.08)): fire(a,b,g)
fire(119.9,125,.45,lambda q:np.interp(q,[120,121,122.4,125],[1,1,.10,.05])); fire(125,129.9,.40,lambda q:np.interp(q,[125,128,129.9],[1,.12,.08])); fire(289.6,293.1,.55,lambda q:np.interp(q,[289.6,291.4,293.1],[.10,.3,1.3])); fire(346.9,351,.7,lambda q:np.interp(q,[346.9,348.6,351],[0,1,1]))
def tone(fs,a,d,g,pan=0,at=.004,dc=3.): n=int(d*SR);q=np.arange(n)/SR; add(FX,sum(np.sin(2*np.pi*f*q)*np.exp(-q*dc*(1+.25*k))/(k+1)**.6 for k,f in enumerate(fs))*np.minimum(q/at,1),a,g,pan)
def heat(a,b,g=.05): # the sound of the heat camera: a soft drop and a warm hum
    swell(a-.35,a+.25,300,2600,.09,1.8); thud(a,.22,52,4.); n=int((b-a)*SR);q=np.arange(n)/SR; e=np.minimum(q/.5,1)*np.minimum((b-a-q)/.35,1); add(FX,(np.sin(2*np.pi*55*q)+.7*np.sin(2*np.pi*82.5*q+.4*np.sin(q*2))+.35*np.sin(2*np.pi*165*q)*(1+.4*np.sin(2*np.pi*.7*q)))*e,a,g)
for a,b in((35.65,40.1),(50.5,55.5),(136.05,149.9),(156.65,165.4),(175.85,180.6),(214.65,225.1),(311.45,316.5),(334.05,339.1)): heat(a,b)
def cloth(a,d,g,pan=0): n=int(d*SR);q=np.arange(n)/n; add(FX,(bp(no(n),500,5200)*.6+bp(no(n),150,700)*.4)*np.sin(np.pi*q**.8)**1.3*(1+.5*np.sin(2*np.pi*17*q*d)),a,g,pan)
def crunch(a,d,g,pan=0,lo=1800,hi=9000):
    for _ in range(int(d*46)): add(FX,nb(r.uniform(.012,.05),lo,hi,.001),a+r.uniform(0,d),g*r.uniform(.2,1),pan+r.uniform(-.2,.2))
def step(a,g,pan=0,soft=False): add(FX,nb(.16,60,320 if soft else 520,.003),a,g,pan); add(FX,nb(.09,900,3800 if soft else 5200,.004),a+.012,g*(.25 if soft else .5),pan)
def creak(a,d,f,g,pan=0): n=int(d*SR);q=np.arange(n)/SR; ph=np.cumsum(f+60*np.sin(q*3.1+a)+20*np.sin(q*21))/SR; add(FX,bp(np.sign(np.sin(2*np.pi*ph))*(.35+.65*np.sin(2*np.pi*13*q)**2),400,2500)*np.hanning(n),a,g,pan)
# the king's window
creak(64.4,.9,430,.022,-.2); creak(66.4,.7,390,.020,.2); swell(69.1,70.1,1500,6000,.06); tone((2093,2637,3136),70.05,1.4,.020,.1,dc=4.5); add(FX,nb(.20,120,1400,.001),70.02,.45)
for a,g in((74.4,.085),(76.9,.085)): breath(a,g)
# Tom walks with his straw
for k in range(9): step(78.35+k*.545,.16,-.1+.2*(k%2)); crunch(78.35+k*.545,.25,.030)
swell(98.3,101.2,200,1800,.16,2.2); swell(101.0,102.2,300,4000,.20,.8)
crunch(106.8,2.0,.030); n=int(.9*SR); add(FX,hp(no(n),4000)*np.exp(-np.arange(n)/SR*5)*np.minimum(np.arange(n)/(.01*SR),1),112.75,.10); thud(112.75,.20,70,7); n=int(1.5*SR); add(FX,bp(no(n),1500,7000)*np.linspace(0,1,n)**2*(r.random(n)>.6),112.9,.05)
# the curfew bell: partials of a real church bell
for k in range(6):
    a=114.62+k*.93; tone((220,440,523,660,880,1174,1320,1760),a,3.6,.080 if k else .10,-.15+.3*(k%2),.002,1.15); add(FX,nb(.05,1500,7000,.0006),a,.10)
for k in range(9): add(FX,nb(.04,900,4000,.001),115.45+[2.9,.4,1.7,3.4,.9,2.2,1.3,3.0,.1][k],.05,r.uniform(-.6,.6))
n=int(1.9*SR);q=np.arange(n)/SR; add(FX,bp(no(n),600,3200)*np.sin(np.pi*np.minimum(q/1.9,1))**.7*(1+.5*np.sin(2*np.pi*27*q)),120.45,.085,.2); tone((311,742,1190,1885),122.35,1.8,.045,.2,dc=3.2); thud(122.35,.35,74,8)
swell(125.2,128.6,120,900,.12,.7)
# a man snores in Tom's ear
def snore(a,g,d=1.25):
    n=int(d*SR);q=np.arange(n)/SR; ph=np.cumsum(62+14*np.sin(np.pi*q/d)+4*np.sin(q*31))/SR; x=(np.mod(ph,1)**4)*2-.4; add(FX,(bp(x,120,1500)*.9+bp(no(n),300,1700)*.35*(np.mod(ph,1)**2))*np.sin(np.pi*q/d)**.7,a,g,.35); add(FX,nb(1.0,700,3000,.3),a+d+.15,g*.35,.35)
for a in(130.3,133.4): snore(a,.20)
snore(151.6,.07); snore(154.8,.07)
for k,a in enumerate(np.arange(136.6,144.2,.42)): tone((220*2**([0,3,7,10,12,15][k%6]/12),),a,1.6,.016,r.uniform(-.5,.5),.02,2.2)
cloth(150.3,1.0,.16); cloth(151.4,.8,.13); crunch(150.3,2.2,.05); breath(155.3,.07); swell(157.6,162.0,250,1500,.12,1.2)
swell(165.6,168.8,150,1200,.14); swell(176.6,180.4,200,2200,.20,1.6)
for a in(170.9,185.6,188.6): breath(a,.085)
cloth(191.5,1.2,.10); cloth(194.0,1.4,.16); creak(195.0,.7,150,.03)
for a,d,p in((201.45,1.05,.4),(202.65,.95,.2),(203.75,1.15,-.35)): cloth(a,d,.34,p); [tone((1900+260*k,3100),a+.06+k*.10,.12,.012,p,.001,40) for k in range(int(d*8))]
tone((110,165,220),216.0,8.,.030,0,1.5,.12); tone((220,277,330),219.5,5.4,.022,0,1.2,.2)
for k in range(5): step(228.0+k*.36,.13,.1,True)
creak(231.5,.8,210,.03,.3); swell(238.2,241.7,180,3000,.42,2.2); thud(241.75,.25,50,5)
for a in(242.3,243.4): breath(a,.12)
for k in range(9): add(FX,nb(.02,2200,6000,.001),242.0+k*.075+(.5 if k>4 else 0),.05)
for k in range(5): step(244.0+k*.17,.14,-.2+.1*k,True)
cloth(245.0,.7,.2); breath(246.3,.08); add(FX,nb(.4,200,1500,.05),250.0,.0)
for a in(253.5,257.0,261.0): breath(a,.055)
cloth(263.95,.6,.10); swell(264.0,266.2,300,1500,.10); crunch(270.2,3.2,.13,.1); cloth(274.3,1.2,.22); breath(275.8,.06)
for k in range(7): step(276.45+k*.17,.07,-.3+.06*k,True)
crunch(276.4,1.6,.08); n=int(.55*SR);q=np.arange(n)/SR; add(FX,bp(no(n),200,1400)*np.sin(np.pi*q/.55)**2*(1+.8*np.sin(2*np.pi*24*q)),278.35,.16,.1); n=int(.7*SR);q=np.arange(n)/SR; add(FX,bp(np.sin(2*np.pi*np.cumsum(330-150*q)/SR),200,900)*np.sin(np.pi*q/.7)**1.5,279.0,.05,.1)
for a in(279.8,280.75,281.7,282.65): add(M,nb(.05,1500,6000,.001),a,.05)
# morning
for k in range(2): n=int(1.0*SR);q=np.arange(n)/n; add(FX,(bp(no(n),700,3800)*.5+bp(no(n),160,420)*.5)*np.sin(np.pi*q)**1.3,289.7+k*.95,.17,-.2+.4*k)
swell(291.2,292.9,120,1500,.26,1.5)
def bird(a,g,p): 
    for k in range(r.integers(3,6)): n=int(.10*SR);q=np.arange(n)/SR; add(FX,np.sin(2*np.pi*(r.uniform(2600,3600)*q+r.uniform(-5000,6000)*q*q))*np.hanning(n),a+k*.15,g,p)
for a,p in((293.3,.5),(294.6,-.5),(296.0,.3),(297.2,-.2)): bird(a,.020,p)
swell(304.6,305.6,60,700,.20,.7); add(FX,nb(1.0,400,5000,.05),305.0,.10)
# the house
hum2=(np.sin(2*np.pi*60*t)+.7*np.sin(2*np.pi*120*t)+.3*np.sin(2*np.pi*240*t))*(seg(318.0,324.7,.4)+.5*seg(316.7,318.2,.3)); L+=hum2[:,None]*.05
swell(317.6,319.0,200,2200,.10); swell(320.0,320.8,200,2200,.09); swell(320.9,322.2,200,2200,.09)
for d in(.35,.75,1.1,1.45,1.75): add(FX,nb(.035,900,5200,.0006),324.4+d,.34,r.uniform(-.4,.4)); add(FX,nb(.07,90,420,.001),324.4+d,.30)
for k in range(8): add(FX,nb(.022,1800,6500,.0005),327.42+1.9*(.14+.095*k),.12)
# bare feet on the mosaic, then the fire below
for k in range(7): step(339.45+k*.62,.10,.1,True)
swell(346.9,348.6,60,900,.34,.9); thud(347.5,.35,45,4)
breath(352.0,.10); breath(354.2,.08); crunch(354.9,.6,.05); n=int(.5*SR);q=np.arange(n)/SR; add(FX,bp(no(n),300,1600)*np.sin(np.pi*q/.5)**2,356.0,.07,.1)
n=int(4.2*SR);q=np.arange(n)/SR; add(L,(lp(no(n),160)*2.2+bp(no(n),200,600)*.12)*np.minimum(q/.2,1)*np.minimum((4.2-q)/.3,1),358.65,.9); tone((1175,1178),359.1,2.6,.05,-.3,.004,1.6); tone((1175,1178),361.0,2.0,.022,.4,.004,1.6); thud(362.7,.45,42,3.)
# ---- music: a slow turn of chords, darker in the cold, warmer in the bed and in the morning
COLD=[(38,45,50,53),(36,43,48,55),(34,41,50,53),(33,40,49,52)]; WARM=[(41,48,53,57),(43,50,55,59),(45,52,57,60),(41,48,57,60)]; HOPE=[(41,48,53,57),(36,48,52,55),(38,45,53,57),(34,46,50,53)]; TENSE=[(38,45,50,51),(37,44,49,52)]
CH=[(m,mp(a),mp(b)) for m,a,b in [((38,45,50,53),0,4.6),((36,43,48,55),4.6,8.8),((38,45,53,57),8.9,13.5),((34,41,50,53),13.5,18.0),((38,45,50,51),18.1,20.4),((37,44,49,52),20.4,24.3),((41,48,53,57),24.7,29.2),((40,47,52,53),29.3,31),((38,45,53,57),31,35.4)]]+[((41,48,53,57),35.6,40.0)]+[(m,mp(a),mp(b)) for m,a,b in [((43,50,55,58),36,40.3),((41,48,53,60),41.5,44.9),((38,45,50,53),45,48.6),((36,43,51,55),48.6,51.3),((34,41,50,53),51.4,55.5),((33,40,49,52),55.5,57.3)]]
def run(cs,a,b,L_=4.4):
    n=max(1,round((b-a)/L_)); d=(b-a)/n
    for i in range(n): CH.append((cs[i%len(cs)],a+i*d,a+(i+1)*d-.05))
run(COLD,63.8,78); run(HOPE,78.2,90); run(COLD,90,105); run(TENSE,105.2,114.3); run(COLD,114.4,129.8); run(WARM,130,156.5); run(COLD,156.7,165.4); run(COLD,165.7,184.2); run(TENSE,184.4,191); run(WARM,191.2,204.6); run(WARM,214.7,225.2,5.2); run(HOPE,225.4,229.6); run(TENSE,229.9,244.2); run(HOPE,244.5,264); run(WARM,264.1,289.4); run(HOPE,289.7,298.0,4.1); run(WARM,298.3,316.4); run(HOPE,316.7,334); run(WARM,334.1,339.1,5); run(COLD,339.4,350.8); run(TENSE,350.9,354.7,3.8); run(HOPE,354.9,362.6,3.9); CH.append(((38,45,53,57),362.7,365.4))
for ms,a,b in CH: pad(ms,a,b,.15); sub(ms[0]-(0 if ms[0]<37 else 12),a,.15)
bt=.75;x=0.;k=0
TK=[(0,20.1),(24.2,40),(40.3,61.5),(73.8,83),(105.2,114.3),(125,129.8),(165.7,184),(226.8,229.8),(244.5,263.8),(320,334),(341,354.6)]
while x<D-1:
    if any(a<=x<b for a,b in TK): tick(x,.034 if k%2 else .05,1700 if k%2 else 2000)
    k+=1;x+=bt
ST=[(130,150),(191.2,204.6),(214.7,225),(264,298),(311,316.4),(334,339),(354.9,362.5)]
for ms,a,b in CH:
    k=0;x=a+.02; w=any(p<=a<q for p,q in ST)
    while x<b-.4: key(ms[[3,2,1,2][k%4]]+12,x,.046 if w else .036,[-.3,.25][k%2]); x+=bt*(1.5 if w else 2); k+=1
for a,g in((7.0,.20),(20.7,.30),(35.65,.2),(45.8,.24),(62.55,.34),(101.2,.24),(112.75,.24),(136.05,.18),(175.85,.18),(214.65,.2),(238.3,.24),(311.45,.18),(347.0,.26),(358.7,.26),(362.7,.24)): sub(26,a,g,1.1)
ir=no(2*int(2.4*SR)).reshape(-1,2)*np.exp(-np.arange(int(2.4*SR))/SR*2.6)[:,None]; ir=np.stack([lp(ir[:,i],3600) for i in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
wet=lambda B,g:B+g*np.stack([fftconvolve(B[:,i],ir[:,i])[:N] for i in(0,1)],1)
M=wet(M,.5); FX=wet(FX,.20)
raw=subprocess.run('ffmpeg -v error -i v2/full.wav -af highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120 -f f32le -ar 48000 -ac 1 -'.split(' '),capture_output=True).stdout
v=np.frombuffer(raw,np.float32).astype(float); V=np.zeros(N); i=int(.8*SR); V[i:i+len(v)]=v[:N-i]; V/=np.sqrt((V[np.abs(V)>.02]**2).mean())
e=np.clip(lp(np.abs(V),3.)/.5,0,1); M/=np.sqrt((M**2).mean()); L/=np.sqrt((L**2).mean())
mix=V[:,None]*.16+M*.027*(1-.40*e)[:,None]+L*.024*(1-.35*e)[:,None]+FX*.26*(1-.25*e)[:,None]
SI=1-np.clip((t-204.95)/.22,0,1)*np.clip((207.22-t)/.10,0,1); L*=SI[:,None]; M*=SI[:,None]; FX*=SI[:,None]
mix=V[:,None]*.16+M*.027*(1-.40*e)[:,None]+L*.024*(1-.35*e)[:,None]+FX*.26*(1-.25*e)[:,None]
mix*=(np.clip(t/.25,0,1)*np.clip((D-t)/1.1,0,1))[:,None]; pk=np.abs(mix); th=.62; mix=np.sign(mix)*np.where(pk>th,th+(1-th)*np.tanh((pk-th)/(1-th)),pk); mix/=np.abs(mix).max()*1.05; wavfile.write('mix.wav',SR,(mix*32767).astype(np.int16))
g=lambda B:20*np.log10(np.sqrt((B**2).mean())+1e-9); print('voice',g(V[:,None]*.16),'music',g(M*.027),'amb',g(L*.024),'fx',g(FX*.26))
B_=[('hook',.8,8.6),('river',20.1,23.9),('slam',61.6,62.),('snow',62.8,63.6),('king',64,68),('roof',101.3,104.4),('bell',114.6,119.8),('snore',130,135),('curtain',201,205),('garde',230,234),('drop',238.4,241.7),('straw',270.2,273.9),('arctic',298.4,304.5),('fire2',347.4,350.7),('sub',358.8,361.8)]; m_=M*.027*(1-.4*e)[:,None]+L*.024*(1-.35*e)[:,None]+FX*.26*(1-.25*e)[:,None]
sb=lambda x:sosfilt(butter(2,[400,4000],'bandpass',fs=SR,output='sos'),x.mean(1))
for n_,a,b in B_: s_=slice(int(a*SR),int(b*SR)); print(n_,'voice-over-rest in the speech band: %.1f dB'%(20*np.log10(np.sqrt((sb(V[:,None]*np.ones(2)*.16)[s_]**2).mean()/(sb(m_)[s_]**2).mean()))))
