"""a brick row house, then and now"""
NT=JOBS[0][0] in('x',); sky((.10,.32,.74),(.80,.88,.92),.55,rot=1.2+pi); EXPO=-.2; SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=4.6; SUN.color=(1,.92,.78); SUN.angle=.012; so=ob(SUN); so.rotation_euler=(.72,.05,-.62); FC=(.80,.84,.86)
sm('aw1',(.70,.08,.05),.9,nor='weave_n',ns=6,nst=.4); sm('aw2',(.86,.82,.72),.9,nor='weave_n',ns=6,nst=.4); sm('drp1',(.03,.11,.08),.4,coat=.3); sm('bluc',(.05,.16,.42),.3,coat=.8); sm('tshd',(.03,.03,.035),.6); p=P_(); r=random.Random(2)
W9,FH=6.4,3.55; WN=[(-.55,1),(1.75,1),(-2.1,2),(-.0,2),(2.05,2),(-2.1,3),(0,3),(2.05,3)]
def house(p,cx,mt,h=11.4,open_=False,s=-1,y=0.,st=True):
    p.rbox(mt,(cx,y-s*4,h/2+.5),(W9-.03,8,h),0,1); p.rbox('limes',(cx,y+s*.03,.75),(W9-.03,.12,1.5),.01,1); p.rbox('limes',(cx,y+s*.18,h+.42),(W9+.1,.62,.42),.03,2); [p.rbox('limes',(cx-2.7+.6*k,y+s*.22,h+.12),(.18,.42,.30),.02,1) for k in range(10)]; p.rbox('limes',(cx,y+s*.06,4.95),(W9-.03,.16,.14),.01,1)
    for x,f in WN: win_(p,cx+x,y,1.5+(f-1)*FH+1.75,1.05,2.05,s)
    dx=cx-2.25; p.rbox('limes',(dx,y+s*.08,3.05),(1.62,.24,3.35),.03,2); p.rbox('drp1' if mt!='brk2' else 'wodd',(dx,y+s*.18,2.55),(1.06,.10,2.12),.01,1); [p.rbox('drp1' if mt!='brk2' else 'wodd',(dx+a,y+s*.235,2.55+b),(.36,.03,.78),.02,2) for a in(-.24,.24) for b in(-.48,.48)]; ball_(p,'gold' if False else 'spst',(dx+.42,y+s*.27,2.45),.035,10); p.rbox('gln',(dx,y+s*.17,4.05),(1.06,.05,.62),0,1); [p.rbox('whtp',(dx,y+s*.20,4.05+b),(1.16,.07,.06),.01,1) for b in(-.33,.33)]; [p.rbox('whtp',(dx+a,y+s*.20,4.05),(.05,.07,.66),.01,1) for a in(-.55,0,.55)]
    if st: [p.rbox('brst',(dx,y+s*(.30+.30*k+.15),1.5-.19*k-.72*1+.0),(1.7,.32,1.44 if False else max(.1,1.48-.19*k*1)*1.),.01,1) if False else p.rbox('brst',(dx,y+s*(.45+.30*k),(1.5-.187*k)/2),(1.7,.31,1.5-.187*k),.012,1) for k in range(8)]; [p.tube('iron',[(dx+a,y+s*.45,2.35),(dx+a,y+s*2.6,1.02),(dx+a,y+s*2.6,.0)],.03,8) for a in(-.82,.82)]; [p.tube('iron',[(dx+a,y+s*(.55+.3*k),1.5-.187*k),(dx+a,y+s*(.55+.3*k),2.3-.187*k)],.013,6) for a in(-.82,.82) for k in range(7)]
