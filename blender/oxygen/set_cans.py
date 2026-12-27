# investigators' view: cans that slid out of place
world((.16,.18,.21),.5); p=P_(); p.rbox('primer',(0,.09,.0),(5,.01,.36),.001,1); p.rbox('blanket',(0,.02,.135),(5,.30,.012),.004,2); p.rbox('alu',(0,.0,-.062),(5,.13,.004),.001,1); p.rbox('primer',(0,-.055,-.052),(5,.004,.022),.001,1)
for i in range(11):
    x=-2.4+i*.48; p.rbox('primer',(x,.03,.02),(.012,.14,.20),.002,2)
    for k in range(9): p.lathe('alu',[(0,.002),(.004,.0014),(.0052,0)],8,Matrix.Translation((x+.03,.084,-.12+k*.032))@Matrix.Rotation(pi/2,4,'X'))
for k in range(4): p.tube(('red','black','cord','black')[k],[(-2.5+j*.12,.070-.004*k,.095+.012*k+.008*math.sin(j*.7+k)) for j in range(43)],.0034,8)
ob(p.make('bay')); X=[-1.68+.48*i for i in range(7)]; OFF=[0,.052,-.040,.066,.060,-.03,.06]; TW=[0,.022,-.018,.026,.026,-.015,.02]; GS=[]; HOTN=3
for i,x in enumerate(X): g=Gen((x+.0,0,0),straps=False,hot=True); q=ob(Gen.st,(x,0,0),sc=(1,1.07,1.07)); g.set(0,0,cordto=(GL/2+.03,0,-.14)); GS.append(g)
FL=spot((0,-.9,.2),(0,0,0),34,.55,(1,.95,.86),.012,.5); area((.3,-1.0,.7),(0,0,0),.9,5,(.62,.76,1)); area((0,-1.6,.1),(0,0,0),1.6,11,(.92,.95,1)); rm=area((-1,.0,.6),(0,0,0),.3,2,(1,.6,.3))
def cool(): [g.setheat(0) for g in GS]; PEEL.hide_render=True; STR.o.hide_render=True; [setattr(l_.data,'energy',0) for l_ in HL]
HL=[area((x+.05,-.10,.03),(x,0,0),.16,0,(1,.28,.05)) for x in X[1:6]]
def rowk(ks):
    for i,g in enumerate(GS): k=ks(i) if callable(ks) else ks; g.e.location=(X[i]+OFF[i]*k,-.0005*k,-.0012*k); g.e.rotation_euler=(9*OFF[i]*k,TW[i]*.5*k,TW[i]*k); g.set(0,0,cordto=(GL/2+.03,0,-.14))
_p=P_(); n_=30; V=[]
for j in range(n_+1): V+=[(-.0095,0,0),(.0095,0,0)]
_p.add(V,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(n_)],'pad'); PEEL=ob(_p.make('peel')); PEEL.modifiers.new('t','SOLIDIFY').thickness=.0022; sm('glue',(.85,.62,.20),.18,trans=.4,coat=.6); STR=Tube('glue',.0009,20)
def c3(t,x,u):
    for i,g in enumerate(GS):
        k=1.; 
        if i==4: k=smooth((t-31.85)/.75)*1.; 
        g.e.location=(X[i]+OFF[i]*k,-.0005*k,-.0012*k); g.e.rotation_euler=(9*OFF[i]*k,TW[i]*.5*k,TW[i]*k)
    cx=-.62+.95*smooth(u*.95+.03); view(Vector((cx-.10,-.52,.13))+hand(t,1.1),(cx+.06,0,-.005),36,3.5,.55); FL.location=(cx-.30,-.75,.26); aim(FL,(cx+.02+.10*math.sin(2.2*t),0,0))
def o3(t,x,u):   # sixty-two of them, each where the factory put it
    cool(); rowk(0); cx=-1.55+2.35*smooth(u*.98+.01); view(Vector((cx-.30,-.50,.17))+hand(t,.9),(cx+.12,0,-.005),32,4.5,.60); FL.location=(cx-.40,-.75,.28); aim(FL,(cx+.10,0,0))
