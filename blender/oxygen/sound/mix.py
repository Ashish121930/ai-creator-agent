# sound for the sample: the narrator on top, everything else made here
import numpy as np,subprocess
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=48000; D=58.1; N=int(SR*D); r=np.random.default_rng(4); t=np.arange(N)/SR
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'bandpass',fs=SR,output='sos'),x); lp=lambda x,a:sosfilt(butter(2,a,fs=SR,output='sos'),x); hp=lambda x,a:sosfilt(butter(2,a,'highpass',fs=SR,output='sos'),x)
FX=np.zeros((N,2)); no=lambda n:r.normal(size=int(n))
def add(x,a,g=1,pan=0): i=max(0,int(a*SR)); x=x[:max(0,N-i)]; FX[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.41; FX[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.41
def nb(d,a,b,at=.002,k=4.): n=int(d*SR); return bp(no(n+3000),a,b)[3000:]*np.minimum(np.arange(n)/(at*SR),1)*np.exp(-np.arange(n)/(d*SR/k))
def tone(fs,a,d,g,dc=4.,pan=0,at=.002): q=np.arange(int(d*SR))/SR; add(sum(np.sin(2*np.pi*f*q)*np.exp(-q*dc*(1+.3*k))/(k+1)**.6 for k,f in enumerate(fs))*np.minimum(q/at,1),a,g,pan)
def thud(a,g,f=55,dc=6.): q=np.arange(int(.9*SR))/SR; add(np.sin(2*np.pi*(f*q+18*(1-np.exp(-q*22))/22))*np.exp(-q*dc),a,g)
def swell(a,b,lo,hi,g,p=1.4,pan=0): n=int((b-a)*SR); q=np.arange(n)/n; add(bp(no(n),lo,hi)*np.sin(np.pi*q**p)**2,a,g,pan)
seg=lambda a,b,f=.10:np.clip((t-a)/f,0,1)*np.clip((b-t)/f,0,1)
# cabin rumble: jet noise heard from inside / outside / nothing on the bench
rum=[lp(no(N),190)*1.5+bp(no(N),200,900)*.32+bp(no(N),900,3500)*.05 for _ in(0,1)]; hum=.05*np.sin(2*np.pi*118*t)+.03*np.sin(2*np.pi*177*t+.3*np.sin(t))
I=seg(-1,7.5)*.30+seg(7.5,12.45)*.20+seg(12.45,19.3)*.05+seg(19.3,21.15)*.30+seg(21.15,22.5)*.05+seg(22.5,27.55)*.34+seg(27.55,33.4)*.03+seg(33.4,36.45)*.60+seg(36.45,39.15)*.80+seg(39.15,42.5)*.55+seg(42.5,47.4)*.28+seg(47.4,50.74,.02)*.28
W=[bp(no(N),250,2600)*.9+lp(no(N),240)*1.7+bp(no(N),2600,7000)*.25 for _ in(0,1)]; g_=np.interp(t,[0,50.72,50.76,51.3,54.2,54.3,56.3,56.4,57.5,58.1],[0,0,1.6,1.0,.75,1.15,1.1,.8,.55,.0])*(1+.25*np.sin(2*np.pi*3.1*t)*np.sin(2*np.pi*.7*t)+.12*np.sin(2*np.pi*11*t))
for c in(0,1): FX[:,c]+=rum[c]*I*.16+hum*I*.30+W[c]*g_*.15
# hatches, masks
def clack(a,g=.2,pan=0): add(nb(.05,900,6000,.0006),a,g,pan); add(nb(.10,180,900,.001),a+.004,g*1.1,pan); tone((410,930),a,.12,g*.12,30,pan)
def rattle(a,n,d,g,pan=0): [add(nb(r.uniform(.015,.05),700,5200,.0008),a+d*r.random()**1.5,g*r.uniform(.3,1),pan+r.uniform(-.3,.3)) for _ in range(n)]
clack(1.10,.42); [clack(1.12+r.uniform(0,.35),.12,r.uniform(-.8,.8)) for _ in range(9)]; rattle(1.62,26,.9,.10); swell(1.2,1.75,500,4000,.10,1.2)
swell(4.7,5.6,150,900,.12); swell(7.3,8.0,200,2000,.06); add(nb(.10,300,2500,.002),8.46,.20); swell(8.45,9.45,250,1800,.11,1.2); clack(9.42,.14,.2)
for a in(12.55,13.02): tone((1240,2310,3480,5200),a+.42*(a<13)*0+.40,.5,.030,9); add(nb(.05,700,6000,.0005),a+.40,.13)
swell(12.4,12.95,600,5000,.07,1.); n=int(4.2*SR); q=np.arange(n)/SR; add(bp(no(n),1800,8500)*np.minimum(q/2.8,1)*np.minimum((4.2-q)/.3,1),15.0,.028); add((np.sin(2*np.pi*55*q)+.6*np.sin(2*np.pi*82.6*q))*np.minimum(q/2,1)*np.minimum((4.2-q)/.4,1),15.05,.075); [tone((r.uniform(900,2600),),15.3+r.uniform(0,3.4),.10,.016,45) for _ in range(10)]
swell(20.1,20.5,700,5000,.12,1.); add(nb(.10,400,3000,.001),20.36,.24); rattle(20.4,8,.5,.07)
add(nb(.05,2000,9000,.0006),21.52,.22); tone((2900,4700,6900),21.53,.35,.035,12); add(nb(.03,1200,9000,.0003),21.64,.65); thud(21.64,.42,70,10); tone((620,1480,2650),21.64,.7,.05,7); n=int(.8*SR); add(hp(no(n),2500)*np.exp(-np.arange(n)/SR*4.5),21.65,.14)
for k in range(34): a=23.2+2.9*r.random(); add(nb(.06,500,4500,.001),a,r.uniform(.03,.10),r.uniform(-.9,.9))
rattle(22.8,30,3.6,.035); 
for k in range(5): n=int(1.1*SR); q=np.arange(n)/SR; add(bp(no(n),500,2400)*np.sin(np.pi*np.minimum(q/1.1,1))**1.5,24.4+k*.62,.045,r.uniform(-.6,.6))
thud(27.55,.30,46,4); tone((330,1130),27.7,.10,.05,40); [add(nb(.18,60,420,.003),27.9+k*.62,.16,-.2+.4*(k%2)) for k in range(4)]; swell(29.8,30.3,300,2500,.06)
n=int(.75*SR); q=np.arange(n)/SR; ph=np.cumsum(260+40*np.sin(q*9))/SR; add(bp(np.sign(np.sin(2*np.pi*ph))*np.hanning(n),500,3200)+bp(no(n),700,4000)*np.hanning(n)*.8,31.85,.075,.1); add(nb(.08,250,2500,.001),32.60,.30,.1); tone((740,1720),32.6,.4,.035,9)
swell(33.0,34.2,120,1500,.25,.9); swell(36.1,37.4,150,2200,.16)
tone((880,),42.62,1.2,.030,2.4,0,.01); tone((660,),43.02,1.4,.030,2.2,0,.01)   # cabin chime
n=int(1.6*SR); q=np.arange(n)/n; add(bp(no(n),70,500)*q**2*(1+.8*np.sin(2*np.pi*31*q*1.6)),49.14,.40,.35); rattle(49.9,26,.8,.10,.4)
add(nb(1.2,40,5000,.0006,6),50.735,1.5,.25); thud(50.74,1.25,38,3.2); add(nb(.25,2500,11000,.0004),50.735,.9,.25); [clack(50.86+r.uniform(0,.5),.14,r.uniform(-.8,.8)) for _ in range(10)]
rattle(51.2,40,2.6,.08); 
for k in range(16): n=int(.22*SR); a=54.25+2.*r.random(); add(bp(no(n),900,7000)*np.hanning(n)*(1+np.sin(2*np.pi*33*np.arange(n)/SR)),a,.13,r.uniform(-.6,.7))
add(nb(.22,150,3200,.002),54.95,.60,.3); add(nb(.30,60,600,.002),55.5,.35,.3); swell(56.45,57.5,400,3500,.22,1.2,.3)
# a low bed under it: two slow notes, tension, a pulse
B=np.zeros(N); 
for f,a in((49,.5),(73.4,.32),(98,.20),(116.5,.12)): B+=a*np.sin(2*np.pi*f*t+.6*np.sin(2*np.pi*.07*t*f/49))
B*=np.interp(t,[0,.8,7,12,19.3,22.3,22.5,27.5,33,39,42,47.4,50.6,50.74,58.1],[.0,.7,.7,.5,.9,1.2,.8,1.1,.5,.8,.5,.8,1.9,0,.0])
for a in np.arange(22.5,33.3,.75): thud(a,.055,44,9)
for a in np.arange(47.4,50.6,.40): thud(a,.05+.07*(a-47.4)/3.2,42,9)
for c in(0,1): FX[:,c]+=np.roll(B,c*240)*.034
V=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/home/claude/v3/Oxygen_Mask_Full_Voice.mp3','-t',str(D),'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32); V=np.r_[V,np.zeros(max(0,N-len(V)))][:N].astype(float); V*=np.interp(t,[0,57.6,57.75],[1,1,0])
e=np.sqrt(np.maximum(1e-9,sosfilt(butter(1,5,fs=SR,output='sos'),V**2))); du=1-.45*np.clip(e/.045,0,1); V/=np.sqrt(np.mean(V[e>.03]**2)); V*=.125
FX=np.tanh(FX*1.0)*np.interp(t,[0,57.5,58.1],[1,1,0])[:,None]; X=FX*du[:,None]*.62+V[:,None]; X/=max(1,np.abs(X).max()/.93); wavfile.write('/home/claude/ox/mix.wav',SR,(X*32767).astype(np.int16))
sp=e>.03; print('voice over background dB',round(20*np.log10(np.sqrt(np.mean(V[sp]**2))/np.sqrt(np.mean((FX*du[:,None]*.62)[sp]**2))),1),'at blowout',round(20*np.log10(np.sqrt(np.mean(V[int(52*SR):int(57*SR)]**2))/np.sqrt(np.mean((FX*du[:,None]*.62)[int(52*SR):int(57*SR)]**2))),1))