house(p,0,'brk1')
for i,(cx,mt) in enumerate(((-W9,'brk2'),(W9,'brst'),(-2*W9,'brk3'),(2*W9,'brk2'),(3*W9,'brk1'),(-3*W9,'brst'),(4*W9,'brk3'),(-4*W9,'brk1'))): house(p,cx,mt,11.4+.35*((i*2)%3-1))
for i in range(-5,6): house(p,i*W9,('brk2','brk3','brk1')[i%3],11.4,s=1,y=-26.,st=False)
p.rbox('cobl',(0,-13,-.12),(200,17,.2),0,1); p.rbox('walk',(0,-2.2,-.04),(200,4.6,.16),.02,1); p.rbox('walk',(0,-23.5,-.04),(200,4.4,.16),.02,1)
for x in(-7.4,8.2,21,-21): p.tube('wodd',[(x,-3.9,0),(x+.1,-3.9,2.4),(x-.05,-3.9,4.2)],[.15,.12,.08],10); [p.cushion('leaf',(x+r.uniform(-1.1,1.1),-3.9+r.uniform(-1.,1.),4.9+r.uniform(-.9,1.3)),(1.7,1.7,1.3),.55,None,.06,5) for _ in range(9)]
for x in(4.6,-13): p.tube('iron',[(x,-4.1,0),(x,-4.1,3.0)],.05,10); p.lathe('glc',[(.10,3.0),(.17,3.35),(.06,3.55)],10,Matrix.Translation((x,-4.1,0))); p.lathe('iron',[(.19,3.52),(0,3.75)],10,Matrix.Translation((x,-4.1,0)))
ob(p.make('street')); fogify(['brk1','brk2','brk3','brst','limes','cobl','walk'],26,110,FC,.8)
def awn_(torn=0.,ph=0.):
    p=P_(); w=1.36; n=11
    for i in range(n):
        x0=-w/2+w*i/n; x1=x0+w/n; k=torn*(1. if i in(3,4,5,8) else .25 if i in(2,6) else 0.); 
        if torn>.5 and i in(4,8): L9=.45
        else: L9=1.
        P=[(0,.60),(-.30,.50),(-.62,.28),(-.84,-.06)]; P=[(a*min(1,L9*1.2) if j else a,b if j<2 else b-(k*.38*j)) for j,(a,b) in enumerate(P)][:(4 if L9==1 else 3)]; mt=('aw1','aw2')[i%2]; V=[(x,y,z) for y,z in P for x in(x0,x1)]; m=len(P); p.add(V,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(m-1)],mt); y,z=P[-1]; L9==1 and p.add([(x0,y,z),(x1,y,z),(x1,y-.01,z-.17),((x0+x1)/2,y-.01,z-.22),(x0,y-.01,z-.17)],[(0,1,2,3,4)],mt,False)
    for s in(-1,1):
        if not(torn and s>0): p.add([(s*w/2,0,.60),(s*w/2,-.30,.50),(s*w/2,-.62,.28),(s*w/2,-.84,-.06),(s*w/2,-.02,-.06)],[(0,1,2,3,4)],'aw2',False)
        p.tube('iron',[(s*w/2,-.84,-.05),(s*w/2,-.04,-.05)],.012,6)
    p.tube('iron',[(-w/2,-.84,-.05),(w/2,-.84,-.05)],.012,6); o=ob(p.make('awn')); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.008; return o
AW=[]; AT9=[]
for x,f in WN:
    z=1.5+(f-1)*FH+2.35
    for L,tn in((AW,0),(AT9,1.)): o=awn_(tn); o.location=(x,-.08,z); L.append(o)
SA=[arrow_(1.,.045,'sunb') for _ in range(7)]; HA=[arrow_(.8,.05,'ahot') for _ in range(4)]; T77=text3('77% LESS HEAT','gold',.50,.03,None,(0,0,0),(pi/2,0,0)); TU=text3('UP TO','wtx',.24,.02,None,(0,0,0),(pi/2,0,0)); SHL=LK=None; SHL=ob(P_().lathe('acol',[(1.02,-.02),(1.10,-.02),(1.10,.02),(1.02,.02)],60).make('ring')); LK=ob(P_().lathe('gold',[(.72,-.03),(.80,-.03),(.80,.03),(.72,.03)],60).make('ring2')); LK.visible_shadow=False; MP=Man('ais') if NEED&{'h1','i1'} else None; CR=Car((.05,.16,.42)) if NEED&{'d4','h1','i1','g5'} else None
def base(t,aw=1.,torn=False,rays=0.,t0=0.,wx=1.75,wz=3.25,block=True,modern=False):
    for i,o in enumerate(AW): hide([o],torn or aw<.03); k=min(1.03,pp(t,aw,9,7)) if aw>5 else 1.; o.scale=(1,max(.02,k),max(.02,k)); aw>5 and hide([o],k<.03)
    hide(AT9,not torn); hide([T77,TU,SHL,LK]); hide(HA); MP and MP.show(False); CR and (hide([CR.e],not modern),CR.set(0,0))
    if CR: CR.e.location=(3.6,-7.2,-.02); CR.e.rotation_euler=(0,0,-pi/2)
    d9=np.array([-.42,.80,-.62]); d9/=np.linalg.norm(d9)
    for i,o in enumerate(SA):
        k=rays*pp(t,t0+.08*i); hide([o],k<.03)
        if k<.03: continue
        f=(t*.75+i*.37)%1; hit=np.array([wx-.62+.21*i,-.72+.05*(i%3),wz+1.12-.10*(i%3)]) if block else np.array([wx-.45+.15*i,-.02,wz-.5+.28*(i%4)]); 
        if f<.62: s0=hit-d9*(.62-f)*4.2; aimz(o,s0-d9,s0,.95)
        elif block: n=np.array([0,-.62,.78]); e=d9-2*(d9@n)*n; g=(f-.62)/.38; s0=hit+e*g*1.5; aimz(o,s0,s0+e,.95*(1-g))
        else: hide([o])
