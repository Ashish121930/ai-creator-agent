exec(open(DIR9+'/common.py').read())
env('studio_small_03_1k',.75,1.0,(.030,.110,.34),(.006,.018,.075))
area((3,-5,5),(0,0,0),3.,330,(1,.96,.9)); area((-4.5,3,3),(0,0,0),3.,220,(.5,.72,1)); area((4,4,1.5),(0,0,0),2.,120,(1,.75,.5))
sm('asphx',(.055,.057,.062),.7,nor='carpet_n',ns=1.6,nst=.7,grime=.35,gs=.35); FA=mix_fade(MT['asphx']); FS=mix_fade(MT['seal']); em('fld',(.20,.62,1.),2.2); em('puls',(1.,.80,.15),5.); sm('cabn',(.50,.53,.52),.45,coat=.2,grime=.1); sm('cabd',(.03,.033,.036),.5); em('ledr',(1,.03,.02),3.); em('ledg',(.05,1,.3),0.); em('scr2',(.3,.9,1.),1.1)
X0,X1,Y0,Y1=-1.85,2.75,-1.75,3.6; cx,cy=(X0+X1)/2,(Y0+Y1)/2; p=P_(); p.rbox('asphx',(cx,cy,-.045),(X1-X0,Y1-Y0,.09),.006,1); AS=ob(p.make('asph')); p=P_(); p.rbox('gravel',(cx,cy,-.17),(X1-X0,Y1-Y0,.155),.008,1); p.rbox('soil',(cx,cy,-.42),(X1-X0,Y1-Y0,.34),.02,2); ob(p.make('ground')); r=random.Random(2); p=P_()
for i in range(420): 
    s=r.uniform(.012,.034); f=r.choice((0,1)); q=(r.uniform(X0,X1),Y0-.001,r.uniform(-.24,-.10)) if f else (X1+.001 if r.random()<.5 else X0-.001,r.uniform(Y0,Y1),r.uniform(-.24,-.10)); p.cushion(r.choice(('gravel','conc','soil')),q,(s*1.3,s*1.3,s),s*.45,None,0,3)
ob(p.make('stones')); L=LS; w=.034; p=P_()
for a,b in(((-L,0),(w,2*L)),((L,0),(w,2*L)),((0,-L),(2*L,w)),((0,L),(2*L,w)),((L+.62,-L),(1.24,w))): p.rbox('seal',(*a,.001),(*b,.004),.001,1)
ob(p.make('cuts')); rr=lambda k:[(L+.02*k,-L-.012*k),(L+.02*k,L),(-L,L),(-L,-L-.012*k),(L+.02*k+.02,-L-.012*k)]
p=P_()
for k in range(3):
    z=-.030-.016*k; P=[(L+1.25,-L+.010*(k-1),z),(L,-L+.010*(k-1),z),(L,L,z),(-L,L,z),(-L,-L,z),(L-.05,-L,z)]; Q=[]
    for i,q in enumerate(P):
        if 0<i<len(P)-1:
            a=(V3(P[i-1])-V3(q)).normalized(); b=(V3(P[i+1])-V3(q)).normalized(); Q+=[tuple(V3(q)+a*.05),tuple(V3(q)+(a+b)*.013),tuple(V3(q)+b*.05)]
        else: Q.append(q)
    p.tube('wirer',Q,.0075,10)
p.tube('wirer',[(L+1.25,-L,-.045),(L+1.38,-L,-.06),(L+1.40,-L,.10)],.012,10); ob(p.make('wires'))
# controller cabinet
KX=L+1.40; KY=-L+.02; p=P_(); p.rbox('conc',(KX,KY,.05),(.62,.52,.10),.012,2); p.rbox('cabn',(KX,KY+.02,.66),(.52,.40,1.10),.015,3); p.rbox('cabn',(KX,KY+.02,1.225),(.57,.46,.035),.012,2); p.rbox('cabd',(KX,KY-.182,.70),(.42,.012,.86),.006,2)
for i,z in enumerate((.98,.80,.62)): p.rbox('cabn',(KX,KY-.192,z),(.37,.012,.13),.006,2); [p.rbox('blk',(KX-.13+.05*j,KY-.200,z),(.022,.008,.06),.002,1) for j in range(4)]
p.rbox('scr2',(KX+.10,KY-.200,.985),(.11,.006,.07),.003,1); p.lathe('ledr',[(0,.012),(.016,.008),(.020,0)],24,Matrix.Translation((KX-.10,KY-.198,.40))@Matrix.Rotation(pi/2,4,'X')); p.lathe('ledg',[(0,.012),(.016,.008),(.020,0)],24,Matrix.Translation((KX+.02,KY-.198,.40))@Matrix.Rotation(pi/2,4,'X')); ob(p.make('cabinet'))
LAMPL=point((KX,KY-.35,.40),0.,(1,.1,.05),.05)
C=Car((.55,.56,.58))
# field rings around the wire
SEG=[]; 
for a,b in(((L,-L),(L,L)),((L,L),(-L,L)),((-L,L),(-L,-L)),((-L,-L),(L,-L))):
    for i in range(4): u=(i+.5)/4; SEG.append(((a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u),(b[1]-a[1],-(b[0]-a[0]))))
