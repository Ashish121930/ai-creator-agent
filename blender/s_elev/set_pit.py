"""bottom of the shaft"""
env('empty_warehouse_01_1k',.30,0.,(.015,.05,.14),(.004,.012,.04)); EXPO=.25
ob(shaft_mesh(6)); ob(P_().rbox('conc',(0,0,-1.55),(2.7,2.4,.3),.01,1).rbox('conc',(0,1.12,-.8),(2.6,.10,1.7),0,1).rbox('brick',(-1.30,0,-.8),(.10,2.3,1.7),0,1).rbox('brick',(1.30,0,-.8),(.10,2.3,1.7),0,1).rbox('grail',(-.955,0,-.7),(.062,.016,1.5),0,1).rbox('grail',(.955,0,-.7),(.062,.016,1.5),0,1).make('pit')); CA=empty(); ob(car_mesh(),par=CA)
area((-1.4,-3.4,3.6),(0,0,.6),1.5,170,(1,.93,.84)); area((2.3,-2.9,-.4),(0,0,.2),1.3,90,(.55,.75,1)); point((0,-.1,1.9),0.,(1,.93,.82),.2); area((0,-1.8,-1.1),(0,0,-.7),.8,16,(1,.9,.8))
PF=Puffs(90,(.55,.72,.95),.25); q=np.random.default_rng(6).uniform(0,1,(90,5)); DU=Puffs(60,(.40,.37,.33),.10); 
def coil(n=7):
    """slack cables heaped in loops on the pit floor"""
    T=[]
    r=random.Random(5)
    for j in range(5):
        P=[]; N=300; ph=r.uniform(0,6.28); 
        for i in range(N): u=i/(N-1); a=ph+u*2*pi*n*(1 if j%2 else -1); R_=.42+.24*math.sin(u*9+j)+.12*math.sin(u*23+2*j); P.append((R_*1.15*math.cos(a)+.10*math.sin(u*5+j),R_*.95*math.sin(a)+.08*math.cos(u*7+j),.02+.62*u+.05*math.sin(a*2.3+j)))
        T.append(P)
    return T
ARW=[]; CO=coil(); CT=[Tube('rope',.0125,300) for _ in CO]
def cables(k):
    """k 0..1 height of the heap (1 = loose, .5 = squeezed)"""
    for tb,P in zip(CT,CO): P=np.array(P); P[:,2]=-1.40+P[:,2]*k; P[:,:2]*=1+.16*(1-k); tb.set(P); tb.o.hide_render=False
def car(z): CA.location=(0,0,z)
def base(t): PF.off(); DU.off(); hide(ARW)
def e5(t,x,u): base(t); car(-.52); cables(.62); f=1-math.exp(-1.2*(x+.25)); a=q[:60,0]*2*pi; DU.set(np.stack([np.cos(a)*1.2*f*q[:60,1]*1.2,-.3-1.6*f*q[:60,2],-1.1+2.4*f*q[:60,3]],1),.25+.55*f,.42*math.exp(-.75*x),t*.3); k=smooth(u); view(V3((-.8+.5*k,-5.4+.7*k,.45+.15*k))+hand(t,2),V3((0,0,.25)),27)
ANIM['e5']=e5
sm('arr',(1.,.75,.05),.3,emit=(1,.7,.03,.7))
for i in range(3): ARW.append(ob(P_().lathe('arr',[(0,0),(.075,.11),(.034,.11),(.034,.26),(0,.26)],28).make('a')))
def f1(t,x,u):
    base(t); y=x-.2; z=3.6-3.3*smooth(y/2.6)-.25*smooth((y-2.2)/1.4); z=z-.10*math.sin(max(0,y-2.6)*5)*math.exp(-1.6*max(0,y-2.6))*(y>2.6); car(z); cables(1.); H=max(.4,z+1.30-.35); s=np.stack([(q[:,0]-.5)*2.0+.05*np.sin(t*5+q[:,3]*9),(q[:,1]-.5)*1.5-.1,-1.30+H*q[:,2]],1); PF.set(s,.34,min(.60,.16+.42/H),t*.4)
    for i,a in enumerate(ARW): k=max(0,min(1.1,bump(t,46.6+.12*i,10,7))); hide([a],k<=.02); a.scale=(k,)*3; a.location=((i-1)*.48,-.80,z-.42-.06*math.sin(t*7)); a.rotation_euler=(pi,0,0); a.rotation_euler=(0,0,0); a.location.z=z-.40; a.rotation_euler=(0,0,0)
    k=smooth(u); view(V3((.55-.4*k,-5.8+.5*k,.50-.1*k))+hand(t,2),V3((0,0,.55-.45*k)),29)
ANIM['f1']=f1
def f2(t,x,u):
    base(t); hide(ARW); y=x-.25; z=.75-1.22*smooth(y/.85) if y<.85 else -.47+.13*math.exp(-1.5*(y-.85))*math.sin(9*(y-.85)); car(z); k=min(1.,max(.45,(z+1.40-.32)/.66)); cables(k); q2=smooth(u); view(V3((-1.0+.7*q2,-3.4+.3*q2,-.35))+hand(t,1.5),V3((0,0,-.72)),30)
ANIM['f2']=f2
