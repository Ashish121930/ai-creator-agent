exec(open(DIR9+'/world.py').read()); H=ka50(); PL=Pilot('mec'); em('smkl',(1,.6,.25),6); flamemat('rkf',9.,False) if 'rkf' not in MT else None
RK=empty(); p=P_(); p.lathe('hred',[(0,.62),(.05,.52),(.075,.38),(.078,0),(0,0)],28); p.lathe('kdk',[(0,-.05),(.055,-.05),(.04,.0),(0,.0)],20); ob(p.make('rk'),par=RK); 
try: FM=[Flame('rkf',1.5,.10,i*2.1,wild=.7) for i in range(2)]
except KeyError: MT['rkf']=flamemat('rkf',9.,False); FM=[Flame('rkf',1.5,.10,i*2.1,wild=.7) for i in range(2)]
for f in FM: f.o.parent=RK; f.o.rotation_euler=(pi,0,0); f.o.location=(0,0,-.04)
CB=Tube('cab',.012,24); PF=Puffs(120,(.62,.62,.63),.3); pq=np.random.default_rng(6).uniform(-1,1,(120,4)); SK=Streaks('spk',220,.02); rq=np.random.default_rng(4).normal(0,1,(220,4)); FB=[ob(P_().lathe('flash',[(math.sin(a),-math.cos(a)) for a in np.linspace(0,pi,14)],16).make('fb')) for _ in range(2)]; Z9=58.
def cl(t): return 2*pi*2.0*t
FRB=[o for o in H.e.children if o.name.startswith('kbody')][0]; LP=point((0,0,0),0,(1,.95,.9),.25); FRB=None
def base(t,loc,rx=0,ry=0,rz=0,blow=None,roof=0.,pil='sit',grab=0.):
    LP.location=V3(loc)+V3((-.5,-5.0,2.5)); LP.data.energy=5; hide([o for o in H.e.children if o.name.startswith('gls')],False)
    H.e.location=loc; H.e.rotation_euler=(rx,ry,rz); hide([RK]+FB); [hide([f.o]) for f in FM]; CB.o.hide_render=True; PF.off(); SK.off(); hide([H.roof],False)
    if blow is None or t<blow: H.spin(cl(t))
    else:
        H.spin(cl(blow)); H.hubang(cl(blow)+3*(1-math.exp(-(t-blow)*2))); y=t-blow; [r.fly(y,26.,2.5,sd) for r,sd in zip(H.rot,(1,2))]
    H.roof.location=(0,0,0); H.roof.rotation_euler=(0,0,0)
    if roof>0: r=roof; H.roof.location=(.6*r*r,3.2*r+2.5*r*r,5.2*r-2.5*r*r); H.roof.rotation_euler=(-2.4*r,1.1*r,0)
    PL.show(pil!='none'); hide([H.handle],False); H.handle.location=(0,-4.27,1.50+.13*smooth(grab*2-1)); bpy.context.view_layer.update(); M=H.e.matrix_world
    if pil=='sit':
        hz=1.58+.13*smooth(grab*2-1); g=smooth(grab*2); c1=np.array([.30,-4.55,1.72]); c2=np.array([-.30,-4.55,1.72]); L=c1*(1-g)+np.array([.055,-4.31,hz])*g; R=c2*(1-g)+np.array([-.055,-4.31,hz])*g; PL.P.sit(t,(0,-3.93,1.06),L=L,R=R,lk=(.15*math.sin(t*1.3)*(1-g),.05+.1*g),seed=2,lp=(1,.3,-.2),rp=(-1,.3,-.2)); PL.cap()
        ride(PL,M)
    return M
def blast(t,b,M):
    y=t-b
    if y<0: return
    for o,z in zip(FB,(3.68,4.78)): s=1.1*math.exp(-((y-.04)/.06)**2); hide([o],s<.05); o.matrix_world=M@Matrix.Translation((0,-.6,z)); o.scale=(s,s,s*.5)
    i=np.arange(120)%2; a=pq[:,0]*pi; r=.4+(2.6+1.4*pq[:,1])*(1-math.exp(-2.2*y)); Q=np.stack([r*np.cos(a),-.6+r*np.sin(a),np.where(i==0,3.68,4.78)+pq[:,2]*(.15+.5*y)+.5*y],1); Q=(np.array(M)[:3,:3]@Q.T).T+np.array(M.translation); PF.set(Q,.35+.95*y,.55*math.exp(-1.1*y)*min(1,y*12),t)
    if y<.9: D=np.stack([np.cos(rq[:,0]*3),np.sin(rq[:,0]*3),rq[:,1]*.25],1)*(9+3*np.abs(rq[:,2:3])); SK.o.hide_render=False; c=np.array(M@V3((0,-.6,4.2))); SK.set(c+D*(1-math.exp(-2*y))/2+np.array([0,0,-3*y*y])+np.stack([0*rq[:,0],0*rq[:,0],np.where(i[:1].repeat(220)==0,0,0)+(np.arange(220)%2-.5)*1.1],1),D*math.exp(-2*y),.05,rq[:,3]>-1.6+y*3)
