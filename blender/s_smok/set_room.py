"""kitchen: toaster on the counter, detector on the ceiling"""
env('st_fagans_interior_1k',.55,.4); S.cycles.transparent_max_bounces=40
for k,v in dict(wal2=((.62,.60,.54),.8),ceil2=((.78,.78,.76),.85),cab=((.10,.18,.24),.42),top=((.62,.58,.52),.22),wdk=((.30,.17,.08),.4),plate=((.80,.80,.79),.2)).items(): sm(k,v[0],v[1],nor='plastic_n',ns=5,nst=.25)
sm('tilek',(.70,.74,.74),.16,coat=.5); sm('grout',(.42,.42,.40),.9); sm('chrt',(.80,.80,.80),.12,1); sm('bread',(.26,.12,.035),.85,nor='carpet_n',ns=9,nst=.8); sm('burn',(.020,.014,.010),.9,nor='carpet_n',ns=9,nst=1.); em('coil',(1,.18,.02),3.); em('win',(.75,.88,1.),2.4)
RH=2.45; p=P_(); p.rbox('ceil2',(0,.5,RH+.05),(5,5,.1),0,1); p.rbox('wal2',(0,1.35,1.2),(5,.1,2.6),0,1); p.rbox('wal2',(-2.2,0,1.2),(.1,5,2.6),0,1); p.rbox('cab',(0,1.02,.43),(4.4,.60,.84),.01,2); p.rbox('top',(0,1.00,.885),(4.4,.66,.045),.008,3); p.rbox('grout',(0,1.296,1.20),(4.4,.012,.62),0,1)
for i in range(22):
    for j in range(6): p.rbox('tilek',(-2.1+i*.205+(.1 if j%2 else 0),1.288,.955+j*.102),(.198,.012,.095),.003,2)
for x in(-1.55,1.45): p.rbox('cab',(x,1.14,1.98),(1.15,.36,.80),.01,2); p.rbox('cab',(x,.955,1.98),(1.09,.02,.74),.006,2); p.tube('brass',[(x+.40,.93,1.70),(x+.40,.93,1.86)],.007,10)
p.rbox('win',(-.05,1.297,1.98),(.92,.01,.74),0,1); [p.rbox('plate',(-.05+a,1.285,1.98+b),c,.006,2) for a,b,c in((0,.39,(1.04,.05,.06)),(0,-.39,(1.04,.07,.06)),(.49,0,(.06,.044,.80)),(-.49,0,(.06,.044,.80)),(0,0,(.03,.03,.74)))]
p.cushion('chrt',(0,.86,1.005),(.30,.175,.185),.035,None,.006,20); p.rbox('blk',(0,.86,.915),(.29,.165,.02),.006,2); p.rbox('blk',(0,.86,1.099),(.245,.115,.008),.003,2); p.rbox('coil',(0,.832,1.1035),(.20,.022,.001),0,1); p.rbox('coil',(0,.888,1.1035),(.20,.022,.001),0,1); p.rbox('blk',(.155,.86,1.03),(.014,.05,.016),.004,2); p.lathe('blk',[(0,.014),(.014,.014),(.016,0)],24,Matrix.Translation((.150,.80,.965))@Matrix.Rotation(pi/2,4,'Y'))
p.lathe('plate',[(0,.908),(.06,.908),(.115,.922),(.12,.926),(.115,.928),(.055,.914),(0,.914)],48,Matrix.Translation((-.36,.84,0))); p.lathe('wdk',[(0,.908),(.045,.908),(.045,.99),(.038,.99),(.038,.92),(0,.92)],32,Matrix.Translation((.42,1.10,0))); [p.tube('wdk',[(.42+.01*i,1.10,.93),(.42+.035*(i-1),1.09+.02*i,1.18)],.006,8) for i in range(3)]; ob(p.make('kitchen'))
D=Det((.0,.62,RH)); D.e.scale=(1.35,)*3
def toast():
    p=P_(); p.cushion('burn',(0,0,0),(.108,.017,.100),.008,None,.003,14); p.cushion('burn',(0,0,.045),(.122,.0172,.045),.009,None,.003,12); p.cushion('bread',(0,0,-.012),(.1115,.0125,.110),.007,None,.0,10); return ob(p.make('toast'))
TO=[toast(),toast()]; TO[1].data=TO[0].data; PF=Puffs(110,(.22,.22,.23),.16); q=np.random.default_rng(9).uniform(0,1,(110,5)); area((1.2,-1.6,2.2),(0,.9,1.1),1.4,48,(1,.95,.88)); area((-.05,1.1,1.95),(0,.0,1.),.8,14,(.8,.9,1)); point((0,-.4,2.0),10,(1,.95,.88),.3)
def tost(t,t0): 
    y=t-t0; z=0 if y<0 else .062*(1-math.exp(-9*y)*math.cos(17*y))+ (.02*math.exp(-6*y) if y<.4 else 0)
    for i,o in enumerate(TO): o.location=(0,.832+.056*i,1.052+z); o.rotation_euler=(.02*math.sin(i*3),0,.01)
def plume(t,k,top):
    f=(q[:,0]+t*.30*(.75+.5*q[:,3]))%1; z=1.13+(RH-.03-1.13)*np.minimum(1,f*1.35); sp=np.maximum(0,f*1.35-1); w=.05+.12*f; a=q[:,1]*2*pi; P=np.stack([w*np.cos(a)*q[:,2]+.05*np.sin(t*1.4+f*6)+sp*1.6*np.cos(a),.86-.24*np.minimum(1,f*1.35)+w*np.sin(a)*q[:,2]+sp*1.4*np.sin(a),z-.03*q[:,4]],1); PF.set(P,.05+.15*f,.30*k*np.minimum(1,f*9)*np.clip(1.15-f,0,1)*(f<top),t*.5)
def base(t,red=0): setem(MT['ledr'],8*red); setem(MT['ledg'],3.*(math.sin(t*3.2)>.2)); PF.off(); tost(t,99)
def a1(t,x,u): base(t); k=smooth(u); view(V3((-.55+.35*k,-1.25+1.05*k,1.35+.40*k))+hand(t,2.),V3((0,.66,2.02+.36*k)),27+12*k)
ANIM['a1']=a1
def e1(t,x,u): base(t); tost(t,35.45); k=smooth(u); view(V3((.45-.2*k,-.10+.05*k,1.32))+hand(t,1.),V3((0,.86,1.07)),38,4.); plume(t,smooth((t-35.4)/.8),.30)
ANIM['e1']=e1
def e2(t,x,u): on=t>39.4 and (t*3.1)%1<.55; base(t,1. if on else 0); tost(t,35.45); k=smooth((t-37.3)/1.9); view(V3((.35-.15*k,-.65,1.38+.10*k))+hand(t,1.5),V3((0,.86,1.10)).lerp(V3((0,.64,2.32)),k),30+3*k); plume(t,1.,1.)
ANIM['e2']=e2
def g2(t,x,u): base(t); k=smooth(u); view(V3((-.20-.35*k,-.20-.95*k,1.75-.35*k))+hand(t,2.),V3((0,.66,2.38-.30*k)),39-12*k)
ANIM['g2']=g2
