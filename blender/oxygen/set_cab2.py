# more of the cabin: same plane, new moments
_src=open(HERE_+'/set_cab.py').read().replace("if SET=='cab':","if True:"); exec(_src[:_src.index("if SET=='dark'")]); ANIM.clear()
LASS=Pax('lass'); MOM=Pax('mom'); CRW=Pax('crew'); KB=Pax('teenb'); EXTRA=[LASS,MOM,CRW,KB]; QH=Euler((-.15,.1,.3)).to_quaternion(); SEATED=[P1,P2,P3,P4,P5,P6]
FIL=area((0,0,2.2),(0,0,1),.5,0,(1,.95,.88))
def rch(p,P,sd): sh=p.a.Pw[p.a.I[('Left' if sd=='L' else 'Right')+'Arm']]; d=np.asarray(P)-sh; return np.asarray(P)-d/np.linalg.norm(d)*.125+np.array([0,0,-.015])
def beg(t,t0,amp=.5,crowd='sit',only=()):
    restore(); [p.a.show(False) for p in EXTRA]; pax(True); showc(True); hangall(t,t0,amp); others(t if crowd=='sit' else 60+t%20,pull=crowd=='mask',skip=(P1,)); P1.sit(t,(PX,EY,0),lk=(.1,-.1),lean=-.12,seed=4); P1.a.show(False); [p.a.show(True) for p in only]; KL.data.energy=11; KL.location=(.3,EY-1.2,1.75); aim(KL,(PX,EY,1.2)); FIL.data.energy=0
    if t0<9000 and crowd!='mask': pass
def carry(m,P,q0,q,b,t): m.show(True); m.band(b>.9); m.at(P,q0.slerp(q,b),slack=.35*(1-b),t=t,bagsw=(-1.62*b,0))
def noP3(keep=(0,1,2)):
    P3.a.show(False); [q.show(False) for q in C.masks[1,HR_-1]]; C.opendoor((1,HR_-1),0); [q.show(False) for i,q in enumerate(C.masks[1,HR_]) if i not in keep]
def g3(t,x,u):   # thirty seconds up there: the look goes first
    beg(t,-3,.4,only=(P1,)); noP3((2,)); d=smooth(x/3.4); P1.sit(t,(PX,EY,0),lk=(-.10+.10*d,-.06+.24*d),lean=-.10+.05*d,roll=.05*d,seed=4,mor={'blink':max(blinkf(t,7),.50*d),'worry':.35*(1-d)}); view(Vector((.70-.03*u,EY-.92+.12*u,1.37))+hand(t,.8),(PX-.02,EY-.10,1.165),40+4*u,2.6,.9)
def g4(t,x,u):   # the child first, and then nothing left
    beg(t,-3,.4,only=(P1,LASS)); noP3((2,)); m=C.masks[1,HR_][2]; h=np.array([PX+.10,EY-.17,1.235]); a=smooth((x-.2)/.7); b=.62*smooth((x-1.0)/1.6); d=smooth((x-2.7)/1.5); T=np.array([1.27,EY-.36,1.14]); LASS.sit(t,(1.45,EY-.03,0),lk=(-.55,-.12),seed=11,lean=-.12,shift=(0,0,.13),mor={'worry':.7}); f,q=LASS.face()
    P=(h*(1-a)+T*a)*(1-b)+f*b; P=P*(1-d)+np.array([1.28,EY-.38,.84])*d; k=dict(lk=(.55*(1-.5*d),.05+.32*d),seed=4,lean=-.10+.06*d,roll=.06*d,mor={'worry':.5*(1-d),'blink':max(blinkf(t,7),.62*d)}); L0=np.array([PX+.10,EY-.32,.72]); P1.sit(t,(PX,EY,0),**k); L_=L0*(1-a)+rch(P1,P,'L')*a; P1.sit(t,(PX,EY,0),L=L_,**k)
    if d<.35: carry(m,P,QH,q,b*(1-d),t)
    else: v=smooth((d-.35)/.3); y=h+[.05*math.sin(5*x)*(1-u),0,.02]; m.show(True); m.at(P*(1-v)+y*v,QH,slack=.4,t=t)
    view(Vector((.80+.04*u,EY-.98+.10*u,1.54))+hand(t),(1.21,EY-.12,1.09),31,3.2)
