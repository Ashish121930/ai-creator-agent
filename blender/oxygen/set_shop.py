# 1996: a pile of old cans on a workbench
world((.10,.11,.13),.45); sm('wood',(.26,.16,.085),.55,nor='brushed_n',ns=1.2,nst=.4,grime=.35,gs=1.5); sm('peg',(.30,.22,.13),.8,grime=.2); sm('card',(.42,.28,.15),.85,nor='plastic_n',ns=8,nst=.3,grime=.15); sm('tape',(.50,.38,.20),.25,coat=.5); sm('cap',(.75,.60,.05),.35,coat=.3); sm('form',(.80,.78,.71),.8); sm('ink',(.02,.035,.16),.5); sm('inkb',(.03,.03,.03),.7); sm('wallc',(.24,.27,.25),.8,grime=.25,gs=.6); em('tube_',(1,.95,.86),7); sm('bagp',(.8,.83,.85),.15,alpha=.22,coat=.6)
p=P_(); p.rbox('wood',(0,0,-.03),(3.6,.95,.06),.008,2).rbox('wallc',(0,1.6,.8),(7,.05,4),0,1).rbox('peg',(-.2,1.55,.85),(2.8,.03,1.1),.005,1).rbox('wallc',(0,.2,-1.0),(7,4,.05),0,1); [p.rbox('steel2',(x,y,-.52),(.06,.06,.95),.005,1) for x in(-1.7,1.7) for y in(-.4,.4)]
for i in range(9): x=-1.35+i*.28; p.tube('steel2',[(x,1.52,1.15),(x,1.52,.80-.05*(i%3))],.012,8); p.rbox('red' if i%3==0 else 'psudark',(x,1.51,.72-.05*(i%3)),(.03,.03,.16),.008,2)
p.tube('tube_',[(-1.2,.6,2.05),(1.2,.6,2.05)],.018,10); ob(p.make('shop'))
def lay(x,y,rz,**k): g=Gen((x,y,GR+.003),(random.Random(int(x*99)).uniform(0,6),0,rz),straps=False); g.set(0,0,cordto=(GL/2+.075,.02,-.030)); g.e.rotation_euler.x=0; return g
CN=[lay(-.62+(i%3)*.33+(.05 if i//3%2 else 0),-.20+(i//3)*.105,.03*((i*7)%5-2)) for i in range(12)]
MAN=Pax('mec'); BXH=ob(P_().rbox('card',(0,0,0),(.42,.30,.24),.004,2).rbox('tape',(0,0,.1208),(.41,.052,.001),0,1).rbox('tape',(0,-.1508,.07),(.052,.001,.10),0,1).make('bxh')); K1=area((-.7,-.9,1.35),(-.1,0,.0),.5,26,(1,.92,.80)); K2=area((1.4,.3,1.0),(0,0,0),.5,12,(.65,.80,1)); K3=area((0,.6,2.0),(0,.4,0),1.6,26,(1,.95,.88),.12)
# the caps nobody used
def cap_(L=None):
    p=L or P_(); p.lathe('cap',[(0,.034),(.0145,.034),(.0165,.032),(.0168,.0),(.0152,.0),(.0148,.030),(0,.031)],28); return p
cm=cap_().make('cap'); CAP=ob(cm); BG=[]; g=random.Random(7)
for i in range(17): BG.append(ob(cm,(.72+(i%5)*.046+.02*(i//5%2)+g.uniform(-.006,.006),-.24+(i//5)*.044+g.uniform(-.005,.005),.0005),(g.choice((0,pi,pi/2,pi/2)),0,g.uniform(0,6)))) 
[setattr(o,'location',o.location+Vector((0,0,.034 if abs(o.rotation_euler.x-pi)<.1 else .017 if o.rotation_euler.x>1 else 0))) for o in BG]
DM=lay(.42,-.17,0.); D2=[lay(.42,-.05,.03),lay(.42,.07,-.02)]
# box
bx=Vector((0,-3,0)); p=P_(); W,D,H=.52,.40,.30
for c,d in(((0,-D/2,H/2),(W,.005,H)),((0,D/2,H/2),(W,.005,H)),((-W/2,0,H/2),(.005,D,H)),((W/2,0,H/2),(.005,D,H)),((0,0,.003),(W,D,.005))): p.rbox('card',bx+Vector(c),d,.001,1)
p.rbox('wood',bx+Vector((0,0,-.03)),(3,1.6,.06),.005,1); p.rbox('wallc',bx+Vector((0,1.2,.6)),(5,.05,3),0,1); BOX=ob(p.make('box')); FLP=[]
for s in(-1,1): q=P_().rbox('card',(0,s*-D/4,0),(W,D/2,.004),.001,1).rbox('tape',(0,s*-D/2+s*.0,.0025),(W*.96,.05,.001),0,1); FLP.append((ob(q.make('fl'),bx+Vector((0,s*D/2,H))),s))
BC=[]
for i in range(6): gg=Gen(bx+Vector((-.02,-.145+(i%4)*.097 if i<4 else -.09+(i-4)*.10,.045 if i<4 else .125)),(0,0,.02*(i-2)),straps=False); gg.set(0,0,cordto=(GL/2+.03,.02,-.03)); BC.append(gg)
KB_=area(bx+Vector((-.6,-.7,1.1)),bx+Vector((0,0,.1)),.4,16,(1,.92,.80)); KB2=area(bx+Vector((.8,.2,.7)),bx,.4,6,(.65,.8,1))
# the form
fx=Vector((0,-7,0)); p=P_(); p.rbox('wood',fx+Vector((0,0,-.03)),(1.5,1.2,.06),.004,1).rbox('psudark',fx+Vector((0,0,.002)),(.26,.36,.004),.004,2).rbox('form',fx+Vector((0,-.004,.0050)),(.225,.31,.0012),0,1).rbox('steel',fx+Vector((0,.158,.010)),(.10,.03,.012),.004,2)
for k in range(9): p.rbox('inkb',fx+Vector((0,.085-.026*k,.0058)),(.20,.0007,.0002),0,1)
for x in(-.10,.02,.10): p.rbox('inkb',fx+Vector((x,-.019,.0058)),(.0007,.208,.0002),0,1)
ob(p.make('form')); FNT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def tx(s,loc,sz,mt='inkb',f=FNT,al='LEFT',sh=0): cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.size=sz; cu.align_x=al; cu.shear=sh; cu.materials.append(MT[mt]); cu.font=bpy.data.fonts.load(f,check_existing=True); return ob(cu,fx+Vector((*loc,.0062)))
tx('SHIPPING TICKET',(-.10,.118),.0135,f=FNT.replace('.ttf','-Bold.ttf')); tx('QTY',(-.097,.089),.0065); tx('DESCRIPTION',(-.060,.089),.0065); tx('5',(-.093,.064),.014,'ink',sh=.2); tx('boxes',(-.060,.064),.013,'ink',sh=.25); tx('oxygen canisters',(-.060,.038),.013,'ink',sh=.25)
# handwriting: strokes for E M P T Y, revealed as the pen moves
ST=[[(0,1),(0,0)],[(0,1),(.6,1.03)],[(0,.52),(.5,.54)],[(0,0),(.62,.03)],[(.95,0),(1.0,1),(1.32,.35),(1.64,1.02),(1.70,0)],[(2.05,0),(2.05,1)],[(2.05,1),(2.45,1.0),(2.62,.78),(2.42,.54),(2.05,.50)],[(3.18,1),(3.16,0)],[(2.85,1.02),(3.55,1.04)],[(3.80,1.02),(4.08,.55)],[(4.42,1.04),(4.02,0)]]
PTS=[]; 
for s_ in ST:
    s_=[np.array(q,float) for q in s_]; L_=[]
    for a,b in zip(s_[:-1],s_[1:]): L_+=[a+(b-a)*k/8 for k in range(8)]
    L_.append(s_[-1]); PTS.append(L_)
NP=sum(len(l_) for l_ in PTS); WTB=[Tube('ink',.00085,34) for _ in PTS]; pen=P_().tube('psudark',[(0,0,.012),(0,0,.135)],.0045,14).tube('steel',[(0,0,.012),(0,0,0)],[.0040,.0006],14).make('pen'); PEN=ob(pen)
KW=area(fx+Vector((-.25,.15,.45)),fx,.15,2.6,(1,.93,.82)); KW2=area(fx+Vector((.3,-.2,.35)),fx,.15,.9,(.7,.84,1))
def wpt(q): return Vector((fx.x-.060+.0235*q[0]+.004*q[1],fx.y-.0165+.0225*q[1],.0062))
def grp(): CAP.hide_render=True; BXH.hide_render=True; PEN.hide_render=True; [setattr(T_.o,'hide_render',True) for T_ in WTB]
def q1(t,x,u):
    grp(); BXH.hide_render=False; MAN.a.show(True); d_=smooth((x-.2)/1.7); stand(MAN.a,t,-.15,.98-.20*d_,-.98,0,seed=3,lk=(.10*math.sin(.9*x),.40),worry=.2,lean=.05+.12*d_,arms='bundle'); BXH.location=Vector(MAN.a.bund[0])+Vector((0,0,0)); BXH.rotation_euler=(0,0,0); view(Vector((-.95+.35*u,-1.55+.10*u,.72-.05*u))+hand(t),(-.12,.25,.30),28,4,1.6)
def q2(t,x,u): grp(); MAN.a.show(False); view(Vector((-.55+.55*u,-.62,.215))+hand(t,.6),(-.30+.42*u,-.08,.03),40,4,.62)
def q3(t,x,u):   # one little cap would have done it
    grp(); MAN.a.show(False); CAP.hide_render=False; e=Vector((.42+GL/2+.0305,-.17,GR+.003)); a=smooth((x-.5)/1.5); CAP.location=e+Vector((.10*(1-a)+.012,-.02*(1-a),.10*(1-a)**1.5)); CAP.rotation_euler=(0,-pi/2-.9*(1-a),0); b=smooth((x-3.5)/1.5); view(Vector((.70+.12*b,-.52-.10*b,.17+.10*b))+hand(t,.4),Vector((.565,-.17,.045)).lerp(Vector((.66,-.09,.03)),b),46-8*b,5,.38+.10*b)
def q4(t,x,u):
    grp(); MAN.a.show(False); 
    for o,s in FLP: k=smooth((x-.25-(.35 if s>0 else 0))/.85); o.rotation_euler=(s*(-2.1)*(1-k) if True else 0,0,0); o.location.z=H+.002*(s>0)
    view(bx+Vector((-.50+.10*u,-.80+.08*u,.72))+hand(t,.8),bx+Vector((0,0,.16)),34,5,.95)
def q5(t,x,u):   # somebody writes one word
    grp(); PEN.hide_render=False; MAN.a.show(False); m=min(1,max(0,(t-308.55)/1.35)); n=m*NP; k=0; tip=wpt((0,1)); 
    for T_,l_ in zip(WTB,PTS):
        c=min(len(l_),max(0,n-k)); T_.o.hide_render=c<1.5
        if c>=1.5: q=[wpt(l_[min(len(l_)-1,j*(c-1)/33)] if 0 else np.array(l_[int(j*(int(c)-1)/33)])) for j in range(34)]; T_.set(q)
        if 0<c<=len(l_): tip=wpt(l_[min(len(l_)-1,int(c)-1)])
        k+=len(l_)
    w=smooth((x-1.75)/.5); PEN.location=tip+Vector((.06*w,-.05*w,.0008+.05*w)); PEN.rotation_euler=(.55,.55,0); view(fx+Vector((-.03+.02*u,-.19+.02*u,.175-.01*u))+hand(t,.25),fx+Vector((-.004,-.004,.0)),46,5,.25)
ANIM.update(q1=q1,q2=q2,q3=q3,q4=q4,q5=q5); EXPO=.45