def rocket(P,d,on=True,t=0,L=1.):
    hide([RK],False); RK.location=P; RK.rotation_mode='QUATERNION'; RK.rotation_quaternion=Vector(d).to_track_quat('Z','Y')
    for i,f in enumerate(FM): f.o.hide_render=not on; on and f.set(t+i*.13,L)
def b2(t,x,u): y=10-7*x; p=V3((0,y,Z9+.35*math.sin(t*1.2))); base(t,p,.06,.04*math.sin(t)); q=smooth(u); view(p+V3((9.5-3.5*q,-17+2.5*q,-1.6+1.2*q))+hand(t,8),p+V3((0,-.4,2.6)),30)
ANIM['b2']=b2
def b3(t,x,u): y=-11-6*x; p=V3((0,y,Z9)); base(t,p,.05,0); q=smooth(u); view(p+V3((-3.6+.5*q,-8.2+.5*q,2.9-.1*q))+hand(t,5),p+V3((0,-4.05,2.15)),36)
ANIM['b3']=b3
B1=19.72
def slow(t,b,k=.35): return t if t<b else b+(t-b)*k
def c1(t,x,u): tt=slow(t,B1,.42); p=V3((0,2-3*x,Z9)); M=base(tt,p,.04,0,0,B1); q=smooth(u); view(p+V3((11-1.5*q,-17.5+1.5*q,3.4))+hand(t,8+50*math.exp(-5*max(0,t-B1))*(t>B1)),p+V3((0,-.8,3.1)),29); blast(tt,B1,M)
ANIM['c1']=c1
def c2(t,x,u): p=V3((0,-8,Z9)); base(t,p,.04,0,0,None,0,'sit',smooth((t-21.95)/.95)); q=smooth(u); [hide([o]) for o in H.e.children if o.name.startswith(('gls','rf'))]; hide([H.roof]); hide([FRB]); LP.data.energy=40; view(p+V3((-.20+.06*q,-4.90,2.38))+hand(t,1.),p+V3((.02,-4.12,1.72)),21)
ANIM['c2']=c2
def c4(t,x,u): b=26.12; tt=slow(t,b,.5); p=V3((0,-6,Z9)); M=base(tt,p,.04,0,0,b); q=smooth(u); view(p+V3((-5+1*q,-9.5,17-1*q))+hand(t,6+40*math.exp(-5*max(0,t-b))*(t>b)),p+V3((0,-1.1,3.2)),25); blast(tt,b,M)
ANIM['c4']=c4
def c5(t,x,u): b=29.05; r=max(0,(t-b)*.75); p=V3((0,-8,Z9)); M=base(t,p,.04,0,0,20.,r,'sit',1.); [hide([o]) for rr_ in H.rot for o,_ in rr_.b]; q=smooth(u); view(p+V3((2.9-.3*q,-7.6+.3*q,4.35))+hand(t,3+16*math.exp(-6*max(0,t-b))*(t>b)),p+V3((0,-4.0,2.45)),33)
ANIM['c5']=c5
def noblade(): [hide([o]) for r in H.rot for o,_ in r.b]; [hide(r.g) for r in H.rot]; hide([H.roof])
def c6(t,x,u):
    p=V3((0,-8,Z9)); M=base(t,p,.04,0,0,20.,0,'sit',1.); noblade(); y=max(0,t-31.35); h=min(4.6,.5*9*y*y*(y<.6)+(y>=.6)*(1.62+5.4*(y-.6))); S0=M@V3((0,-3.62,2.55)); P=S0+V3((0,.10*h,h)); d=V3((0,.10,1)); rocket(P,d,y>0,t,.9*min(1,y*6)); hide([RK],y<=0); nk=M@V3((0,-3.86,2.20)); CB.o.hide_render=y<=0; a=np.linspace(0,1,24)[:,None]; sl=.55*max(0,1-h/4.4); C=np.array(nk)*(1-a)+np.array(P)*a+np.array([.5,0,0])*np.sin(a*pi)*sl; CB.set(C)
    q=smooth(u); view(p+V3((5.6-.6*q,-9.0+.6*q,4.1+.8*q))+hand(t,3+8*(y>0)),p+V3((.0,-3.9,2.9+1.05*smooth(y/1.2))),31)
    if y>0: f=((np.arange(120)*.618)%1); al=np.where(f*h<h,.5*np.exp(-1.*(1-f)*y),0); PF.set(np.array(S0)+np.stack([pq[:,0]*.22*(1+y),pq[:,1]*.22*(1+y)+.10*h*f,h*f-.15+0*f],1),.16+.35*(1-f)*y,al*min(1,y*5),t)