RG=[(Tube('fld',.0055,44),c,V3((n[0],n[1],0)).normalized(),k) for c,n in SEG for k in(0,1)]; em_f=[n for n in MT['fld'].node_tree.nodes if n.type=='EMISSION'][0]
def field(t,amp,sq):
    """amp 0..1 size, sq 0..1 pressed down by metal"""
    a=np.linspace(0,2*pi,44)
    for tb,c,n,k in RG:
        tb.o.hide_render=amp<=.02; 
        if amp<=.02: continue
        R=(.17+.17*k)*amp*(1+.07*math.sin(t*5-k*1.4+c[0]*2)); sn=np.sin(a); z=R*sn*np.where(sn>0,1-.62*sq,1+.10*sq); h=R*np.cos(a)*(1+.34*sq*np.maximum(0,sn)); tb.set(np.stack([c[0]+n[0]*h,c[1]+n[1]*h,-.045+z],1))
    c0=np.array((.12,.50,1.)); c1=np.array((1.,.36,.03)); em_f.inputs[0].default_value=(*(c0+(c1-c0)*sq),1)
em('dotp',(1.,.78,.12),5.); DT=Dots('dotp',.020,16,3); PT=[(L,-L),(L,L),(-L,L),(-L,-L),(L,-L)]
def cur(t,on=1):
    P=[]
    for i in range(16):
        s=((i/16+t*.16)%1)*4; k=int(s); f=s-k; a,b=PT[k],PT[k+1]; P.append((a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,-.040))
    DT.set(P if on else [(0,0,-99)]*16)
SG=ob(P_().lathe('puls',[(.032*math.sin(a),-.032*math.cos(a)) for a in np.linspace(0,pi,14)],20).make('pulse')); CB=[V3((L,-L,-.04)),V3((L+1.25,-L,-.045)),V3((KX,KY,-.02)),V3((KX,KY-.21,.40))]
def bicycle():
    p=P_(); sm('bik',(.02,.35,.55),.25,coat=.6); R=.34
    for y in(-.52,.52):
        p.tube('rub',[(0,y+R*math.cos(a),R+R*math.sin(a)) for a in np.linspace(0,2*pi,61)],.017,12,False); p.tube('spst',[(0,y+(R-.022)*math.cos(a),R+(R-.022)*math.sin(a)) for a in np.linspace(0,2*pi,61)],.009,8,False); p.tube('spst',[(-.035,y,R),(.035,y,R)],.018,14)
        for i in range(22): a=2*pi*i/22; p.tube('spst',[((-1)**i*.022,y,R),(0,y+(R-.03)*math.cos(a+.12*(-1)**i),R+(R-.03)*math.sin(a+.12*(-1)**i))],.0011,5)
    bb=(0,.10,.28); st=(0,.20,.80); hd=(0,-.36,.80); hl=(0,-.40,.68)
    for a,b,r_ in((bb,st,.016),(bb,hl,.020),(st,hd,.015)): p.tube('bik',[a,b],r_,14)
    p.tube('bik',[hd,hl],.021,14)
    for s in(-1,1): p.tube('bik',[(s*.03,.52,R),(s*.02,.12,.28)],.009,10); p.tube('bik',[(s*.03,.52,R),(s*.015,.20,.76)],.008,10); p.tube('bik',[(s*.045,-.52,R),(s*.045,-.42,.62),(0,-.40,.68)],.011,10)
    p.tube('spst',[st,(0,.23,.93)],.012,10); p.cushion('blk',(0,.24,.95),(.13,.27,.05),.022,None,.008,8); p.tube('spst',[hd,(0,-.35,.90),(0,-.42,.93)],.013,10); p.tube('spst',[(-.29,-.36,.95),(-.15,-.42,.94),(0,-.42,.93),(.15,-.42,.94),(.29,-.36,.95)],.011,10); [p.tube('rub',[(s*.18,-.405,.942),(s*.29,-.36,.95)],.016,12) for s in(-1,1)]
    p.lathe('spst',[(.085,-.003),(.095,-.003),(.095,.003),(.085,.003)],40,Matrix.Translation((.05,.10,.28))@Matrix.Rotation(pi/2,4,'Y')); p.tube('spst',[(.06,.10,.28),(.065,.20,.15)],.008,8); p.tube('spst',[(-.06,.10,.28),(-.065,.0,.41)],.008,8); p.rbox('blk',(.11,.20,.15),(.09,.07,.02),.005,2); p.rbox('blk',(-.11,.0,.41),(.09,.07,.02),.005,2); return p.make('bike')
