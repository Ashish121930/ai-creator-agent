exec(open(DIR9+'/common.py').read())
EXPO=.55; env('dikhololo_night_1k',.80,1.0); area((-6,-14,14),(0,2,0),9,900,(.45,.62,1.))
C=Car((.55,.56,.58)); p=P_(); p.rbox('asph',(0,-10,-.05),(60,90,.1),0,1); G_=ob(p.make('road'))
p=P_()
for x in(-1.85,5.4): 
    for y in np.arange(-1.6,40,.1)[:1]: p.rbox('paintw',(x,19,.002),(.11,41.5,.004),0,1)
for i in range(9): p.rbox('paintw',(1.78,1.2+i*4.6,.002),(.11,2.4,.004),0,1)
p.rbox('housing',(-1.98,19,.0025),(.09,41.5,.004),0,1); p.rbox('paintw',(1.75,-2.15,.0022),(7.3,.42,.004),0,1)
for i in range(13): p.rbox('paintw',(-6.6+i*1.15,-4.4,.002),(.55,2.7,.004),0,1)
# saw cuts, sealed: a box in this lane, a circle in the next
L=LS; w=.030
for a,b in(((-L,0),(w,2*L)),((L,0),(w,2*L)),((0,-L),(2*L,w)),((0,L),(2*L,w))): p.rbox('seal',(*a,.0015),(*b,.005),.002,1)
p.rbox('seal',(L+2.3,-L,.0014),(4.6,w,.005),.002,1); an=np.linspace(0,2*pi,73); p.tube('seal',[(3.62+.92*math.cos(q),.92*math.sin(q),-.004) for q in an],.014,8,False); ob(p.make('marks'))
GLW=[]; p=P_()
for a,b in(((-L,0),(.055,2*L+.055)),((L,0),(.055,2*L+.055)),((0,-L),(2*L,.055)),((0,L),(2*L,.055))): p.rbox('glow',(*a,.006),(*b,.004),.0,1)
GB=ob(p.make('gbox')); p=P_(); p.tube('glow',[(3.62+.92*math.cos(q),.92*math.sin(q),.000) for q in an],.026,8,False); GC=ob(p.make('gcir'))
# curbs, sidewalk, poles, lights
p=P_()
for sx,x0 in((1,5.9),(-1,-9.6)):
    for y0,y1 in((-1.5,42),(-60,-14)): p.rbox('conc',(x0+sx*4,(y0+y1)/2,.07),(8,y1-y0,.15),.03,2)
p.tube('polm',[(6.6,-13.2,0),(6.6,-13.2,6.1)],[.13,.10],20); p.tube('polm',[(6.6,-13.2,5.7),(3.,-13.2,6.05),(-1.2,-13.2,6.15)],[.09,.07,.05],16)
signal(p,.1,-13.05,5.35,1.25); signal(p,3.7,-13.05,5.30,1.25); p.tube('polm',[(6.6,-13.1,3.0),(6.6,-12.8,3.0)],.03,8)
# traffic camera on the arm
p.rbox('camw',(1.9,-12.95,6.28),(.13,.36,.13),.03,3); p.rbox('camw',(1.9,-12.86,6.37),(.16,.40,.02),.008,2); p.lathe('lens',[(0,.02),(.03,.018),(.045,0)],28,Matrix.Translation((1.9,-12.77,6.28))@Matrix.Rotation(-pi/2,4,'X')); p.tube('polm',[(1.9,-13.1,6.05),(1.9,-13.0,6.22)],.03,10)
sm('camw',(.72,.73,.75),.35,coat=.3); sm('lens',(.01,.012,.03),.04,coat=1); em('slamp',(1.,.74,.42),9.)
for x,y,s in((6.4,6,-1),(-9.9,14,1),(6.4,26,-1),(-9.9,-18,1),(6.4,-26,-1)): p.tube('polm',[(x,y,0),(x,y,7.6),(x+s*1.0,y,8.1),(x+s*2.0,y,8.15)],[.10,.07,.05,.05],14); p.rbox('polm',(x+s*2.2,y,8.13),(.75,.28,.10),.04,2); p.rbox('slamp',(x+s*2.2,y,8.072),(.60,.20,.02),.005,1)
for x,y,s in((6.4,6,-1),(-9.9,14,1),(-9.9,-18,1),(6.4,-26,-1)): q=bpy.data.lights.new('sp','SPOT'); q.energy=3400; q.color=(1,.76,.48); q.spot_size=2.3; q.spot_blend=.8; q.shadow_soft_size=.25; ob(q,(x+s*2.2,y,8.0))
sm('camw',(.72,.73,.75),.35)
# buildings with lit windows
rb=random.Random(5); sm('bld1',(.10,.085,.075),.85,grime=.3); sm('bld2',(.075,.085,.10),.8,grime=.3); sm('bld3',(.13,.12,.11),.85,grime=.3); em('w1',(1,.72,.38),1.5); em('w2',(.75,.88,1.),1.1); sm('w0',(.015,.018,.024),.12,coat=.6)
def bld(x,y,w,d,h,m,face):
    p.rbox(m,(x,y,h/2),(w,d,h),.05,1); nf=int(h/3.2)
    for f in range(nf):
        z=1.9+f*3.2
        for ax,ln in((0,w),(1,d)):
            n=int(ln/2.4)
            for i in range(n):
                q=-ln/2+(i+.5)*ln/n; mt=rb.choices(['w0','w1','w2'],[7,2.2,1])[0]
                for sg in(-1,1): c=(x+q,y+sg*(d/2+.01),z) if ax==0 else (x+sg*(w/2+.01),y+q,z); p.rbox(mt,c,(1.35,.05,1.7) if ax==0 else (.05,1.35,1.7),0,1)
