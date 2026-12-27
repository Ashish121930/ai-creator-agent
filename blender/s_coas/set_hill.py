env('quarry_01_1k',1.1,1.9); EXPO=.05
AL=.50; L1=30.; RC=5.; AD=1.05      # climb angle, climb length, crest radius, drop angle
def path(s):
    """centre line: point, tangent, up"""
    d=np.array([math.cos(AL),0,math.sin(AL)]); A0=np.array([0,0,1.2])
    if s<=L1: a=AL; P=A0+d*s
    else:
        T=A0+d*L1; C_=T+np.array([math.sin(AL),0,-math.cos(AL)])*RC; q=(s-L1)/RC; a=AL-min(q,AL+AD); P=C_+RC*np.array([-math.sin(a),0,math.cos(a)])
        if q>AL+AD: P=P+np.array([math.cos(a),0,math.sin(a)])*(s-L1-RC*(AL+AD))
    return P,np.array([math.cos(a),0,math.sin(a)]),np.array([-math.sin(a),0,math.cos(a)]),a
SE=L1+RC*(AL+AD)+19.; S_=np.r_[np.arange(-6,L1,1.),np.arange(L1,SE,.35)]; sw=lambda y,z:[tuple(path(s)[0]+path(s)[2]*z+np.array([0,y,0])) for s in S_]
p=P_()
for s in(-1,1): p.tube('rail',sw(s*.62,.075),.075,16)
p.tube('spine',sw(0,-.42),.20,16); 
for s in np.arange(-5.5,SE,1.2):
    P,T,U,a=path(s); q=lambda y,z:tuple(P+U*z+np.array([0,y,0])); [p.tube('rail',[q(k*.62,.05),q(k*.12,-.32)],.04,10) for k in(-1,1)]; p.tube('rail',[q(-.6,-.10),q(.6,-.10)],.032,10)
ob(p.make('track')); p=P_(); SL=S_[S_<=L1+.6]; [p.tube('frame',[tuple(path(s)[0]+path(s)[2]*-.05+np.array([0,y,0])) for s in SL],.035,8) for y in(-.18,-.04)]; ob(p.make('trough'))
R=ob(rack_mesh(-18,int(L1/PT)+1)); R.matrix_world=Matrix.Translation((0,0,1.2))@Matrix.Rotation(-AL,4,'Y')
p=P_(); sm('sup',(.62,.64,.66),.4,.3,grime=.1); sm('grass',(.055,.10,.025),1.,nor='carpet_n',ns=.6,nst=1.,grime=.4,gs=.12); sm('path_',(.32,.30,.27),.9,grime=.2,gs=.4)
for s in list(np.arange(2,L1+3,4.))+[L1+RC*1.3+5,L1+RC*1.3+10]:
    P,T,U,a=path(s); z=P[2]-.45*math.cos(a)
    if z<1: continue
    for k in(-1,1): p.tube('sup',[(P[0]+.2*math.sin(a),k*.15,z),(P[0]+.2*math.sin(a),k*(.4+z*.17),-1)],.11,14)
    for h in np.arange(2.5,z-1,3.5): w=.4+(z-h)*.17; p.tube('sup',[(P[0]+.2*math.sin(a),-w,h),(P[0]+.2*math.sin(a),w,h)],.05,10)
for y in(-1.15,): # catwalk
    p.tube('sup',sw(y-.35,.95)[:32],.02,8); p.tube('sup',sw(y-.35,.5)[:32],.015,8); [p.tube('sup',[tuple(path(s)[0]+path(s)[2]*z+np.array([0,y-.35,0])) for z in(-.1,.95)],.018,8) for s in np.arange(-5,L1,2.)]
    for s in np.arange(-5,L1,.42): P,T,U,a=path(s); p.rbox('sup',tuple(P+U*-.12+np.array([0,y,0])),(.30,.66,.03),.004,1)
