"""the forward galley, seen from inside; the door is in the wall y=0"""
env('st_fagans_interior_1k',.42,.6); sm('galw',(.60,.60,.58),.45,nor='plastic_n',ns=5,nst=.25); sm('galf',(.05,.055,.065),.5,nor='carpet_n',ns=4,nst=.4); sm('cart',(.50,.51,.52),.3,.6); sm('jseat',(.03,.05,.11),.5,nor='leather_n',ns=6,nst=.4); em('ccl',(1,.95,.88),3.2)
DR,HA=door_in(); p=P_(); frame_in(p)
for x0,x1 in((-2.2,-DW/2-.10),(DW/2+.10,2.2)): p.rbox('galw',((x0+x1)/2,.0,1.1),(x1-x0,.06,2.2),.01,2)
p.rbox('galw',(0,.0,2.10),(DW+.24,.06,.24),.01,2); p.rbox('galf',(0,-3.,-.03),(4.6,6.4,.06),0,1); p.rbox('galw',(0,-3.,2.24),(4.6,6.4,.08),0,1); [p.rbox('galw',(q*2.27,-3.,1.1),(.06,6.4,2.24),0,1) for q in(-1,1)]; p.rbox('blk',(0,.09,1.0),(1.5,.02,2.3),0,1); p.rbox('ccl',(0,-.55,2.195),(1.6,.10,.012),.004,1); p.rbox('ccl',(0,-1.8,2.195),(1.6,.10,.012),.004,1); p.rbox('exs',(0,-.05,2.085),(.34,.05,.12),.012,2)
for i in range(2): x=1.05+.36*i; p.rbox('cart',(x,-.33,.52),(.32,.56,1.0),.015,3); p.rbox('blk',(x,-.615,.93),(.22,.02,.04),.008,2); p.rbox('hred',(x,-.612,.80),(.08,.01,.03),.003,1)
p.rbox('galw',(1.30,-.32,1.07),(.86,.64,.05),.008,2); [p.rbox('cart',(1.03+.28*i,-.25,1.55),(.26,.46,.34),.012,3) for i in range(3)]; [p.rbox('blk',(1.03+.28*i,-.485,1.50),(.10,.012,.022),.004,1) for i in range(3)]; p.rbox('galw',(1.30,-.30,1.90),(.86,.60,.30),.01,2); p.rbox('galw',(.80,-.32,1.1),(.04,.66,2.2),.008,2)
p.cushion('jseat',(-1.05,-.08,.95),(.44,.10,.80),.04,None,.01,12); p.cushion('jseat',(-1.05,-.10,.50),(.44,.10,.36),.04,None,.01,12); [p.rbox('hred',(-1.05+s*.12,-.14,1.02),(.045,.012,.62),.004,1) for s in(-1,1)]; ob(p.make('galley')); text3('EXIT','sgw',.085,.001,None,(0,-.077,2.082),(pi/2,0,0))
area((-1.4,-2.6,2.1),(0,-.3,1.1),1.2,48,(1,.95,.88)); area((1.6,-2.2,1.9),(0,-.3,1.1),1.,26,(.75,.85,1)); point((0,-.6,2.0),12,(1,.95,.9),.2)
M1=Pax('dad'); TM=[Pax(n) for n in('afm','teen','asm','mec')] if any(j[0] in('b2','b3') for j in JOBS) else []
JR=plain((.62,.02,.015),'jer') 
def grip(a=0.): return HA.location+V3((.30*math.cos(a),-.075,.30*math.sin(a))),HA.location+V3((.16*math.cos(a),-.075,.16*math.sin(a)))
def hold(t,strain=0.,lean=-.10,ang=0.,jit=0.):
    [hide(p.a.objs) for p in TM]; RPT.o.hide_render=True
    g1,g2=grip(ang); j=jit*math.sin(t*41); HA.rotation_euler=(0,-ang,0); o=np.array([0,-.075,.0]); L=np.array(g2)+o*1.+[-.03,-.05,-.02]; R=np.array(g1)+o+[.05,-.05,-.02]; L=L+[0,-.045,.10]; R=R+[0,-.045,.10]; act(M1.a,t,(.10,-.80,0),pi,L=L,R=R,lean=lean+j,crouch=.03+.05*strain,feet=((.17,-.12),(-.15,.20)),lk=(.12,.34*strain+.04),lp=(.6,.9,-.6),rp=(-.6,.9,-.6),mor={'squint':.7*strain,'open':.25*strain,'worry':.6},seed=2,fist=1.)