def a7(t,x,u): base(t,1.); q=smooth(u); cu((-6.5+3.5*q,-14.5+1.5*q,2.4),(.0,0,4.9),27,t,4)
ANIM['a7']=a7
def d1(t,x,u): base(t,1.); q=smooth(u); cu((-10.5+8.5*q,-9.8,1.9+.7*q),(-1.8+2.1*q,0,3.4+.5*q),28,t,5)
ANIM['d1']=d1
def d2(t,x,u): base(t,1.); q=smooth(u); k=pp(t,123.4); hide([LK],k<.03 or t>125.9); LK.location=(1.75,-.75,3.62); LK.rotation_euler=(pi/2,0,0); LK.scale=(max(.01,k),)*3; cu((2.9-.9*q,-6.8+2.2*q,2.3+.5*q),(1.35+.4*q,0,3.25+.05*q),32,t,3)
ANIM['d2']=d2
def d3(t,x,u): base(t,1.,False,1.,126.7); q=smooth(u); cu((-1.7+.5*q,-3.9+.3*q,3.25),(1.55,-.35,3.55),34,t,2)
ANIM['d3']=d3
def d4(t,x,u): base(t,1.,False,1.-smooth((t-137.0)/.3),133.0,modern=True); s=pp(t,137.3); put(T77,(1.0,-1.6,5.0),s); put(TU,(-.55,-1.6,5.42),s); T77.rotation_euler=TU.rotation_euler=(pi/2,0,-.18); q=smooth(u); cu((-2.4+1.2*q,-7.4+.9*q,2.7),(1.0,-.3,4.15),30,t,3)
ANIM['d4']=d4
def f4(t,x,u):
    base(t,1.,t>247.5); y=t-247.5; q=smooth(u)
    if y>0: a=.12*math.exp(-2*y)*math.sin(11*y); [setattr(o,'rotation_euler',(a+.03*math.sin(t*2+i),0,0)) for i,o in enumerate(AT9)]
    cu((-.4+.6*q,-4.2+.3*q,2.6),(1.6,-.3,3.4),33,t,2)
ANIM['f4']=f4
def g5(t,x,u): base(t,272.62,False,1.,272.2,modern=True); cu((-1.3+.2*u,-4.6,3.0),(1.55,-.3,3.5),33,t,2)
ANIM['g5']=g5
def h1(t,x,u):
    base(t,1.,False,modern=True); MP.show(True); MP.walk('07_01',x*.92,3.9-1.05*x*.0,-2.6,.04,-pi/2,t0=.3,speed=.88,lk=(.55*smooth((t-282.9)/.7),-.25*smooth((t-282.9)/.7))); h=np.array(MP.a.Pw[MP.a.I['Hips']]); q=smooth(u); cu((h[0]-2.6+.5*q,-6.3+.4*q,1.75),(h[0]-.7,-1.2,1.65+.45*q),29,t,4)
ANIM['h1']=h1
def i1(t,x,u): base(t,1.,modern=True); q=smooth(u); cu((-3.+2.*q,-10.5-3.5*q,2.2+1.2*q),(.0,0,4.0+.6*q),28,t,4)
ANIM['i1']=i1