ob(p.make('supports')); ob(P_().rbox('grass',(20,0,-.25),(400,400,.5),0,1).make('ground')); tr=random.Random(4); p=P_(); sm('leaf',(.035,.095,.02),.9,nor='carpet_n',ns=.8,nst=1.,grime=.5,gs=.5); sm('leaf2',(.07,.12,.02),.9,nor='carpet_n',ns=.8,nst=1.,grime=.5,gs=.5); sm('bark',(.10,.065,.04),.95)
for i in range(70):
    x,y=tr.uniform(-40,95),tr.choice((-1,1))*tr.uniform(13,55); h=tr.uniform(5,10); p.tube('bark',[(x,y,0),(x,y,h*.6)],.18,8)
    for k in range(5): r_=h*tr.uniform(.18,.28); p.cushion(tr.choice(('leaf','leaf2')),(x+tr.gauss(0,h*.12),y+tr.gauss(0,h*.12),h*tr.uniform(.5,.95)),(2*r_,2*r_,1.8*r_),r_*.8,Euler((tr.random(),tr.random(),tr.random())).to_matrix(),0,5)
ob(p.make('trees'))
# far-off park: a wheel and striped tents
p=P_(); sm('tentr',(.60,.03,.02),.7); sm('tentw',(.75,.74,.70),.7); wx,wy,wz=62,34,15
p.tube('sup',[(wx+13*math.cos(a),wy,wz+13*math.sin(a)) for a in np.linspace(0,2*pi,61)],.18,8,False); [p.tube('sup',[(wx,wy,wz),(wx+13*math.cos(a),wy,wz+13*math.sin(a))],.07,6) for a in np.linspace(0,2*pi,17)[:-1]]; [p.cushion(('tentr','shelly','rail')[i%3],(wx+13*math.cos(a),wy-.3,wz+13*math.sin(a)-1.2),(1.7,1.4,1.7),.5,None,0,5) for i,a in enumerate(np.linspace(0,2*pi,17)[:-1])]; [p.tube('sup',[(wx,wy,wz),(wx+s*6,wy,0)],.3,8) for s in(-1,1)]
for x,y in((34,24),(46,22),(26,-22)):
    for k in range(12): a=2*pi*k/12; b=2*pi*(k+1)/12; p.add([(x+4*math.cos(a),y+4*math.sin(a),2.4),(x+4*math.cos(b),y+4*math.sin(b),2.4),(x,y,5.6),(x+4*math.cos(a),y+4*math.sin(a),0),(x+4*math.cos(b),y+4*math.sin(b),0)],[(0,1,2),(3,4,1,0)],('tentr','tentw')[k%2],False)
ob(p.make('park'))
# the train
def carbody():
    p=P_(); S0=[(-.95,.34,.46,.30),(-.80,.50,.52,.44),(-.2,.55,.55,.48),(.6,.55,.55,.48),(1.05,.50,.52,.42),(1.30,.36,.46,.30)]
    p.cushion('shellr',(.18,0,.56),(2.25,1.16,.46),.17,None,.03,18); p.rbox('shelly',(.18,0,.50),(2.10,1.21,.07),.03,3); 
    for x in(-.30,.75):
        p.cushion('seat',(x-.02,0,.86),(.52,.96,.12),.05,None,.01,10); p.cushion('seat',(x-.36,0,1.22),(.13,.98,.72),.055,Matrix.Rotation(-.16,3,'Y'),.01,12); [p.cushion('seat',(x-.43,s*.25,1.66),(.11,.30,.24),.045,Matrix.Rotation(-.16,3,'Y'),.01,8) for s in(-1,1)]; p.tube('spst',[(x+.26,-.44,.72),(x+.20,-.40,1.10),(x+.20,.40,1.10),(x+.26,.44,.72)],.022,12); p.tube('rub',[(x+.20,-.36,1.10),(x+.20,.36,1.10)],.036,14)
    return p.make('carbody')
