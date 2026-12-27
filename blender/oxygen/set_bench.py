# the can on a workbench, cut open
world((.16,.18,.22),.55); ob(P_().rbox('table',(0,0,-.02),(3,2,.04),.004,2).make('table')); ob(P_().rbox('psudark',(0,1.3,.6),(4,.05,2),0,1).make('back'))
k1=area((-.45,-.45,.70),(0,0,.08),.35,16,(1,.94,.86)); k2=area((.55,.35,.40),(0,0,.08),.18,11,(.62,.80,1)); k3=area((0,-.2,1.0),(0,0,0),.7,5,(1,1,1)); k4=area((.1,-1.1,.35),(0,0,.12),.9,9,(1,.97,.93)); wl=area((0,1.0,.05),(0,1.3,.6),.5,3,(.35,.55,.9))
def soda():
    p=[]; pr=[(0,.004),(.020,.0035),(.0235,0),(.0262,.002),(.031,.010),(.0331,.016),(.0331,.103),(.031,.111),(.0272,.1185),(.0268,.1205),(.0275,.1222),(.0262,.1222),(.0255,.1195),(0,.1190)]
    for nm in('sodaA','sodaB'): q=P_(); q.lathe('alu',pr,72); q.lathe(nm,[(.0333,.0165),(.0333,.1025)],72,uvs=True); q.rbox('alu',(0,.006,.1200),(.016,.026,.0012),.0005,1); p.append(q.make(nm))
    return p
sA,sB=soda(); cA=ob(sA,(0,0,0)); cB=ob(sB,(0,0,.1215)); up=Gen((0,0,GL/2+.024),(0,-pi/2,0),straps=False,mech=False); g=Gen((0,0,.155),straps=True,hot=True)
STD=ob(P_().rbox('alu',(-.078,0,.055),(.018,.03,.11),.002,2).rbox('alu',(.040,0,.055),(.018,.03,.11),.002,2).rbox('alu',(-.02,0,.004),(.22,.12,.008),.002,2).make('stand'))
sm_=spark_mat(); p=P_(); q=random.Random(3)
for i in range(46): d=Vector((q.uniform(.05,1.2),q.gauss(0,1),q.gauss(0,1))).normalized(); a=q.uniform(.004,.012); p.tube('spark',[d*a,d*(a+q.uniform(.004,.016))],.0001,5)
p.lathe('spark',[(.0001,-.0025),(.0025,0),(.0001,.0025)],14); sp=ob(p.make('sp'),(GL/2+.0095,0,0),par=g.e); FLS=point((0,0,0),0,(1,.6,.25),.004); FLS.parent=g.e; FLS.location=(GL/2+.012,-.006,0); hl=area((0,-.04,.02),(0,0,.0),.2,0,(1,.25,.04))
band=MT['band'].node_tree.nodes['Principled BSDF']
def show(tall):
    for o in(cA,cB,up.can): o.hide_render=not tall
    for o in(g.can,g.st,g.ho,g.ham,g.pin,g.spr.o,g.cord.o,g.heat,sp,STD): o.hide_render=tall
def b3(t,x,u):
    show(True); a=smooth(x/.55); b=smooth((x-.35)/.55); cA.location=(.055+.25*(1-a),0,0); cA.rotation_euler=(0,0,-.35+3*(1-a)); cB.location=(.055,0,.1215+.30*(1-b)**2); cB.rotation_euler=(0,0,.5); cB.hide_render=x<.33; up.e.location=(-.055,0,GL/2+.024); up.e.rotation_euler=(0,-pi/2,.55); setem(sm_,0); FLS.data.energy=0; hl.data.energy=0
    view(Vector((-.10+.06*u,-.80,.22))+hand(t,.6),(0,0,.134),40,5,.80)
def b4(t,x,u):
    show(False); k1.data.energy=16-11*smooth(u); k4.data.energy=9-6*smooth(u); h=smooth((t-15.05)/3.3); g.set(1.8,1,cordto=(GL/2+.03,-.02,-.5)); g.pin.hide_render=True; g.cord.o.hide_render=True; g.setheat(h*.76,.62+.06*math.sin(9*t)); hl.data.energy=1.7*h; setem(sm_,0); sp.hide_render=True; FLS.data.energy=0; k=smooth((h-.35)/.4); band.inputs['Base Color'].default_value=(.80*(1-k)+.01,.36*(1-k)+.01,.05*(1-k)+.01,1)
    view(Vector((.33-.42*smooth(u),-.44-.05*u,.245-.02*u))+hand(t,.7),(.02-.02*u,0,.150),46,4.5,.46)
def b6(t,x,u):
    k1.data.energy=16; k4.data.energy=6
    show(False); g.setheat(0); tp=21.52; p_=2.2*smooth((t-tp)/.13); f=smooth((t-tp-.10)/.035); g.set(p_,f,cordto=(GL/2+.03,-.01,-.42),wob=math.sin(50*t)*math.exp(-8*max(0,t-tp))); e=math.exp(-7*max(0,t-tp-.15))*(t>tp+.13); setem(sm_,60*e); sp.scale=(1,)*3 if e<=0 else (.6+1.5*(1-e),)*3; sp.hide_render=e<.02; FLS.data.energy=1.1*e; hl.data.energy=0; band.inputs['Base Color'].default_value=(.80,.36,.05,1)
    s=.0016*math.exp(-9*max(0,t-tp-.13))*(t>tp+.13); view(Vector((GL/2+.052-.012*u,-.155,.182))+hand(t,.25)+Vector((s*math.sin(90*t),0,s*math.cos(77*t))),(GL/2+.028,0,.150),52,5.6,.158)
def fire(t,tp,ts,cam_):   # slow motion: ts = when the spring goes
    k1.data.energy=16; k4.data.energy=6; show(False); g.setheat(0); p_=1.45*smooth((t-tp)/1.0); f=smooth((t-ts)/.55)**1.6; e=math.exp(-1.5*max(0,t-ts-.53))*(t>ts+.53); g.set(p_,f,cordto=(GL/2+.03,-.01,-.42-.02*p_),wob=.4*math.sin(9*t)*(p_>0)); setem(sm_,60*e); sp.scale=(1,)*3 if e<=0 else (.5+2.2*(1-e),)*3; sp.hide_render=e<.02; FLS.data.energy=1.1*e; hl.data.energy=0; band.inputs['Base Color'].default_value=(.80,.36,.05,1); cam_()
def i4(t,x,u): fire(t,118.05,999,lambda:view(Vector((GL/2+.09-.02*u,-.230,.150))+hand(t,.25),(GL/2+.022,0,.128),44,5,.245))
def i5(t,x,u): s=.0012*math.exp(-3*max(0,t-121.85))*(t>121.85); g_=smooth(u); fire(t,118.05,121.3,lambda:view(Vector((GL/2+.075-.045*g_,-.150+.028*g_,.178-.008*g_))+hand(t,.2)+Vector((s*math.sin(70*t),0,s*math.cos(61*t))),(GL/2+.036-.022*g_,0,.151),54,5.6,.155-.026*g_)); g.pin.hide_render=t>119.9; g.cord.o.hide_render=t>119.9
def _p2(F):
    def f(t,x,u): g.pin.hide_render=False; g.cord.o.hide_render=False; F(t,x,u)
    return f
ANIM.update(b3=b3,b4=b4,b6=_p2(b6),i4=_p2(i4),i5=_p2(i5)); EXPO=.6
