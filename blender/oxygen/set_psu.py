# above the seat: the trim lifts away and there it is
world((.02,.024,.035),.35); C=Cabin(0,4,sides=(1,),liner=False); LG=lights(5,1.6,1.0); LG.append(area((1.05,1.6,.95),(1,1.6,3),.8,6,(1,.92,.82),4)); HR_=2; Y=HR_*PIT-.16
for k in C.door:
    C.opendoor(k,1.75)
    for m in C.drop(k,3,.42): m.hang(8,-20,.0)
G=[Gen((PX-.03,r_*PIT-.16,PZ+.095),(0,0,-pi/2)) for r_ in(1,2,3)]; [g.set(0,0,cordto=(GL/2+.01,-.03,-.10)) for g in G]; g=G[1]
p=P_()
for i in range(5):   # structure in the cavity: ribs, a duct, wiring
    y=i*PIT+.20; p.rbox('primer',(1.10,y,PZ+.10),(1.1,.020,.17),.002,2)
    for k in range(5): p.lathe('alu',[(.016,-.011),(.016,.011)],20,Matrix.Translation((.66+k*.19,y,PZ+.12))@Matrix.Rotation(pi/2,4,'X'))
p.rbox('primer',(1.30,1.6,PZ+.10),(.012,5,.17),.002,2); p.rbox('blanket',(1.10,1.6,PZ+.182),(1.1,5,.012),.004,2)
for k in range(5): p.tube(('cord','red','black','cord','black')[k],[(1.22+.010*k+.004*math.sin(j*.9+k),-.4+j*.2,PZ+.150+.006*math.sin(j*1.3+k*2)) for j in range(23)],.0036,8)
p.rbox('alu',(PX+.02,1.6,PZ+.050),(.10,5,.004),.001,1); ob(p.make('ribs'))
tubes=[]
for r_ in(1,2,3):
    y=r_*PIT-.16
    for i in range(3): T_=Tube('tube',.0036,30); T_.bez((PX-.03+.03*(i-1),y+GL/2-.045,PZ+.115),(PX-.15,y+.17-.05*i,PZ+.14),(PX-.10+.085*i,y+.02,PZ+.13),(PX+(i-1)*.085,y+.0,PZ+.10),.01,i)
val=[]; vm=valance_mesh(PIT*1); C.val[1].hide_render=True
for i in range(5): val.append(ob(vm,(0,i*PIT-.16,0)))
Lc=area((.30,Y-.25,PZ+.30),(PX,Y,PZ+.08),.22,0,(1,.96,.90)); L2=area((.62,Y+.42,PZ+.16),(PX-.05,Y,PZ+.10),.08,0,(1,.72,.42)); L3=spot((.2,Y-.6,2.1),(PX,Y,PZ+.1),0,.5,(.75,.86,1),.05)
def lit(k): Lc.data.energy=5*k; L2.data.energy=1.6*k; L3.data.energy=30*k
def b1(t,x,u):
    k=smooth((t-8.45)/.95); [setattr(o,'location',(-.10*smooth(k*3)-.02*k,o.location[1],.42*smooth((k-.15)/.85))) for o in val]; lit(k); view(Vector((-.55+.50*smooth(u),Y-.55+.30*u,1.48+.13*smooth(u)))+hand(t,1.5),(PX-.1,Y-.01*u,1.585+.105*smooth(u)),30+9*smooth(u),3.5,1.25)
def b2(t,x,u):
    [setattr(o,'location',(-.12,o.location[1],.9)) for o in val]; lit(1); view(Vector((.43+.07*u,Y-.30+.34*smooth(u),PZ+.128-.015*u))+hand(t,.7),(PX-.03,Y+.01,PZ+.092),38,2.8,.62)
SEAM=area((PX,Y-.05,1.30),(PX,Y,PZ),.12,0,(1,.95,.88))
def allup(k=1.): [setattr(o,'location',(-.12*k,o.location[1],.9*k)) for o in val]
def quiet(v): [m.show(not v) for ms in C.masks.values() for m in ms]
def norm(): SEAM.data.energy=0; g.set(0,0,cordto=(GL/2+.01,-.03,-.10)); [C.opendoor(k,1.75) for k in C.door]; quiet(False); g.spr.o.hide_render=False
def i1(t,x,u):   # up the hose, through the hatch, to the can: one hard pull
    norm(); allup(); lit(1); a=smooth((x-.3)/3.2); tp=108.75; p_=1.25*smooth((t-tp)/.13); f=smooth((t-tp-.10)/.035); e=math.exp(-5*max(0,t-tp)); g.set(p_,f,cordto=(GL/2+.01,-.03,-.10-.05*smooth((t-tp)/.12)),wob=math.sin(40*t)*e*(t>tp))
    s=.0015*e*(t>tp); view(Vector((.36,Y-.62,1.18)).lerp(Vector((.56,Y-.36,PZ+.135)),a)+hand(t,1-.5*a)+Vector((s*math.sin(80*t),0,s*math.cos(71*t))),Vector((PX,Y-.05,1.36)).lerp(Vector((PX-.03,Y-.085,PZ+.082)),a),30+16*a,3.2,.80-.28*a)
def i2(t,x,u):   # the pin, and the cord that runs down
    norm(); allup(); lit(1); g.set(0,0,cordto=(GL/2+.01,-.03,-.16)); a=smooth((x-1.3)/1.6); view(Vector((.70+.02*u,Y-.30,PZ+.120-.03*a))+hand(t,.4),Vector((PX-.03,Y-.155,PZ+.078)).lerp(Vector((PX-.02,Y-.14,PZ+.030)),a),50,4,.36)
def o2(t,x,u):   # the ceiling comes down, one flashlight
    norm(); k=smooth((t-256.75)/.9); [setattr(o,'location',(-.10*smooth(k*3)-.02*k,o.location[1],.42*smooth((k-.15)/.85))) for o in val]; [setattr(o.data,'energy',v*.05) for o,v in zip(LG,LG0)]; lit(.10+.25*k); L3.data.energy=90*k; L3.location=(.25+.2*math.sin(1.7*t),Y-.75,1.5); aim(L3,(PX-.05,Y-.02+.12*math.sin(2.3*t),PZ+.09)); view(Vector((.02+.10*smooth(u),Y+.62-.10*u,1.52+.10*smooth(u)))+hand(t,1.3),(PX-.1,Y,PZ+.02+.05*k),31,3.5,1.1)
def s2(t,x,u):   # the little seam over your head
    norm(); quiet(True); [setattr(o,'location',(0,o.location[1],0)) for o in val]; [C.opendoor(k,0) for k in C.door]; lit(0); SEAM.data.energy=.7; SEAM.location=(PX-.35+.55*u,Y-.35,PZ-.16); aim(SEAM,(PX,Y,PZ)); view(Vector((PX-.16+.10*u,Y-.52+.10*u,1.12+.10*smooth(u)))+hand(t),(PX,Y-.03,PZ),36,3.2)
LG0=[o.data.energy for o in LG]
def _q(F):
    def f(t,x,u): [setattr(o.data,'energy',v) for o,v in zip(LG,LG0)]; L3.location=(.2,Y-.6,2.1); aim(L3,(PX,Y,PZ+.1)); F(t,x,u)
    return f
ANIM.update(b1=_q(b1),b2=_q(b2),i1=_q(i1),i2=_q(i2),o2=_q(o2),s2=_q(s2)); EXPO=.7