def a1(t,x,u):
    [hide(p.a.objs) for p in TM]; RPT.o.hide_render=True
    k=smooth((t-.15)/1.25); a=M1.a; s=t*2.1; g1,g2=grip(); w=smooth((t-1.05)/.7); rest=lambda q:np.array([.10+q*.26,-1.0-.75*(1-k),.80]); act(a,t,(.10,-.80-1.15*(1-k),0),pi,R=rest(1)*(1-w)+(np.array(g1)+[.05,-.155,.10])*w,L=rest(-1)*(1-w)+(np.array(g2)+[-.03,-.155,.10])*w,lean=.05-.06*w,feet=((.11,-.12+.26*math.sin(s*pi)*(1-k)),(-.11,.20-.26*math.sin(s*pi)*(1-k))),lift=(.07*max(0,math.cos(s*pi))*(1-k),.07*max(0,-math.cos(s*pi))*(1-k)),lk=(0,-.05),mor={'worry':.3},seed=2,fist=w); q=smooth(u); view(V3((-1.05+.25*q,-3.35+.55*q,1.55))+hand(t,2),V3((.10,-.35,1.12)),32)
ANIM['a1']=a1
def a2(t,x,u): s=smooth((t-3.15)/.35); hold(t,s,-.10-.20*s,.012*s*math.sin(t*37),.012*s); q=smooth(u); view(V3((1.25-.15*q,-2.15+.15*q,1.50))+hand(t,1.5+2*s),V3((.05,-.40,1.10)),33)
ANIM['a2']=a2
def a3(t,x,u): hold(t,1.,-.34,.014*math.sin(t*39),.014); q=smooth(u); view(V3((-1.55+.2*q,-1.75+.1*q,1.52))+hand(t,2),V3((.14,-.55,1.18)),32)
ANIM['a3']=a3
sm('ropew',(.62,.50,.32),.85,nor='weave_n',ns=30,nst=1.); RPT=Tube('ropew',.016,30); PADS=[]
def b2(t,x,u): hold(t,1.,-.36,.012*math.sin(t*39),.012); HA.rotation_euler=(0,-.012*math.sin(t*39),0); team(t,.2+.8*smooth(x/.6),False); q=smooth(u); view(V3((-1.9+.4*q,-4.3-.2*q,1.75))+hand(t,2),V3((.05,-1.3,1.0)),27)
def team(t,s,only=True):
    [hide(p.a.objs,False) for p in TM]
    hide(M1.a.objs,only); y0=-1.55 if not only else -.62; h=HA.location; P0=V3((.02,-.20,1.0)); 
    for i,p in enumerate(TM):
        yy=y0-.62*i-(.0); j=.02*math.sin(t*33+i*2)*s; zz=1.0-.03*i; g=lambda d:np.array([.02,yy+.46+d+j,zz]); act(p.a,t,(.02+(.13 if i%2 else -.13),yy-.12,0),pi,L=g(.02)+[.02,-.06,-.02],R=g(-.16)+[-.02,-.06,-.02],lean=-.30*s,crouch=.05+.10*s,feet=((.20,-.26),(-.18,.24)),lk=(0,.26*s),lp=(.7,.6,-.6),rp=(-.7,.6,-.6),mor={'squint':.8*s,'open':.4*s},seed=i+5,shift=(0,.10*s),fist=1.)
    RPT.o.hide_render=False; P=[(.02,-.215,.985)]+[(.02,-1.0-.3*i,.995-.006*i) for i in range(10)]+[(.05,y0-2.4,.55),(.12,y0-2.7,.03),(.4,y0-2.8,.02)]; RPT.set(resample(P,[1]*len(P),30)[0])
def b3(t,x,u): HA.rotation_euler=(0,-.012*math.sin(t*39),0); team(t,1.); q=smooth(u); view(V3((-2.2+.5*q,-2.6-.5*q,1.45))+hand(t,3),V3((.05,-1.25,.98)),24)
ANIM['b2']=b2; ANIM['b3']=b3
if TM:
    for p in TM:
        for n,q in p.a.parts.items():
            if 'suit' in n or str(q[0].data.materials[0].name).endswith('_suit'): pass
def d1(t,x,u): hold(t,.8,-.30,.012*math.sin(t*39),.01); q=smooth(u); view(V3((-1.0+.2*q,-2.7+.3*q,1.5))+hand(t,2),V3((.08,-.35,1.1)),34)
ANIM['d1']=d1; RPT.o.hide_render=True