def i3(t,x,u):   # a mask nobody pulls
    beg(t,-3,.18,only=(P1,)); noP3(); [q.show(False) for i,q in enumerate(C.masks[1,HR_]) if i!=1]; P1.sit(t,(PX+.12,EY+.05,0),lk=(-.35,-.05),lean=-.10,seed=4,mor={'worry':.5}); m=C.masks[1,HR_][1]; view(Vector((.70+.03*u,EY-.74+.04*u,1.36))+hand(t,.8),(PX+.0,EY-.17,1.22),46,2.2,.63)
def bagp(m,s): m.b.scale=(1,s,1)
def k2(t,x,u):   # the bag stays flat, fills a little between breaths
    beg(t,-3,.3,'mask',only=(P1,)); noP3(); [q.show(False) for i,q in enumerate(C.masks[1,HR_]) if i!=1]; m=C.masks[1,HR_][1]; br=math.sin(2*pi*x/3.0); P1.sit(t,(PX,EY,0),lk=(-.45,.02),lean=-.10-.02*br,seed=4,mor={'worry':.25}); P1.wear(m,t,.25+.05*br); bagp(m,.25+2.3*smooth((br-.0)/.9)*(x>2.6)); view(Vector((.50+.04*u,EY-.84+.06*u,1.36))+hand(t,.8),(PX-.05,EY-.18,1.17),37,2.8,.84)
def k5(t,x,u): beg(t,-3,.4,'mask'); KL.data.energy=0; w=hand(t,2); view(Vector((-.05,-.25+.45*smooth(u),1.62))+w,(.05,4.2,1.02),24,5.6,2.9)
def fsit(p,t,y,**k): return p.sit(t,(.02,y,0),seat=.02,legs=((.16,-.56,.08),(-.05,-.60,.08)),**k)
def m7(t,x,u):   # on the aisle floor
    beg(t,-3,.2,'mask',only=(MOM,CRW)); P1.a.show(False); KL.data.energy=6; KL.location=(-.1,1.1,2.1); aim(KL,(0,2.3,.7)); a=smooth((x-3.2)/.8); wR=np.array([-.10,2.02,.62]); MOM.sit(t,(.05,2.45,0),.0,seat=.02,legs=((.17,-.55,.09),(-.10,-.60,.09)),lk=(.05,.30-.38*a),lean=-.02+.10,seed=5,shake=2.2,mor={'worry':1.,'open':.45*max(0,math.sin(9*x))*(x>4.8)},L=(.17,2.20,.60),R=np.array([.02,2.17,.62])); hs_=MOM.a.Pw[MOM.a.I['LeftArm']]
    CRW.sit(t,(-.13,1.56,0),pi-.25,seat=.20,legs=((.13,-.30,.09),(-.13,-.12,.09)),lk=(.0,.22),lean=-.34,seed=6,mor={'worry':.8},R=np.array(hs_)+[.02,-.14,.02],L=(-.20,1.86,.62)); view(Vector((.13+.05*u,.35+.45*smooth(u),1.42-.12*u))+hand(t,1.1),(.0,2.28,.80),30+4*u,3.2)
_wc=clip('07_01')
def n2(t,x,u):   # somebody walks and counts
    beg(t,-3,.15,'mask',only=(CRW,)); P1.a.show(False); KL.data.energy=9; KL.location=(0,1.2,2.1); aim(KL,(0,2.6,1.4)); a=CRW.a; G,p=a.walk(_wc,.3+x*.8,0.); _,q=a.walk(_wc,.3,0.); r_=np.array([0,(p[1]-q[1]),0.]); r_[2]-=a.ground(G,r_); s_=math.sin(x*3.4); P=a.fk(G,r_); sh=P[a.I['RightArm']]; a.ik(G,r_,'RA',sh+np.array([-.12-.14*s_,-.42,.03+.05*abs(s_)]),(-.8,.2,-.7)); a.hand(G,'R'); look(G,.42*s_,.10); a.zfloor=0; a.apply(G,r_,(0,3.9,0),0,{'blink':blinkf(t,3),'worry':.5,'open':.2*abs(math.sin(8*x))}); y=a.Pw[a.I['Head']][1]; view(Vector((.02,y-1.75+.1*u,1.48))+hand(t,1.4),(.0,y,1.36),31,3.2)