sm('spst',(.80,.81,.83),.28,1); sm('rub',(.012,.012,.013),.6); BK_=ob(bicycle())
cam_=lambda c,r,az,el,lens,t=0,fs=None,a=1.: view(orbit(c,r,az,el)+hand(t,.12*a*r),c,lens,fs,r)
def base(t,xr=0.,cy_=None,amp=0.,sq=0.,run=True,bike=None,sig=None,led=0):
    FA.default_value=1-.62*xr; FS.default_value=1-.55*xr; hide(C.o,cy_ is None); cy_ is None or C.set(cy_); field(t,amp,sq); cur(t,run and xr>.2); hide([DT.b],not(run and xr>.2)); hide([BK_],bike is None)
    if bike is not None: BK_.location=(.15,bike,0); BK_.rotation_euler=(.0,.07,0)
    hide([SG],sig is None)
    if sig is not None: s=sig*3; k=min(2,int(s)); SG.location=CB[k].lerp(CB[k+1],min(1,s-k)); SG.scale=(1+.25*math.sin(t*30),)*3
    setem(MT['ledr'],0. if led else 3.5); setem(MT['ledg'],7. if led else 0.); LAMPL.data.energy=1.6; LAMPL.data.color=(.1,1,.35) if led else (1,.1,.05); C.emis('Headlight',10.); C.emis('Brakelight',5.)
O=V3((.1,.2,-.10))
def b3(t,x,u): k=smooth((t-14.5)/.8); base(t,k); q=smooth(u); cam_(O+V3((.1,.0,.05)),6.4-1.3*q,.48-.35*q,.66-.05*q,50,t)
ANIM['b3']=b3
def b5(t,x,u): k=smooth((t-21.75)/.5); base(t,1,None,k); cam_(O,4.9-.4*u,-.35+.35*u,.50,50,t)
ANIM['b5']=b5
def yc(t): return 7.2+(.62-7.2)*smooth((t-23.4)/2.25)
def c1(t,x,u): y=yc(t); s=smooth((3.2-y)/2.2); base(t,1,y,1,s); cam_(V3((.0,.55,.20)),7.2-.5*u,-1.02+.18*u,.22,42,t)
ANIM['c1']=c1
def c2(t,x,u): base(t,1,.62,1,1); cam_(V3((-.35,-.55,.02)),3.0-.35*u,-.62+.30*u,.12,42,t)
ANIM['c2']=c2
def c3(t,x,u): s=smooth((t-28.3)/1.35); lit=t>29.72; base(t,1,.62,1,1,True,None,s if not lit else None,lit); q=smooth((t-28.25)/1.3); cam_(V3((1.0,-.7,.0)).lerp(V3((KX-.02,KY-.1,.60)),q),3.6-1.0*q,.35-.15*q,.24-.10*q,42,t)
ANIM['c3']=c3
def d1(t,x,u): y=8.2+(4.35-8.2)*smooth((t-31.6)/1.6); base(t,1,y,1,0); q=smooth(u); cam_(V3((.15,1.5,.15)),8.6-.8*q,-.95+.25*q,.36,42,t)
ANIM['d1']=d1
def d2(t,x,u): y=2.6+(.05-2.6)*smooth((t-35.6)/1.2); base(t,1,None,1,.10*smooth((1.0-y)/.8),True,y); q=smooth(u); cam_(V3((.1,.15,.28)),4.7-.6*q,-.80+.45*q,.26,45,t)
ANIM['d2']=d2
def d4(t,x,u): base(t,1,.62,1,1); cam_(V3((-.7,-.85,.02)),2.1-.25*u,-.35+.3*u,.16,42,t)
ANIM['d4']=d4