for i,(x,y,w,d,h) in enumerate([(-19,-36,16,18,19),(-1,-52,17,14,27),(17,-38,15,18,15),(33,-34,14,20,23),(19,8,14,20,14),(19,31,14,20,20),(-22,10,14,20,17),(-22,33,14,20,12),(-37,-34,16,20,26)]): bld(x,y,w,d,h,('bld1','bld2','bld3')[i%3],0)
ob(p.make('city')); RL=area((0.1,-11.5,5.2),(0,0,0),1.2,0.,(1,.05,.03)); 
def glowl(c): lamp(c); RL.data.energy=(0,420,300,420)[c]; RL.data.color=((1,1,1),(1,.05,.03),(1,.5,.1),(.08,1,.35))[c]
PX=None
def person():
    global PX
    if PX is None: PX=Actor('teen',2)
    return PX
YS=.62
def base(t,c=1,y=YS,carv=True,g=0.,gc=0.,d=None):
    glowl(c); hide(C.o,not carv); C.set(y,d=d); C.emis('Brakelight',9. if c==1 else 2.); C.emis('Headlight',14.); setem(MT['glow'],2.4*(.75+.25*math.sin(t*6))); hide([GB],g<=.01); hide([GC],gc<=.01); GB.scale=(1,1,1); 
    if PX: hide(PX.objs,True)
def a1(t,x,u): base(t); q=smooth(u); view(V3((-1.55+.25*q,-4.75-.35*q,.62+.05*q))+hand(t,2),V3((.10,-.5,.62)),30,3.5,3.6)
ANIM['a1']=a1
def a2(t,x,u): base(t); q=smooth(u); view(V3((-2.2+.5*q,8.6-.9*q,3.4-.4*q))+hand(t,2),V3((.3,-6,1.75)),25)
ANIM['a2']=a2
BAG=ob(P_().cushion('paper',(0,0,0),(.42,.30,.02),.008,None,.01,10).make('news'))
def a3(t,x,u): base(t); view(V3((-6.2+.7*u,-9.4,.75))+hand(t,2),V3((-.6+.5*u,-3.8,.80)),26,None); BAG.location=(-4.6+3.6*x,-7.0+.3*math.sin(x*5),.25+.18*abs(math.sin(x*6))); BAG.rotation_euler=(x*6,x*4,x*3)
ANIM['a3']=a3
def a4(t,x,u): base(t); BAG.location=(0,0,-9); q=smooth(u); view(V3((-.9+.35*q,-8.6-.7*q,4.35+.15*q))+hand(t,2),V3((.1,-13.05,5.38)),42)
ANIM['a4']=a4
def a5(t,x,u): base(t); q=smooth(u); view(V3((2.6-.7*q,-3.6,3.2-.3*q))+hand(t,2),V3((.05,.35,.55)),30)
ANIM['a5']=a5
def b1(t,x,u): k=smooth((t-10.0)/.4); base(t,1,5.4,True,k); q=smooth(u*1.1); view(V3((.15,-4.4+1.2*q,2.6-.75*q))+hand(t,2),V3((0,1.3-1.05*q,.35-.35*q)),30)
ANIM['b1']=b1
def b2(t,x,u): base(t,1,5.4,True,1.,smooth((t-12.95)/.3)); q=smooth((x-.35)/1.0); view(V3((.2+2.1*q,-3.3,3.0))+hand(t,2),V3((.1+2.0*q,.15,0)),29)
ANIM['b2']=b2
def b4(t,x,u):
    base(t,1,0,False,.0); a=person(); hide(a.objs,False); q=smooth(u); stand(a,t,.12,.12,0,.18,seed=2,arms='down',lk=(.25*smooth((t-19)/.5)-.35*smooth((t-20.3)/.6),-.05+.32*smooth((t-18.3)/.4)*(1-smooth((t-19.3)/.5))),worry=.35); view(V3((-1.15+.55*q,-3.75+.15*q,1.05))+hand(t,2),V3((.08,.1,.86)),30,3.)
ANIM['b4']=b4
def c4(t,x,u): base(t,3 if t>31.0 else 1); view(V3((-.9,-8.9,4.5))+hand(t,2),V3((.1,-13.05,5.38)),42)
ANIM['c4']=c4
def d3(t,x,u): k=smooth((t-38.95)/2.35); y=4.6+(YS-4.6)*k; base(t,1,y,True,1.,0,y); view(V3((-3.0+.3*u,-.9-.3*u,.55))+hand(t,2),V3((-.55,y*.55-.1,.40)),27,None)
ANIM['d3']=d3
def d5(t,x,u): g=t>44.15; y=YS-(2.6*max(0,t-44.75)**2); base(t,3 if g else 1,y); C.emis('Brakelight',2. if t>44.6 else 9.); view(V3((-1.9+.2*u,6.6,1.75))+hand(t,2),V3((.4,-6,2.45)),25)
ANIM['d5']=d5
def e1(t,x,u): base(t); q=smooth(u); view(V3((1.1+.25*q,-10.9-.5*q,5.75))+hand(t,2),V3((1.85,-12.95,6.25)),50)
ANIM['e1']=e1
def e2(t,x,u): q=smooth((t-48.35)/1.1); base(t,1,5.2,True,smooth((t-49.2)/.35)); view(V3((-.35,3.0-.2*q,1.55))+hand(t,2),V3((.1,-13,5.0)).lerp(V3((0,.35,0)),q) if q<1 else V3((0,.35,0)),30); hide(C.o,True)
ANIM['e2']=e2
def e3(t,x,u): q=smooth(u); base(t,1); view(V3((-1.7-.9*q,-4.9-2.6*q,.75+1.1*q))+hand(t,2),V3((.2,.2-.8*q,.70+.5*q)),29)
ANIM['e3']=e3