ANIM['c6']=c6
def man(t,P,sw=0.):
    """hanging on the cable, upright"""
    free(PL); k=PL.P.a.k; act(PL.P.a,t,(P[0],P[1],P[2]),0.,L=np.array(P)+[.42,-.10+.05*math.sin(t*5),1.02+.05*math.sin(t*6)],R=np.array(P)+[-.42,-.12+.05*math.sin(t*5+1),1.05],lean=.10+.05*math.sin(t*3),feet=((.13,.10+.07*math.sin(t*4)),(-.12,-.08-.07*math.sin(t*4))),lift=(.10,.16),lk=(.05,.12),seed=2,lp=(.7,.6,-.5),rp=(-.7,.6,-.5)); PL.cap(); PL.show(True); return V3((P[0],P[1]+.06,P[2]+1.50))
def c7(t,x,u):
    p=V3((0,-8,Z9)); M=base(t,p,.04,0,0,20.,0,'none',0); noblade(); hide([H.handle]); y=max(0,t-33.75); z=.5*5.2*min(y,.9)**2+max(0,y-.9)*4.7; P=p+V3((0,-3.95+.52*min(z,6)/6*3.0,1.30+z)); nk=man(t,P); Q=nk+V3((0,.30,2.7)); rocket(Q,(0,.10,1),t<36.9,t,1.05); CB.o.hide_render=False; a=np.linspace(0,1,24)[:,None]; CB.set(np.array(nk)*(1-a)+np.array(Q)*a); q=smooth(min(1,y/2.6)); view(p+V3((7.8-.8*q,-14.5+1.*q,3.2+.9*q))+hand(t,6),p+V3((0,-2.4,2.9+min(5.6,z)*.62)),28)
    f=((np.arange(120)*.618)%1); PF.set(np.array(Q)-np.array([0,.10,1.])*(1.3+7*f[:,None])+pq[:,:3]*(.12+.55*f[:,None])*np.array([1,1,.5]),.14+.6*f,.42*(1-f)*(t<36.95),t)
ANIM['c7']=c7
def e1(t,x,u): p=V3((0,-6-2*x,Z9-1.2*x*x)); M=base(t,p,.05+.05*x,.06*x,.10*x,20.,0,'none'); noblade(); q=smooth(u); view(p+V3((8.5,-12.5,6.2+1.2*x*x))+hand(t,6),p+V3((0,-1.0,2.7)),30)
ANIM['e1']=e1
def f1(t,x,u): y=8-7*x; p=V3((0,y,Z9)); base(t,p,.06,.04); q=smooth(u); view(p+V3((-11.5+2*q,-14,1.2))+hand(t,8),p+V3((0,-.4,2.5)),29)
ANIM['f1']=f1
def f2(t,x,u):
    p=V3((0,0,Z9+30)); base(t,V3((6,14,Z9+12)),.05,0,0,20.,0,'none'); noblade(); P=p+V3((0,0,4.5*x)); nk=man(t,P); Q=nk+V3((0,.2,1.75)); rocket(Q,(0,.08,1),True,t,1.0); CB.o.hide_render=False; a=np.linspace(0,1,24)[:,None]; CB.set(np.array(nk)*(1-a)+np.array(Q)*a); view(P+V3((2.4,-5.6,.5))+hand(t,6),P+V3((0,.1,1.75)),30); f=((np.arange(120)*.618)%1); PF.set(np.array(Q)-np.array([0,.08,1.])*(1.2+6*f[:,None])+pq[:,:3]*(.12+.5*f[:,None]),.14+.5*f,.38*(1-f),t)
ANIM['f2']=f2
def f4(t,x,u): y=10-8*x; p=V3((0,y,Z9)); base(t,p,.07,-.10*smooth(u)); view(p+V3((5.5,-15.5,-1.2))+hand(t,8),p+V3((0,-.4,2.5)),29)
ANIM['f4']=f4
