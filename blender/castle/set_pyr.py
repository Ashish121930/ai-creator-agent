# teaser: the great pyramid at dusk, one side sliced away
EXPO=1.35; os.environ['X']='1'; q_=random.Random(7); BH=23.; HH=14.6; NL=46; M['sand']=pbr('sand',rough=.95,noise=.10,nscale=.25,bump=.12,bscale=1.6,spec=.1); blocks('lim',.62,.317,.010); LC_=(.50,.36,.21); M['hot'],_=emis('hot',(1,.45,.12),5); M['cor'],_c=emis('cor',(1,.55,.20),3.2)
for k in range(NL):
    w=BH*(1-k/NL)/2+.12; z=HH*k/NL; h=HH/NL; box('lim',(0,w/2,z+h/2),(2*w,w,h),jit(LC_,.10)); 
# passages on the cut face (y=0): descending, ascending, grand gallery, two chambers
def pas(a,b,h,w=.10,m='cor'): a,b=Vector(a),Vector(b); d=b-a; box(m,(a+b)/2+Vector((0,-.02,0)),(d.length,w,h),(1,1,1),rot=Matrix.Rotation(-math.atan2(d.z,d.x),3,'Y'))
E_=(-10.1,0,1.75); J=(-6.9,0,.35); pas(E_,(-3.6,0,-1.35),.16); pas(J,(-2.6,0,2.25),.16); pas((-2.6,0,2.45),(0.6,0,4.05),.56); pas((-2.6,0,2.22),(.1,0,2.22),.14); pas((.6,0,4.0),(1.5,0,4.0),.15); box('cor',(2.1,-.02,4.35),(1.15,.10,.85),(1,1,1)); box('cor',(.35,-.02,2.5),(.75,.10,.62),(1,1,1)); box('cor',(-2.6,-.02,-1.35),(2.0,.1,.45),(1,1,1)) if False else None
box('stone',(2.25,-.10,4.10),(.42,.14,.24),(.06,.045,.04)); [box('stone',(2.1,-.03,4.95+i*.20),(1.3,.12,.06),(.30,.20,.12)) for i in range(5)]
for x0,y0,s in((17,16,.55),(-19,20,.45)):
    for k in range(20): w=BH*s*(1-k/20)/2; box('lim',(x0,y0,HH*s*(k+.5)/20),(2*w,2*w,HH*s/20),jit(LC_,.10))
put(grid('snd','sand',lambda u,v:(u*110,v*80+28,-.05+.35*math.sin(u*19+v*7)+.25*math.sin(u*41-v*13)+1.8*max(0,abs(u)-.2)*math.sin(u*9+1)**2-(.4 if v<-.36 else 0)),130,90,(.50,.34,.18)),(0,0,0)); flush()
light('SUN',(-52,-30,20),(0,0,0),3.2,(1,.52,.24),.02); light('AREA',(20,-24,18),(0,0,4),1500,(.34,.42,.85),10); sky((.34,.16,.10),(.035,.05,.13),.9); [light('POINT',p,(0,0,0),e,(1,.5,.18),.2,'c') for p,e in(((2.1,-.7,4.4),30),((.35,-.7,2.5),20),((-1.1,-.7,3.3),20))]; DU=Snow(3000,(-18,-26,0),(18,2,9),(2.2,.1,-.1),r=(.004,.010),near=2.)
def n3(t,f): DU.update(t); _c.inputs[1].default_value=3.2*(.25+.75*ease(t/1.0)); u=t/2.9; view(mix3((-9.5,-28.5,2.2),(-6.0,-24.5,2.8),u),mix3((0,0,6.3),(.2,0,6.0),u),25,9,None,t,.02)
ANIM['n3']=n3