def n6(t,x,u):   # there he is
    beg(t,-3,.25,'mask',only=(KB,)); P1.a.show(False); P2.a.show(False); x0,y0=-1.01,2*PIT; m=C.masks[-1,2][1]; KB.sit(t,(x0,y0,0),lk=(.10+.22*smooth((x-3.4)/1.2),.10),seed=2,lean=-.12,mor={'worry':.6}); [q_.show(False) for q_ in C.masks[-1,2]+[C.masks[-1,3][0]]]; KB.wear(m,t,.05*math.sin(2*t)); a=smooth(u*1.02); KL.data.energy=8; KL.location=(.05,y0-1.0,1.8); aim(KL,(x0,y0,1.1)); [q_.hide_render for q_ in CL_]
    for q_ in CL_:
        e=q_.parent
    view(Vector((.12-.04*a,-.45+1.22*a,1.62-.12*a))+hand(t,1.3),Vector((-.10,2.6,1.15)).lerp(Vector((x0+.02,y0-.10,1.285)),smooth(u/.6)),26+24*a,3.0)
def s1(t,x,u):   # your next flight
    beg(t,9999,only=(P1,)); noP3(); y=smooth((x-1.9)/.8); P1.sit(t,(PX,EY,0),lk=(-.10*(1-y),.06-.62*y),lean=-.14-.06*y,seed=4,mor={'smile':.15}); view(Vector((.66-.04*u,EY-1.02+.06*u,1.34-.08*y))+hand(t),(PX,EY-.10,1.17+.05*y),35,2.8)
def s3(t,x,u):   # it opens: pull hard
    beg(t,345.62,.5,only=(P1,)); noP3((1,2)); C.seat[1,HR_].hide_render=False; m=C.masks[1,HR_][1]; g=smooth((t-346.7)/.45); d=.16*smooth((t-347.45)/.14)*(1-.25*smooth((t-347.7)/.4)); p0=np.array([PX+.005,EY-.17,1.235]); 
    if g>.6: m.show(True); m.at(p0-[0,-.02*d*6,d],Euler((-.15,.05,.4)).to_quaternion(),slack=max(0,.8-6*d),t=t,bagsw=(.1*math.sin(9*t)*math.exp(-3*max(0,t-347.5)),0))
    p=p0-[0,0,d]; w=np.array([PX-.22,EY-.02,.84])*(1-g)+(p+[-.050,.105,-.040])*g; P1.sit(t,(PX+.05,EY+.06,0),R=w,lk=(.0,-.30+.10*g),seed=4,rp=(-1,.2,-.9),mor={'worry':.4}); KL.data.energy=13; view(Vector((.54,EY-.86+.10*u,1.36))+hand(t,1.3),(PX,EY-.12,1.24),34,2.8,.9)
def s4(t,x,u):   # yours first, then hers
    beg(t,-3,.2,only=(P1,LASS)); noP3((1,2)); m=C.masks[1,HR_][1]; m2=C.masks[1,HR_][2]; [q.show(False) for q in C.masks[1,HR_][:1]]; b=smooth((x-.10)/.7); a2=smooth((x-1.3)/.5); b2=smooth((x-2.0)/.8); p0=np.array([PX,EY-.24,1.12]); yaw_=.55*smooth((x-1.2)/.5); k=dict(lk=(yaw_,.05),seed=4,lean=-.11,mor={'squint':.3}); P1.sit(t,(PX,EY,0),**k); f,q=P1.face(); P=p0*(1-b)+f*b; LASS.sit(t,(1.45,EY-.03,0),shift=(0,0,.13),lk=(-.5+.2*b2,-.15*(1-b2)),seed=11,lean=-.12,mor={'worry':.5*(1-b2)}); f2,q2=LASS.face(); h=np.array([PX+.10,EY-.17,1.235]); T=np.array([1.27,EY-.36,1.14]); Q_=(h*(1-a2)+T*a2)*(1-b2)+f2*b2
    c=smooth((x-1.0)/.4); R_=(P+np.array([-.055,.02,-.075]))*(1-c)+np.array([PX-.16,EY-.30,.74])*c; L0=np.array([PX+.12,EY-.32,.72]); P1.sit(t,(PX,EY,0),R=R_,L=L0*(1-a2)+rch(P1,Q_,'L')*a2,**k); f,q=P1.face(); carry(m,p0*(1-b)+f*b,QH,q,b,t); carry(m2,Q_,QH,q2,b2,t); view(Vector((.78+.06*u,EY-.98+.08*u,1.54))+hand(t),(1.19,EY-.10,1.11),31,3.2)
ANIM.update(g3=g3,g4=g4,i3=i3,k2=k2,k5=k5,m7=m7,n2=n2,n6=n6,s1=s1,s3=s3,s4=s4)
def _w(F):
    def f(t,x,u):
        [setattr(m.b,'scale',(1,1,1)) for ms in C.masks.values() for m in ms]; F(t,x,u)
    return f
for _n in list(ANIM): ANIM[_n]=_w(ANIM[_n])
