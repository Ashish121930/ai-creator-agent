"""the wooden box on the river bed, cut open at y=0"""
env('studio_small_03_1k',.30,1.0,(.030,.150,.36),(.006,.022,.060)); EXPO=.15; os.environ['TMB']='24'
WX=3.9; CH=2.75; RT=1.7; W0=9.4; SX=1.45; sm('rivw',(.02,.24,.44),.04,alpha=.52,coat=1.,emit=(.01,.16,.34,.18)); sm('steam',(.5,.5,.5),.6)
G=empty(); p=P_(); r=random.Random(3)
for j in range(5):                      # roof: crossed courses of timber
    z=CH+RT*(j+.5)/5; h=RT/5-.02
    if j%2: [p.rbox('timc' if False else('tim1' if (i+j)%2 else 'tim2'),(-WX+.34*(i+.5)*1.0+.0,2.1,z),(.33,4.2,h),.015,1) for i in range(int(2*WX/.34)+1) if abs(-WX+.34*(i+.5)-SX)>.80]
    else: [p.rbox('tim1' if (i+j)%3 else 'tim2',(x0+w/2,.21+.42*i,z),(w-.01,.41,h),.015,1) for i in range(10) for x0,w in((-WX,WX+SX-.74),(SX+.74,WX-SX-.74))]
for s in(-1,1):                         # tapering walls with an iron shoe
    for j in range(7):
        z0=CH*j/7; w=.35+.75*(j+.5)/7; p.rbox('tim1' if j%2 else 'tim2',(s*(WX-w/2),2.1,z0+CH/14),(w,4.2,CH/7-.012),.012,1)
    p.rbox('iron',(s*(WX-.12),2.1,.02),(.26,4.22,.20),.02,2)
p.rbox('tim2',(0,4.15,CH/2),(2*WX,.12,CH),.0,1); [p.rbox('tim1',(x,4.02,CH/2),(.24,.20,CH),.02,1) for x in(-2.7,-.9,.9,2.7)]; ob(p.make('box'),par=G)
p=P_(); q=[(SX+.72*math.cos(a),.75+.72*math.sin(a)) for a in np.linspace(0,pi*1.0,24)]
V=[(x,y+0,z) for z in(CH-.35,W0+1.6) for x,y in q]; n=len(q); p.add(V,[(k,k+1,n+k+1,n+k) for k in range(n-1)],'iron'); [p.tube('iron',[(SX+.74*math.cos(a),.75+.74*math.sin(a),z) for a in np.linspace(0,pi,24)],.03,8) for z in(CH-.35,CH+RT+.1,CH+RT+2.2,CH+RT+4.4)]
[p.tube('spst',[(SX-.28,1.36,z),(SX+.28,1.36,z)],.018,10) for z in np.arange(.25,W0+1.5,.32)]; [p.tube('spst',[(x,1.36,.05),(x,1.36,W0+1.6)],.022,10) for x in(SX-.28,SX+.28)]; p.tube('iron',[(-1.9,.5,W0+1.6),(-1.9,.5,CH-.22)],.10,20); p.lathe('iron',[(.10,0),(.16,-.10),(.15,-.10),(.09,0)],24,Matrix.Translation((-1.9,.5,CH-.2))); ob(p.make('shaft'),par=G)
LM=[(-2.9,1.4,2.35),(-.35,2.6,2.35),(2.95,1.6,2.35)]; p=P_()
for x,y,z in LM: p.tube('iron',[(x,y,CH),(x,y,z+.14)],.008,8); p.lathe('iron',[(.0,.16),(.05,.15),(.075,.11),(.07,.105)],20,Matrix.Translation((x,y,z))); p.lathe('lmpf',[(0,-.05),(.035,-.04),(.045,.02),(.03,.08),(0,.10)],18,Matrix.Translation((x,y,z))); p.lathe('iron',[(0,-.07),(.055,-.07),(.055,-.05),(0,-.05)],18,Matrix.Translation((x,y,z)))
ob(p.make('lamps'),par=G); LP=[point((x,y-.35,z-.06),62,(1,.74,.42),.08) for x,y,z in LM]; [setattr(o,'parent',G) for o in LP]
# stones
SB=[]; me={}
for j in range(9):
    z=CH+RT+.29+.58*j; k=0
    for x0,x1 in((-WX+.25,SX-.76),(SX+.76,WX-.25)):
        L=x1-x0; n=max(1,round(L/1.15)); cuts=[x0+L*q/n for q in range(n+1)] if j%2 else [x0]+[x0+L*(q+.5)/n for q in range(n)]+[x1]
        for a,b in zip(cuts,cuts[1:]):
            if b-a<.1: continue
            o=ob(P_().rbox('ston' if r.random()<.6 else 'ston2',(0,2.1,0),(b-a-.02,4.15,.565),.03,2).make('st'),((a+b)/2,0,z),par=G); SB.append((o,j,k,(a+b)/2,z)); k+=1
