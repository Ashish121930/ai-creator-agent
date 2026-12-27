# the cabin: hook, the pull, everybody pulling, and the empty cabin afterwards
W_=world((.02,.024,.035),.25); C=Cabin(0,8); LG=lights(8,3.4,1.5)
for sd in(1,-1): LG.append(area((sd*1.05,3.2,.95),(sd*1.0,3.2,3),.8,10,(1,.92,.82),7.2)) # bounce from laps and floor, lifts the service panels
for k in C.door: C.drop(k,3,.52)
HR_=3; EY=HR_*PIT   # hero row, left block, middle seat
P1=Pax('man0',(.055,.085,.14)); _mo=P1.a.parts.pop('mous')[0]; P1.a.objs.remove(_mo); bpy.data.objects.remove(_mo); P2=Pax('aff'); P3=Pax('dad'); P4=Pax('asf'); P5=Pax('afm'); P6=Pax('asm')
def lowres(): [q.modifiers.clear() for q in CL_]
G0=Gen((PX+.0,EY-.16,PZ+.10),(0,0,0),straps=True); G0.set(0,0,cordto=(GL/2-.02,.03,-.055))
KL=area((.3,EY-1.2,1.75),(PX,EY,1.2),.35,9,(1,.95,.88)); inn=point((PX+.12,EY-.02,PZ+.14),.0,(1,.8,.6),.03)
CL_=[]; KH=[]
CM=[]
def clones(src,places):
    """the same person, sharing the live mesh, in other seats"""
    for (dx,dy,rz,z) in places:
        e=empty((dx,dy,0),(0,0,rz))
        for o in src.a.objs:
            if o.hide_render: continue
            q=o.copy(); S.collection.objects.link(q); q.parent=e; CL_.append(q); (abs(dy+src.row*PIT-EY)<.01 or abs(dy+src.row*PIT-EY-PIT)<.01) and src.sd>0 and KH.append(q)
def seatx(i): return (.53,1.01,1.49)[i]
def showc(v): [setattr(o,'hide_render',not v) for o in CL_]
def pax(v): [p.a.show(v) for p in(P1,P2,P3,P4,P5,P6)]
if SET=='cab':
    B0=[(P1,1,4,2),(P2,-1,3,0),(P3,1,3,0),(P4,-1,5,1),(P5,-1,4,2),(P6,1,5,1)]   # base seats: side,row,seat
    for p,sd,rw_,i in B0:
        p.row,p.sd=rw_,sd
        for b in(-4,-2,2):
            if 0<=rw_+b<=8 and (sd,rw_+b)!=(1,HR_-1) and (sd,rw_+b,i)!=(1,HR_,1): clones(p,[(0,b*PIT,0,0)])
lowres()
def others(t,pull=False,skip=()):
    for n,(p,sd,rw_,i) in enumerate(B0):
        if p in skip: continue
        x=sd*seatx(i); y=rw_*PIT; q=random.Random(n); t1=23.1+q.uniform(0,1.5)
        if not pull: p.sit(t,(x,y,0),lk=(.25*math.sin(t*.5+n),-.12),seed=n); continue
        j=i; ms=[(b,C.masks[sd,rw_+b][j]) for b in(-4,-2,0,2) if 0<=rw_+b<=8]; m0=[m for b,m in ms if b==0][0]; h0=np.array(m0.e.location); u=smooth((t-t1)/.5); d=.13*smooth((t-t1-.5)/.14); v=smooth((t-t1-.95)/.5); g=np.array([x-.04,y-.30,.72])*(1-u)+(h0+[-.05,.11,-.05-d])*u
        p.sit(t,(x,y,0),R=g*(1-v)+np.array([x-.07,y-.20,1.00])*v,lk=(0,-.22*u*(1-v)-.04),lean=-.14,seed=n,rp=(-1,.2,-.9)); mo=p.a.head_point(p.a.d['mouth']); Rh=p.a.R[p.a.I['Head']].astype(float); qf=Matrix((Rh@Rx(pi/2+.10)).tolist()).to_quaternion(); f_=mo+Rh@np.array([0,-.008,.008]); g=g*(1-v)+(f_+[-.055,.02,-.075])*v if v>0 else g
        if v>0: p.sit(t,(x,y,0),R=g,lk=(0,-.22*u*(1-v)-.04),lean=-.14,seed=n,rp=(-1,.2,-.9))
        for b,m in ms:
            if b and ((sd,rw_+b)==(1,HR_-1) or (sd,rw_+b,i)==(1,HR_,1)): continue   # nobody sits there
            if u<.98 and v<=0: 
                continue
            o=np.array([0,b*PIT,0]); a_=h0+[0,0,-d]; P0=a_*(1-v)+f_*v; q0=Euler((-.12,.1,.3)).to_quaternion(); m.show(True); m.band(v>.9); m.at(P0+o,q0.slerp(qf,v),slack=.4*(1-v),t=t,bagsw=(-1.62*v,0))
HAMP=1.
def hangall(t,t0,amp=1.):
    for (sd,rw_),ms in C.masks.items():
        q=random.Random(rw_*3+sd); d=t0+q.uniform(-.12,.12) if (sd,rw_)!=(1,HR_) else t0; C.opendoor((sd,rw_),1.75*smooth((t-d+.28)/.22)+.12*math.sin(9*(t-d))*math.exp(-3*max(0,t-d))*(t>d))
        for i,m in enumerate(ms): m.hang(t,d+q.uniform(0,.10),amp*(HAMP if (sd,rw_)==(1,HR_) else 1))