def o4(t,x,u):   # and then you look closer
    cool(); rowk(lambda i:smooth((x-.10-.16*abs(i-2))/.34)); view(Vector((-.30-.06*u,-.92+.05*u,.24))+hand(t,1.),(-.14,0,-.01),33,5,.95); FL.location=(-.3,-.95,.35); aim(FL,(-.1,0,0))
def o5(t,x,u):   # the pad lets go
    cool(); rowk(0); i=2; a=smooth((x-.5)/2.6); sl=.030*smooth((x-2.3)/1.2); g=GS[i]; g.e.location=(X[i]+sl,0,-.001*a); g.e.rotation_euler=(.4*sl*8,0,.3*sl); x0=X[i]+.040; PEEL.hide_render=False; STR.o.hide_render=False; V=[]
    for j in range(n_+1):
        s_=j/n_; w=-1.95+1.55*s_; r_=GR+.0034+(.040*a*max(0,s_-.45)**1.5)*2.2; y,z=r_*math.sin(w),r_*math.cos(w); V+=[(x0-.0095+.004*a*s_,y-.012*a*max(0,s_-.5),z),(x0+.0095+.004*a*s_,y-.012*a*max(0,s_-.5),z)]
    PEEL.data.vertices.foreach_set('co',np.array(V,np.float32).ravel()); PEEL.data.update(); w=-.95; r0=GR+.0012; r1=GR+.004+.012*a; STR.bez((x0,r0*math.sin(w),r0*math.cos(w)),(x0+.002,r0*math.sin(w)-.003,r0*math.cos(w)-.004*a),(x0+.003,r1*math.sin(w),r1*math.cos(w)-.004*a),(x0+.002,r1*math.sin(w),r1*math.cos(w))); STR.o.hide_render=a>.8
    view(Vector((x0+.10-.04*u,-.215+.02*u,.085))+hand(t,.25),(x0-.005,-.02,.012),50,5,.225); FL.location=(x0+.25,-.55,.35); aim(FL,(x0,0,0))
def o6(t,x,u):   # every one still fired
    cool(); rowk(1); 
    for i,g in enumerate(GS):
        h=smooth((x-.12-.22*i)/1.1); h>0 and g.setheat(h*.8,.75); 
        if 0<i<6: HL[i-1].data.energy=1.3*h
    view(Vector((-.95+.55*u,-1.02,.30))+hand(t,.8),(-.30+.30*u,0,-.02),32,5,1.05); FL.location=(-.6,-.95,.35); aim(FL,(-.2,0,0)); FL.data.energy=14
def o7(t,x,u):   # too far over: pull all you want
    cool(); rowk(1); i=3; g=GS[i]; k=smooth((x-.5)/1.4); g.e.location=(X[i]-.012-.066*k,0,-.001); g.e.rotation_euler=(.5*k,0,-.03*k); tug=0
    for tp in(277.0,277.9,278.7): y=t-tp; tug=max(tug,math.sin(min(1,max(0,y)/.45)*pi) if 0<y<.45 else 0)
    ex=X[i]-.012+GL/2+.0345; g.set(0,0,cordto=(GL/2+.040+.066*k,-.014,-.105-.010*tug),wob=2*tug*math.sin(60*t)); g.pin.rotation_euler=(0,.55*k+.18*tug,0); view(Vector((ex-.12+.03*u,-.36,.075-.03*u))+hand(t,.4),(ex-.035,0,-.022),40,5,.38); FL.location=(ex-.3,-.65,.25); aim(FL,(ex,0,-.02))
def _c(F):
    def f(t,x,u):
        FL.data.energy=34; [setattr(g.pin,'rotation_euler',(0,0,0)) for g in GS]; F(t,x,u)
    return f
def c3_(t,x,u): cool(); rowk(0); c3(t,x,u)
ANIM.update(c3=_c(c3_),o3=_c(o3),o4=_c(o4),o5=_c(o5),o6=_c(o6),o7=_c(o7)); EXPO=.75