BL=ob(P_().rbox('mudc',(-WX-5,3,-4.4),(10,6,11.2),0,1).rbox('mudc',(WX+5,3,-4.4),(10,6,11.2),0,1).make('bed')); INN=ob(P_().rbox('mudc',(0,3,-5),(2*WX-.0,6,10),0,1).make('inn')); p=P_()
for i in range(60): x,y=r.uniform(-WX+.6,WX-.6),r.uniform(.3,3.9); w=r.uniform(.10,.42); p.cushion('mud',(x,y,.0),(w*1.5,w*1.2,w*.55),w*.25,None,.01,6)
p.add([(-WX+.3,.02,.012),(WX-.3,.02,.012),(WX-.3,4.1,.012),(-WX+.3,4.1,.012)],[(0,1,2,3)],'mud',False); CL=ob(p.make('clods')); p=P_()
for i in range(40): s=r.choice((-1,1)); x=s*r.uniform(WX+.3,WX+8); w=r.uniform(.15,.5); p.cushion('ston2',(x,r.uniform(.3,4),1.2),(w*1.4,w*1.2,w*.8),w*.3,None,0,5)
ob(p.make('rocks')); ob(P_().rbox('rivw',(-WX-5.005,3.,1.2+(W0-1.2)/2),(9.99,5.98,W0-1.2),0,1).rbox('rivw',(WX+5.005,3.,1.2+(W0-1.2)/2),(9.99,5.98,W0-1.2),0,1).make('water')); FS=Dots('airb',.030,90,1); fq=np.random.default_rng(3).uniform(0,1,(90,4))
area((-3.,-6.,9.),(0,1,5),3.,620,(1,.95,.88)); area((5.,-7.,4.),(0,1,3),3.,260,(.6,.78,1)); area((0,-4,2.2),(0,1.2,1.2),2.6,55,(1,.86,.66))
AD=Dots('airb',.028,620,2); aq=np.random.default_rng(4).uniform(0,1,(620,5)); ARW=[arrow_(1.0,.13) for _ in range(5)]; ARU=[arrow_(.62,.09,'ablu') for _ in range(6)]; CR=empty(); p=P_(); p.tube('iron',[(0,2.1,.0),(0,2.1,14)],.03,8); p.tube('iron',[(-.5,2.1,-.75),(0,2.1,-.0),(.5,2.1,-.75)],.02,8); p.rbox('ston',(0,2.1,-1.05),(1.22,4.15,.565),.03,2); ob(p.make('crane'),par=CR)
ME=[Pax(n) for n in('man0','man1','man2','father','mec')]; HT=[hat(P,i%2) for i,P in enumerate(ME)]; SV=[Shovel() for _ in range(4)]; BT=[Boots(P) for P in ME]; PL=[(-2.05,1.00,-.42,0.),(-.45,1.75,.38,.37),(2.75,1.35,-.25,.62),(.70,2.85,.15,.81)]
def base(t,d=0.,n=99,air=0.,men=True,climb=None,dn=0.,up=0.):
    """d = how far the box has sunk; n = stone rows placed"""
    G.location=(0,0,-d); INN.location=(0,0,-d); CL.location=(0,0,-d); hide([o for o,j,i,x,z in SB]); 
    for o,j,i,x,z in SB: hide([o],j+i/7>=n)
    hide([CR]); q=fq; FS.set(np.stack([np.where(q[:,0]<.5,-1,1)*(WX+.3+5*q[:,1]+.1*np.sin(t+q[:,3]*9)),.1+1.5*q[:,2],1.4+(W0-1.6)*((q[:,3]+.03*t)%1)],1)); 
    if air>0:
        a=aq; f=(a[:,0]+t*(.35+.2*a[:,4]))%1; inp=np.arange(620)<140; X=np.where(inp,-1.9+.05*np.sin(a[:,1]*40),-WX+1.+(2*WX-2.)*a[:,1]+.25*np.sin(t*1.3+a[:,3]*9)); Z=np.where(inp,W0+1.4-(W0+1.6-CH+.3)*f,.25+(CH-.5)*a[:,2]+.12*np.sin(t*1.7+a[:,0]*9)); Y=np.where(inp,.36,.12+1.5*a[:,3]); P=np.stack([X,Y,Z-d],1); P[(~inp)&(a[:,4]>air)]=(0,0,-99); AD.set(P)
    else: AD.set(np.full((620,3),-99.))
    for i,a in enumerate(ARW): s=dn(i) if callable(dn) else dn; hide([a],s<.03); a.scale=(1.35*max(.02,s),)*3; a.rotation_euler=(pi,0,0); a.location=((-3.0,-1.75,-.5,.35,2.9)[i],-.25,9.0-d+.10*math.sin(t*5+i))
    for i,a in enumerate(ARU): s=up(i) if callable(up) else up; hide([a],s<.03); a.scale=(max(.02,s),)*3; a.location=((-3.0,-2.5,-1.2,.1,2.6,3.1)[i],.05,1.95-d+.05*math.sin(t*5+i))
    for k,(P,(x,y,rz,ph)) in enumerate(zip(ME,PL)):
        v=men; hide(P.a.objs+[HT[k][0]],not v); hide([SV[k].o],not v); v and dig(P,SV[k],t,(x,y,-d+.01),rz,ph,.60+.03*k,HT[k][1],k+1); BT[k].set(v)
    P=ME[4]; hide(P.a.objs+[HT[4][0]],climb is None)
    if climb is not None:
        z=climb; s=math.sin(t*4.2); act(P.a,t,(SX,.98,z-d),pi,L=np.array([SX-.22,1.30,z-d+1.42+.16*s]),R=np.array([SX+.22,1.30,z-d+1.42-.16*s]),lean=.02,feet=((.10,-.16),(-.10,-.16)),lift=(.16+.16*s,.16-.16*s),lk=(0,.25),seed=9,lp=(.8,.3,-.8),rp=(-.8,.3,-.8)); HT[4][1]()
    BT[4].set(False)
