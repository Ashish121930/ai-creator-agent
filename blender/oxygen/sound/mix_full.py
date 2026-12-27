# sound for the whole film: the narrator on top, everything else made here
import numpy as np,subprocess
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=48000; D=366.0; N=int(SR*D); r=np.random.default_rng(4); t=np.arange(N)/SR
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'bandpass',fs=SR,output='sos'),x); lp=lambda x,a:sosfilt(butter(2,a,fs=SR,output='sos'),x); hp=lambda x,a:sosfilt(butter(2,a,'highpass',fs=SR,output='sos'),x)
FX=np.zeros((N,2)); no=lambda n:r.normal(size=int(n))
def add(x,a,g=1,pan=0): i=max(0,int(a*SR)); x=x[:max(0,N-i)]; FX[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.41; FX[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.41
def nb(d,a,b,at=.002,k=4.): n=int(d*SR); return bp(no(n+3000),a,b)[3000:]*np.minimum(np.arange(n)/(at*SR),1)*np.exp(-np.arange(n)/(d*SR/k))
def tone(fs,a,d,g,dc=4.,pan=0,at=.002): q=np.arange(int(d*SR))/SR; add(sum(np.sin(2*np.pi*f*q)*np.exp(-q*dc*(1+.3*k))/(k+1)**.6 for k,f in enumerate(fs))*np.minimum(q/at,1),a,g,pan)
def thud(a,g,f=55,dc=6.): q=np.arange(int(.9*SR))/SR; add(np.sin(2*np.pi*(f*q+18*(1-np.exp(-q*22))/22))*np.exp(-q*dc),a,g)
def swell(a,b,lo,hi,g,p=1.4,pan=0): n=int((b-a)*SR); q=np.arange(n)/n; add(bp(no(n),lo,hi)*np.sin(np.pi*q**p)**2,a,g,pan)
seg=lambda a,b,f=.10:np.clip((t-a)/f,0,1)*np.clip((b-t)/f,0,1)
# ambience follows the picture: (jet rumble, wind) for every shot
import re
SHT=[(m[0],m[1],float(m[2]),float(m[3])) for m in re.findall(r"(\w+)=\('(\w+)',([\d.]+),([\d.]+)\)",open('/home/claude/ai-creator-agent/blender/oxygen/film.py').read())]
SETA=dict(cab=(.30,0),cab2=(.30,.03),psu=(.18,0),bench=(.04,0),cut=(.035,0),cans=(.03,0),dark=(.03,0),sky=(.68,.05),row=(.26,.55),high=(.55,.10),cham=(.12,0),pit=(.42,.62),air=(.10,.02),gate=(.06,0),apron=(.10,.04),cargo=(.20,0),shop=(.03,0),glade=(.0,.05),end=(.03,0))
SH1=dict(e1=(.55,0),e2=(.28,0),e3=(.28,0),e4=(.20,1.25),e5=(.2,1.1),e6=(.2,.8),e7=(.2,.95),e8=(.2,.9),f1=(.2,.7),n3=(.25,0),m2=(.25,.35),m3=(.25,.35),m4=(.2,.32),m8=(.6,.5),k5=(.3,.22),m7=(.3,.25),n2=(.05,0),n6=(.05,0),s1=(.24,0),s3=(.24,.05),s4=(.24,.05),i3=(.26,.05),g3=(.3,.05),g4=(.3,.05),n1=(.5,.1),n7=(.12,.02),q6=(.10,0),r2=(.05,0),b1=(.2,0),i1=(.2,.08),o2=(.03,0),s2=(.2,0),l5=(.3,.45),l4=(.3,.5))
IG=np.zeros(N); WG=np.zeros(N)
for n_,st,a,b in SHT: g=SH1.get(n_,SETA[st]); i0,i1=int(a*SR),min(N,int(b*SR)); IG[i0:i1]=g[0]; WG[i0:i1]=g[1]
WG[(t>50.0)&(t<50.72)]=0
sm_=lambda x,ms:np.convolve(np.pad(x,int(ms*SR/2),'edge'),np.ones(int(ms*SR))/int(ms*SR),'same')[int(ms*SR/2):][:N]
IG=sm_(IG,.16); w0=WG.copy(); WG=sm_(WG,.05)
rum=[lp(no(N),190)*1.5+bp(no(N),200,900)*.32+bp(no(N),900,3500)*.05 for _ in(0,1)]; hum=.05*np.sin(2*np.pi*118*t)+.03*np.sin(2*np.pi*177*t+.3*np.sin(t)); W=[bp(no(N),250,2600)*.9+lp(no(N),240)*1.7+bp(no(N),2600,7000)*.25 for _ in(0,1)]; g_=WG*(1+.25*np.sin(2*np.pi*3.1*t)*np.sin(2*np.pi*.7*t)+.12*np.sin(2*np.pi*11*t)); g_*=1+.6*np.exp(-np.maximum(0,t-50.74)*2)*(t>50.74)
for c in(0,1): FX[:,c]+=rum[c]*IG*.16+hum*IG*.30+W[c]*g_*.15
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

# ---- after the sample
def flap(a,b,n,g,pan=.3):
    for _ in range(n): m=int(.20*SR); add(bp(no(m),900,7000)*np.hanning(m)*(1+np.sin(2*np.pi*33*np.arange(m)/SR)),a+(b-a)*r.random(),g*r.uniform(.5,1),pan+r.uniform(-.4,.3))
def rustle(a,g=.10,pan=0): [add(nb(.12,500,4200,.01,3),a+.05*i,g*r.uniform(.5,1),pan) for i in range(4)]
def breath(a,g=.10,out=False,pan=0): n=int(1.15*SR); q=np.arange(n)/n; add(bp(no(n),450 if out else 800,1700 if out else 3200)*np.sin(np.pi*q**(.7 if out else 1.2))**1.4,a,g,pan)
def creak(a,d=.6,g=.12,f=180,pan=0): n=int(d*SR); q=np.arange(n)/SR; ph=np.cumsum(f+50*np.sin(q*7)+20*np.sin(q*23))/SR; add(bp(np.sign(np.sin(2*np.pi*ph)),300,2600)*np.hanning(n),a,g,pan)
def click(a,g=.2,pan=0): add(nb(.03,1500,9000,.0003),a,g,pan); tone((1500,2900),a,.08,g*.10,50,pan)
def hiss(a,b,g,lo=1800,hi=8500): n=int((b-a)*SR); q=np.arange(n)/SR; add(bp(no(n),lo,hi)*np.minimum(q/.6,1)*np.minimum((b-a-q)/.3,1),a,g)
def fire_(a,b,g,ramp=None):
    n=int((b-a)*SR); q=np.arange(n)/n; e=np.interp(q,*zip(*(ramp or((0,1),(1,1))))); add((lp(no(n),260)*1.6+bp(no(n),300,2400)*.35*(1+.6*np.sin(2*np.pi*7*q*(b-a))*np.sin(2*np.pi*1.7*q*(b-a))))*e,a,g)
    for _ in range(int((b-a)*16)): x=r.random(); add(nb(.02,1200,9000,.0003),a+x*(b-a),g*1.5*np.interp(x,*zip(*(ramp or((0,1),(1,1)))))*r.uniform(.3,1),r.uniform(-.5,.5))
def chime(a,g=.030): tone((880,),a,1.2,g,2.4,0,.01); tone((660,),a+.40,1.4,g,2.2,0,.01)
flap(58.1,64.1,34,.12); creak(58.3,.9,.16,150,.3); creak(59.4,.6,.12,190,.3); [rustle(a,.11) for a in(60.9,61.5,62.6,63.2)]
clack(64.06,.40); [clack(64.08+r.uniform(0,.3),.12,r.uniform(-.8,.8)) for _ in range(8)]; rattle(64.6,20,.8,.09); flap(64.4,80.8,60,.055,.1)
[rustle(a,.09) for a in(66.4,68.9,71.4,73.2,75.6,76.9)]; add(nb(.08,400,2600,.001),69.55,.16); add(nb(.08,400,2600,.001),73.35,.16,.3); add(nb(.08,400,2600,.001),77.65,.16,.1); [breath(a,.09,o) for a,o in((69.8,0),(70.6,1),(78.7,0),(79.6,1))]
swell(80.6,82.2,120,1600,.22); swell(83.7,85.4,120,2000,.20); [breath(a,.07,o) for a,o in((88.3,0),(89.5,1),(90.6,0))]
thud(91.65,.10,60,6); hiss(91.8,94.0,.012,900,4000); [click(a,.05,.3) for a in(94.6,95.2,95.9,96.5)]; click(98.95,.22,-.2); click(99.05,.10,-.2)
rustle(100.5,.09); rustle(101.4,.08); swell(103.0,104.6,90,600,.10); add(nb(.10,200,1800,.002),104.3,.14)
swell(105.3,107.6,200,2400,.07); clack(108.78,.34); hiss(108.95,110.5,.030); swell(111.6,113.4,150,900,.07); breath(115.0,.05); breath(116.3,.05,True)
tone((2900,4700,6900),118.2,.6,.022,8); add(nb(.7,1800,7000,.2,2),118.1,.06); swell(119.6,121.2,60,420,.18); tone((150,223),121.25,.7,.05,4); add(nb(.04,1200,9000,.0003),121.84,.75); thud(121.84,.55,62,7); tone((620,1480,2650),121.84,1.1,.05,5); hiss(121.86,124.2,.055,2500,9000)
hiss(124.3,127.4,.024); fire_(124.4,127.5,.05,((0,.2),(1,1))); swell(127.3,128.4,400,5000,.07); [tone((f,),127.8+i*.42,.9,.010,4) for i,f in enumerate((1318,1568,1760,2093,1568,1976,2349))]; swell(131.2,132.6,120,900,.12); [tone((f,f*1.5),132.0+i*.26,.8,.010,4,(-.4+.1*i)) for i,f in enumerate((1318,1568,1760,2093,2349,2637,2093,2794,3136))]
[add(nb(.03,3000,9000,.0005),136.4+r.uniform(0,1.4),.05,r.uniform(-.2,.4)) for _ in range(24)]; fire_(139.7,143.7,.022); hiss(139.7,145.1,.012); swell(143.35,144.05,500,6000,.22,.8); hiss(155.7,160.7,.022); [tone((1100+80*(i%2),),156.0+i*.75,.06,.020,45) for i in range(6)]
flap(145.2,149.6,18,.08); [breath(a,.12,o) for a,o in((150.2,0),(151.6,1),(153.0,0),(154.4,1))]; swell(160.6,162.0,150,1800,.12); swell(166.0,168.6,120,1500,.24); swell(168.4,170.6,150,2600,.18)
clack(170.82,.10); [breath(a,.13,o) for a,o in((171.2,0),(172.4,1),(174.0,0),(175.3,1),(176.6,0),(178.4,1),(180.2,0))]; [click(a,.12,r.uniform(-.4,.4)) for a in(171.9,177.6,178.9)]; creak(178.0,.7,.06,120); [click(181.8+i*.17,.05) for i in range(14)]
for a in np.arange(184.45,185.40,.32): tone((1040,),a,.16,.030,8,0,.004)
click(185.45,.20); chime(186.5,.018)
[breath(a,.05,o) for a,o in((189.0,0),(190.4,1))]; flap(188.1,193.7,14,.04); creak(199.4,.5,.12,170,.3); rattle(199.5,34,1.7,.09,.3); click(202.28,.34); rattle(202.6,8,.4,.10); rustle(203.2,.12); rustle(203.9,.10); flap(204.7,212.6,34,.07)
for a,o in((213.2,0),(213.9,1),(214.7,0),(215.4,1),(216.2,0),(217.0,1)): breath(a,.055,o)
swell(219.4,221.0,90,900,.20); swell(222.3,224.6,120,1400,.18); add(nb(.7,120,2600,.004,5),225.98,.55); thud(225.98,.45,50,5); [add(nb(.12,700,5000,.02,3),226.02+.05*i,.10) for i in range(4)]; fire_(226.4,228.9,.0) if 0 else swell(226.3,228.9,90,1200,.30,.8)
for a in np.arange(229.2,231.6,.54): thud(a,.10,75,16)
swell(231.6,232.4,200,1500,.05); chime(235.1,.022); add(nb(.10,150,1500,.002),235.4,.22,.4); thud(235.4,.18,70,9)
[breath(a,.08,o,-.2) for a,o in((242.8,0),(244.0,1),(245.4,0))]
for a in(246.8,248.0,249.2,250.4,251.6): n=int(.6*SR); q=np.arange(n)/SR; add(np.sin(2*np.pi*np.cumsum(620+240*np.sin(2*np.pi*1.6*q))/SR)*np.hanning(n),a,.012,.4)
[add(nb(.16,60,420,.003),252.8+k_*.66,.15,-.2+.4*(k_%2)) for k_ in range(5)]; click(253.0,.16); creak(256.85,.7,.10,140); add(nb(.10,300,2500,.002),256.75,.20); clack(257.7,.13,.2)
swell(258.6,260.0,300,2500,.05); 
for i_ in range(5): creak(265.18+i_*.16,.28,.07,260,(-.4+.2*i_)); add(nb(.06,250,2500,.001),265.46+i_*.16,.20,(-.4+.2*i_))
n=int(3.0*SR); q=np.arange(n)/SR; add(bp(no(n),1200,6000)*(.4+.6*(np.sin(2*np.pi*9*q)*np.sin(2*np.pi*2.3*q)>0))*np.hanning(n),267.6,.045); creak(269.6,.9,.09,210)
for i_ in range(6): add(nb(.03,1200,9000,.0003),271.62+i_*.22,.28,-.5+.2*i_); thud(271.62+i_*.22,.12,70,10)
hiss(271.7,274.2,.030)
creak(274.9,1.0,.08,230); add(nb(.08,250,2500,.001),276.2,.22); [ (add(nb(.10,500,3500,.004),a,.22), tone((420,1130),a+.02,.10,.05,30)) for a in(277.0,277.9,278.7)]
swell(280.5,282.8,120,1800,.16); 
rustle(286.0,.06); add(nb(.04,1200,9000,.0003),288.75,.70); thud(288.75,.38,62,8); hiss(288.8,291.9,.050); fire_(289.2,292.0,.05,((0,.2),(1,1)))
[ (add(nb(.05,900,6000,.0006),a,.16,p_), tone((1240,2310,3480),a,.4,.018,9,p_)) for a,p_ in((292.6,-.3),(293.7,.1),(294.9,-.1),(296.9,.2),(298.3,-.2))]; click(301.55,.22,.1); [add(nb(.05,1500,7000,.002),303.8+r.uniform(0,1.5),.05,.3) for _ in range(10)]
rustle(306.2,.12); add(nb(.16,150,1500,.004),306.95,.30); add(nb(.16,150,1500,.004),307.35,.34)
for a in np.arange(308.6,309.9,.11): add(nb(.09,1800,7500,.02,3),a,.06*r.uniform(.6,1))
n=int(1.6*SR); add(bp(no(n),120,1400)*np.hanning(n),311.0,.14); [add(nb(.18,60,700,.003),a,.34,p_) for a,p_ in((311.9,-.2),(312.1,.2),(312.3,0))]
add(nb(.05,900,8000,.0003),315.30,.65); thud(315.30,.42,58,7); hiss(315.35,321.7,.040); fire_(316.4,317.8,.10,((0,0),(1,.6))); fire_(317.8,321.7,.20,((0,.4),(1,1))); fire_(321.7,325.9,.16,((0,1),(.25,.9),(.9,.05),(1,0))); fire_(326.0,328.1,.30,((0,.3),(.45,1),(1,1))); swell(325.9,327.2,60,700,.40,1.6)
n=int(5.2*SR); q=np.arange(n)/SR; [add(np.sin(2*np.pi*f*q+3*np.sin(2*np.pi*rt*q))*(np.sin(2*np.pi*rt*q)>.2)*np.hanning(n),328.1,.0045,p_) for f,rt,p_ in((4100,11,-.5),(3600,9,.6),(4700,13,.1))]
tone((1900,),334.4,.09,.025,18); tone((1900,),335.9,.09,.025,18); tone((1900,),337.4,.09,.025,18); hiss(336.6,338.4,.014,1200,5000)
chime(339.2,.022); swell(342.2,343.4,200,2200,.06); clack(345.42,.42); [clack(345.45+r.uniform(0,.3),.12,r.uniform(-.8,.8)) for _ in range(7)]; rattle(345.9,18,.8,.09); add(nb(.10,400,3000,.001),347.50,.30); clack(347.52,.20); [rustle(a,.08) for a in(348.4,349.6,350.4)]; breath(349.3,.11); breath(350.7,.10,True)
add(nb(.04,1200,9000,.0003),351.95,.35); hiss(352.0,357.5,.032); fire_(352.0,357.5,.04); swell(357.4,358.3,300,2600,.07); tone((820,1630),357.75,.6,.022,7); swell(358.9,360.0,300,2600,.05); tone((1240,2310),360.1,.6,.018,7); 
# a low bed under it: slow notes that follow the story, pulses where it tightens
B=np.zeros(N); 
for f,a in((49,.5),(73.4,.32),(98,.20),(116.5,.12)): B+=a*np.sin(2*np.pi*f*t+.6*np.sin(2*np.pi*.07*t*f/49))
wm=np.zeros(N)   # a warmer chord for relief
for f,a in((65.4,.42),(98,.30),(130.8,.22),(164.8,.14),(196,.10),(329.6,.035)): wm+=a*np.sin(2*np.pi*f*t+.5*np.sin(2*np.pi*.05*t*f/65))
B*=np.interp(t,[0,.8,7,12,19.3,22.3,22.5,27.5,33,39,42,47.4,50.6,50.74,56,58.1,64,78.5,84,92,100,105,109,118,121.8,122,131,145,155,163,171,181,184.4,185.5,188,193,199,204,212,219,222,229,239,241,252,258,265,274,281,288.7,291,300,308,314,315.3,317.8,321.7,325.8,327.9,328.1,333,339,345.4,351.8,357.4,366],[.0,.7,.7,.5,.9,1.2,.8,1.1,.5,.8,.5,.8,1.9,0,.0,.5,1.1,.5,.7,.8,1.2,.6,.8,.7,1.4,.5,.5,.5,.6,.8,1.0,1.1,1.0,.3,.1,.8,1.2,.9,1.3,1.6,1.1,1.0,.8,.1,.1,.7,1.0,.9,.8,1.5,.9,.8,1.1,1.4,1.0,1.7,1.4,1.0,2.0,.0,.0,.4,.9,.5,.3,.2])
B+=wm*np.interp(t,[0,185.3,187.5,191.5,193.5,239.6,242,250,252.5,254,328.3,330.5,333.5,336,348,350.5,357,358,363,366],[0,0,1.0,1.0,0,0,1.1,1.3,1.0,0,0,.75,.55,0,0,.8,1.0,.7,.9,.0])
for a,b,d_,g0,g1 in((22.5,33.3,.75,.055,.055),(47.4,50.6,.40,.05,.12),(86,91.4,.86,.05,.07),(100.2,104.9,.80,.05,.08),(170.9,184.3,.60,.045,.075),(199.3,204.6,.62,.05,.07),(207.9,225.2,.80,.05,.085),(258.8,265,.80,.035,.05),(308.4,315.2,.62,.04,.09),(317.8,321.6,.45,.06,.08)):
    for x in np.arange(a,b,d_): thud(x,g0+(g1-g0)*(x-a)/(b-a),43,9)
for c in(0,1): FX[:,c]+=np.roll(B,c*240)*.034
V=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/home/claude/v3/Oxygen_Mask_Full_Voice.mp3','-t',str(D),'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32); V=np.r_[V,np.zeros(max(0,N-len(V)))][:N].astype(float); V*=1.
e=np.sqrt(np.maximum(1e-9,sosfilt(butter(1,5,fs=SR,output='sos'),V**2))); du=1-.45*np.clip(e/.045,0,1); V/=np.sqrt(np.mean(V[e>.03]**2)); V*=.125
FX=np.tanh(FX*1.0)*np.interp(t,[0,364.9,366.0],[1,1,0])[:,None]; X=FX*du[:,None]*.62+V[:,None]; X/=max(1,np.abs(X).max()/.93); wavfile.write('/home/claude/ox/mix_full.wav',SR,(X*32767).astype(np.int16))
sp=e>.03; print('voice over background dB',round(20*np.log10(np.sqrt(np.mean(V[sp]**2))/np.sqrt(np.mean((FX*du[:,None]*.62)[sp]**2))),1),'at blowout',round(20*np.log10(np.sqrt(np.mean(V[int(52*SR):int(57*SR)]**2))/np.sqrt(np.mean((FX*du[:,None]*.62)[int(52*SR):int(57*SR)]**2))),1))