def nose(): p=P_(); p.cushion('shellr',(1.42,0,.62),(.95,1.02,.52),.24,None,.03,16); p.cushion('shelly',(1.60,0,.66),(.62,.60,.36),.17,None,.03,12); [p.lathe('camw',[(0,.03),(.06,.025),(.075,0)],24,Matrix.Translation((1.83,s*.30,.66))@Matrix.Rotation(pi/2,4,'Y')) for s in(-1,1)]; return p.make('nose')
CB,CH=carbody(),chassis(); TR=[]
for i in range(4): e=empty(); ob(CB,par=e); ob(CH,par=e); i==0 and ob(nose(),par=e); TR.append(e)
NM=['teen','ais','afm','mom','asm','aff']; PAX=[Pax(n) for n in NM]; RID=[]
def riders(up):
    """seat everybody once, hands on the bar or in the air; frozen copies ride along"""
    for o in RID: bpy.data.objects.remove(o)
    RID.clear(); k=0; [hide(P.a.objs,False) for P in PAX];  rr=random.Random(3)
    for ci in range(4):
        for x in(-.30,.75):
            for s in(-1,1):
                P=PAX[k%6]; k+=1; loc=(0,0,0); w=rr.uniform(-.04,.04); hy=-.46; dz=.92-.468
                if up: L=(.20+w,-.12+w,1.42+w*2); R_=(-.22+w,-.10,1.44-w*2)
                else: L=(.14,-.40,.665); R_=(-.14,-.40,.665)
                P.sit(1.3+k,loc,0.,L=L,R=R_,lk=(rr.uniform(-.35,.35),rr.uniform(-.15,.1)),lean=.06 if not up else .02,seed=k,seat=.468,lp=(1,.3,-.5) if not up else (1,.3,.2),rp=(-1,.3,-.5) if not up else (-1,.3,.2),mor={'open':.9 if up else .15,'smile':.8} if True else {})
                bpy.context.view_layer.update()
                for me,o in P.frozen(): q=ob(me); q.matrix_parent_inverse=Matrix(); q.parent=TR[ci]; q.matrix_basis=Matrix.Translation((x-.03,s*.25,dz))@Matrix.Rotation(pi/2,4,'Z')@o.matrix_world; RID.append(q)
    for P in PAX: hide(P.a.objs,True)
UPS=[None]
def train(s,up=False):
    if UPS[0]!=up: riders(up); UPS[0]=up
    for i,e in enumerate(TR): P,T,U,a=path(s-i*2.55); e.matrix_world=Matrix.Translation(V3(tuple(P)))@Matrix.Rotation(-a,4,'Y')
def at(s,x=0,y=0,z=0): P,T,U,a=path(s); return V3(tuple(P+T*x+U*z+np.array([0,y,0])))
def a1(t,x,u): s=11.+float(XT(t)); train(s); k=smooth(u); view(at(s,4.7-.5*k,-1.02+.1*k,1.25)+hand(t,3),at(s,-1.6,0,1.02),25)
ANIM['a1']=a1
def a2(t,x,u): s=11.+float(XT(t)); train(s); k=smooth(u); view(V3((at(s)[0]+3.5,-13.5+1.2*k,3.2))+hand(t,3),at(s,-2.,0,1.2),30)
ANIM['a2']=a2
def e1(t,x,u): s=L1-1.4+1.05*(t-43.5); train(s); k=smooth(u); view(at(L1+2.2,-.2,-7.6+.6*k,1.6)+hand(t,3),at(L1+.8,-.4,0,.85),30)
ANIM['e1']=e1
def fall(t): y=t-47.6; return L1+2.7+1.0*y+.52*y**2.35
def e3(t,x,u): s=fall(t); train(s,True); view(at(s,3.7,-.9,1.55)+hand(t,3),at(s,-2.2,.1,1.10),26)
ANIM['e3']=e3
def e4(t,x,u): s=fall(t); train(s,True); view(at(L1+RC*1.55+8.5,0,-5.6,.6)+hand(t,4),at(min(s,L1+RC*1.55+9),-1.6,0,.9),27)
ANIM['e4']=e4
def f2(t,x,u): s=6.+float(XT(t-50)); train(s); k=smooth(u); view(V3((at(s)[0]-7.5-1.5*k,-8.5-2.5*k,2.0+.6*k))+hand(t,3),at(s,4.+2*k,0,2.2+1.*k),25)
ANIM['f2']=f2