def cam9(a,b,lens,t,amp=3,fs=None): view(V3(a)+hand(t,amp),V3(b),lens,fs)
def a1(t,x,u): base(t); q=smooth(u); cam9((-1.7+.6*q,-3.9+.1*q,1.62),(-1.35+.35*q,1.3,1.10),32,t)
ANIM['a1']=a1
def a2(t,x,u): base(t,up=0); q=smooth(min(1,u*1.12)); cam9((-1.1+1.1*q,-3.9-16.0*q,1.62+3.9*q),(-1.0+1.0*q,1.2,1.10+3.7*q),33-1*q,t,4)
ANIM['a2']=a2
def c2(t,x,u): base(t,0,6.,air=smooth((t-21.9)/1.4),men=True,up=lambda i:bump(t,23.2+.07*i,11,8)); q=smooth(u); cam9((-1.6+.6*q,-12.5+2.*q,4.4-1.0*q),(-1.2+.3*q,1,4.1-1.3*q),32,t)
ANIM['c2']=c2
def c3(t,x,u): base(t,0,6.,air=.35,climb=3.6-1.55*x); q=smooth(u); cam9((1.9-.3*q,-6.4,3.6-.9*q),(SX-.2,1,3.35-1.1*q),33,t)
ANIM['c3']=c3
def c4(t,x,u): base(t,0,6.); q=smooth(u); cam9((-1.5+.3*q,-2.5+.1*q,1.35),(-2.05+.15*q,.95,.72),30,t)
ANIM['c4']=c4
def c5(t,x,u): k=min(1,x/1.55); n=6.0+(1./11 if False else 0)+ (3 if False else 0); rows=6+min(3.,x*1.05); base(t,.0,rows); o=x*1.05%.34/.34; hide([CR],False); i=int(x/1.05); f=(x/1.05)%1; X9=(-2.4,-.6,2.9,-1.6)[i%4]; Z9=CH+RT+.58*(6+rows-6)+.6+1.05; CR.location=(X9,0,Z9+2.6*(1-smooth(f/.75))); q=smooth(u); cam9((-2.4+1.2*q,-15.5,9.2+.6*q),(0,1.4,7.2+.8*q),31,t,4)
ANIM['c5']=c5
def c6(t,x,u): d=.95*smooth(x/2.4); base(t,d,9.); q=smooth(u); cam9((1.8-1.6*q,-19.5,4.8),(0,1.2,3.9),31,t,4+3*math.sin(pi*u))
ANIM['c6']=c6
def c7(t,x,u): base(t,.95+.05*x,99.,dn=lambda i:bump(t,34.75+.08*i,11,8)); q=smooth(u); cam9((-.6+.6*q,-20.5+2.0*q,6.2-1.6*q),(0,1.2,5.4-1.5*q),32,t,4)
ANIM['c7']=c7