def a1(t,x,u):   # the hatch over your own seat drops the masks in front of you
    C.seat[1,HR_].hide_render=True; C.seat[1,HR_+1].hide_render=True; [setattr(o,'hide_render',True) for o in KH]
    global HAMP; HAMP=.42
    pax(True); showc(True); others(t,skip=(P3,)); P3.a.show(False); hangall(t,1.30); m=C.masks[1,HR_][1]; [q.show(False) for q in C.masks[1,HR_+1]]
    s=.02*math.exp(-3*max(0,t-1.45))*(t>1.45); view(Vector((PX+.03,EY+.50-.08*u,1.20))+hand(t,1.6)+Vector((s*math.sin(60*t),0,s*math.cos(47*t))),(PX+.01,EY-.25,key(t,(0,1.50),(1.10,1.50),(1.75,1.20))),key(t,(0,24),(1.2,24),(2.5,35)),2.6,.68)
    inn.data.energy=.25*(t>1.05); KL.data.energy=9
def a2(t,x,u):   # someone just sits and waits
    restore()
    pax(True); showc(True); others(t,skip=(P1,P2)); P2.a.show(False); hangall(t,-3,.6); P1.sit(t,(PX,EY,0),lk=(-.06,-.10-.05*u),lean=-.10,seed=4,mor={'worry':.8}); KL.data.energy=11; m=C.masks[1,HR_][1]
    view(Vector((.62-.05*u,EY-.98+.08*u,1.42))+hand(t),(PX-.01,EY-.10,1.15),33,2.8,.98)
def a3(t,x,u):   # up into the dark hatch
    restore()
    pax(True); showc(True); others(t,skip=(P1,)); P1.a.show(False); P3.a.show(False); hangall(t,1.30,.9); C.opendoor((1,HR_),1.85); inn.data.energy=.35*smooth(u*1.4)
    view(Vector((PX-.05+.03*u,EY+.12-.15*u,1.12+.36*smooth(u)))+hand(t),(PX,EY-.17+.012*u,1.80),24+4*u,2.8,.55-.25*u)
def restore():
    global HAMP; HAMP=1.
    C.seat[1,HR_].hide_render=False; C.seat[1,HR_+1].hide_render=False
def b5(t,x,u):   # your hand, your pull
    restore()
    pax(True); showc(True); others(t,skip=(P1,P3)); P3.a.show(False); hangall(t,1.30,.35); m=C.masks[1,HR_][1]; m.all and None; p0=np.array([PX+.005,EY-.17,1.235]); d=.155*smooth((t-20.36)/.16)*(1-.25*smooth((t-20.6)/.4)); g=smooth((t-19.35)/.75); p=p0-[0,-.02*d*6,d]
    m.show(True); m.at(p,Euler((-.15,.05,.4)).to_quaternion(),slack=max(0,.8-6*d),t=t,bagsw=(.1*math.sin(9*t)*math.exp(-3*max(0,t-20.4)),0)); w=np.array([PX-.22,EY-.02,.84])*(1-g)+(p+[-.050,.105,-.040])*g; P1.sit(t,(PX+.05,EY+.06,0),R=w,lk=(.0,-.20),seed=4,rp=(-1,.2,-.9)); KL.data.energy=13
    view(Vector((PX-.50,EY-.66,1.40-.03*u))+hand(t),(PX+.0,EY-.10,1.24-.05*smooth((t-20.36)/.2)),36,2.6,.74)
def c1(t,x,u):   # a whole planeload pulls
    restore()
    pax(True); showc(True); hangall(t,20.6,.6); others(t,pull=True); KL.data.energy=0; w=hand(t,2.4); view(Vector((-.05,.42+.75*smooth(u*.95),1.60))+w,(.10,4.6,1.02),25+2*u,5.6,2.9)
def c2(t,x,u):   # later, empty and dark, one flashlight
    pax(False); showc(False); hangall(t,1.3,.0)
    for k in C.door: C.opendoor(k,1.75)
    a=-.5+1.25*smooth(u*1.05); view(Vector((-.10+.10*u,5.9-.55*u,1.45))+hand(t,1.6),(.55,2.8,1.45),25,4,2.6); FL.location=(-.25,6.0-.5*u,1.38); aim(FL,(1.05+.10*math.sin(3*t),4.6-2.6*u,1.62+.05*math.sin(4.1*t)))
for k_ in list('ab'): pass
def o1(t,x,u):   # the investigators walk in
    pax(False); showc(False); hangall(t,1.3,.0)
    for k in C.door: C.opendoor(k,1.75)
    a=smooth(u); view(Vector((.02,1.0+1.0*a,1.38+.02*a))+hand(t,1.4),Vector((.35,4.6,1.30)).lerp(Vector((1.02,3.6,1.82)),smooth((u-.35)/.6)),26,4,2.4); FL.location=(.1,.8+1.0*a,1.25); aim(FL,(.95+.16*math.sin(2.1*t),3.7+.5*math.sin(1.3*t),1.55+.12*a))
ANIM.update(o1=o1,a1=a1,a2=a2,a3=a3,b5=b5,c1=c1,c2=c2)
if SET=='dark':
    for o in LG: o.data.energy*=.012
    KL.data.energy=0; setem(MT['cove'],.02); setem(MT['readl'],.05); setem(MT['sign'],.1); W_.inputs[1].default_value=.08; W_.inputs[0].default_value=(.03,.05,.10,1); FL=spot((0,6,1.4),(1,3,1.6),260,.42,(1,.95,.86),.02,.45); EXPO=.75
