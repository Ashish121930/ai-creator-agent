# the cockpit, at night, on the way down
from PIL import Image,ImageDraw,ImageFont
W_=world((.012,.020,.045),.9); em('cw',(1,.52,.17),6.); ft=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
def scr(nm,fn,st=1.6):
    f=f'{HERE_}/tex/{nm}.png'; im=Image.new('RGB',(512,512),(4,6,9)); fn(ImageDraw.Draw(im)); im.save(f); m=bpy.data.materials.new(nm); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); n=nt.nodes; t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f); e=n.new('ShaderNodeEmission'); e.inputs[1].default_value=st; o=n.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0]); MT[nm]=m
def pfd(d):
    d.polygon([(110,60),(400,60),(400,300),(110,210)],fill=(40,120,210)); d.polygon([(110,210),(400,300),(400,430),(110,430)],fill=(130,78,30)); d.line([(110,210),(400,300)],fill=(255,255,255),width=5)
    for k in range(-2,3): y=255+k*42; d.line([(215,y-12),(300,y+14)],fill=(240,240,240),width=3)
    d.line([(170,256),(225,256),(235,270)],fill=(255,220,40),width=8); d.line([(345,256),(290,256),(280,270)],fill=(255,220,40),width=8)
    for x in(25,418): d.rectangle((x,50,x+68,440),fill=(38,42,48)); [d.text((x+8,66+k*52),str((280-k*10) if x<100 else (140-k*5)*100)[:5],font=ft(20),fill=(230,230,230)) for k in range(7)]
    d.arc((130,330,380,580),200,340,fill=(230,230,230),width=5)
def nav(d):
    [d.arc((256-r_,470-r_,256+r_,470+r_),200,340,fill=(210,210,210),width=4) for r_ in(170,350)]; d.line([(256,470),(256,280),(370,120)],fill=(230,60,220),width=7); d.polygon([(256,440),(236,490),(276,490)],outline=(255,255,255)); [d.ellipse((x-6,y-6,x+6,y+6),outline=(60,220,230),width=3) for x,y in((370,120),(150,220),(330,300))]; d.text((200,20),'TRK 098',font=ft(28),fill=(80,240,110))
def eng(d):
    for i,x in enumerate((140,360)):
        for j,y in enumerate((130,330)): d.arc((x-80,y-80,x+80,y+80),130,400,fill=(225,225,225),width=7); a=math.radians(170+j*40); d.line([(x,y),(x+74*math.cos(a),y+74*math.sin(a))],fill=(255,255,255),width=6); d.text((x-20,y-30),('31','44')[j],font=ft(30),fill=(80,240,110))
scr('d_pfd',pfd); scr('d_nav',nav); scr('d_eng',eng); em('ledg',(.15,1,.3),3.); em('ledw',(1,.9,.7),2.2); em('leda',(1,.30,.01),0.); em('ledr',(1,.012,.006),0.); sm('pan',(.17,.185,.20),.55,nor='plastic_n',ns=9,nst=.4,grime=.25); sm('pan2',(.055,.06,.066),.6,nor='plastic_n',ns=9,nst=.4); sm('knob',(.03,.03,.032),.45); sm('sheep',(.42,.38,.30),.95,nor='carpet_n',ns=3,nst=1,sheen=.3); sm('emask',(.10,.105,.11),.5,nor='plastic_n',ns=20,nst=.3); sm('ered',(.55,.02,.02),.5); sm('gold',(.75,.52,.12),.35,.8)
q=P_()   # main panel, tilted, pilots at +y looking to -y
T=Matrix.Translation((0,-.62,.86))@Matrix.Rotation(-.20,4,'X')
def tb(mt,c,d,r=.004,seg=2,uv=None): V=Matrix.Translation(T@Vector(c)); q.rbox(mt,T@Vector(c),d,r,seg,rot=T.to_3x3())
tb('pan',(0,0,0),(1.72,.04,.42),.02,3)
def disp(x,z,w,mt): V=[T@Vector((x+a*w/2,.0225,z+b*w/2)) for a,b in((1,-1),(-1,-1),(-1,1),(1,1))]; q.add(V,[(0,1,2,3)],mt,False,[(0,0),(1,0),(1,1),(0,1)]); tb('knob',(x,.018,z),(w+.03,.008,w+.03),.004,2)
for x,mt in((.64,'d_pfd'),(.40,'d_nav'),(.10,'d_eng'),(-.40,'d_nav'),(-.64,'d_pfd')): disp(x,.03,.205,mt)
g=random.Random(3)
for i in range(26): x=-.80+i*.064; tb('knob',(x,.026,-.155),(.018,.022,.018),.004,2); tb('ledg' if g.random()<.25 else 'ledw' if g.random()<.4 else 'pan2',(x,.024,-.185),(.022,.006,.008),.001,1)
q.rbox('pan2',(0,-.60,1.115),(1.86,.40,.05),.022,4); 
for i in range(18): q.rbox('knob',(-.42+i*.05,-.392,1.115),(.020,.022,.020),.004,2)
for x in(-.30,-.12,.06,.24): q.rbox('ledw',(x,-.3995,1.128),(.07,.002,.014),.0,1)
# pedestal + throttles
q.rbox('pan',(0,-.10,.42),(.30,.80,.70),.03,3); 
for i in range(9):
    for j in range(4): q.rbox('knob' if (i+j)%3 else 'ledw',(-.10+j*.066,-.02+i*.036,.776),(.024,.016,.012),.003,1)
for x in(-.045,.045): q.rbox('knob',(x,-.30,.86),(.022,.05,.19),.008,2,rot=Euler((.35,0,0)).to_matrix()); q.rbox('sheep',(x,-.335,.955),(.05,.05,.045),.015,3)
# window frames
WF=[(-1.02,.28),(-.98,-.55),(-.50,-1.02),(.0,-1.12),(.50,-1.02),(.98,-.55),(1.02,.28)]
for (x,y) in WF: q.tube('pan2',[(x,y,1.12),(x*.93,y*.80+.02,1.72)],.034 if abs(x)>.01 else .026,10)
q.tube('pan2',[(x,y,1.12) for x,y in WF],.045,10); q.tube('pan2',[(x*.93,y*.80+.02,1.72) for x,y in WF],.045,10)
# overhead panel, side walls, ceiling, back wall
q.rbox('pan2',(0,.55,1.92),(1.9,2.3,.05),.02,2); [q.rbox('pan2',(s*1.10,.9,.95),(.06,1.6,2.0),.03,3) for s in(-1,1)]; q.rbox('pan2',(0,2.0,1.0),(2.2,.06,2.1),.02,2)
OT=Matrix.Translation((0,-.02,1.80))@Matrix.Rotation(-.30,4,'X')
def ov(mt,c,d,r=.003,seg=1,L=None): (L or q).rbox(mt,OT@Vector(c),d,r,seg,rot=OT.to_3x3())
ov('pan',(0,0,0),(.86,.86,.04),.015,3)
for i in range(12):
    for j in range(11):
        x,y=-.38+i*.069,-.38+j*.076
        if j==10 and 3<i<8: continue
        k=g.random(); ov('knob',(x,y,-.030),(.013,.013,.030),.004,2); 
        if k<.35: ov('ledg' if k<.10 else 'ledw',(x,y+.030,-.0215),(.030,.011,.004),.001,1)
for z in(-.19,.0,.19): ov('pan2',(z,0,-.0205),(.004,.84,.002),0,1)
q.rbox('carpet',(0,.5,-.02),(2.4,3.4,.04),0,1); ob(q.make('pit'))
# the warning lights, big enough to read
q=P_(); ov('knob',(0,.375,-.026),(.262,.066,.012),.004,2,q); ov('leda',(-.064,.375,-.034),(.118,.048,.006),.002,2,q); ov('ledr',(.064,.375,-.034),(.118,.048,.006),.002,2,q); ob(q.make('warn'))
def label(s,c,sz,mt='black'):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.size=sz; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.space_line=.95; cu.materials.append(MT[mt]); cu.font=bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',check_existing=True); o=ob(cu); o.matrix_world=OT@Matrix.Translation(c)@Matrix.Rotation(pi,4,'Y')@Matrix.Rotation(pi,4,'Z') if False else OT@Matrix.Translation(c)@Matrix.Rotation(pi,4,'X'); return o
label('CABIN\nALTITUDE',(.064,.375,-.0376),.0165); label('OXY\nON',(-.064,.375,-.0376),.0165)
# yokes
YK=[]
for s in(-1,1):
    p=P_(); p.tube('knob',[(0,0,0),(0,.0,.04)],.028,14); p.rbox('knob',(0,.0,.0),(.12,.05,.05),.018,3)
    for k in(-1,1): p.tube('knob',[(k*.04,0,0),(k*.11,0,-.012),(k*.145,.005,.03),(k*.155,.012,.10),(k*.140,.018,.145)],[.016,.017,.017,.018,.015],12)
    y=ob(p.make('yoke'),(s*.53,-.16,.80)); YK.append(y); ob(P_().tube('pan2',[(s*.53,-.20,.79),(s*.53,-.24,.45),(s*.53,-.20,.0)],.03,12).make('col'))
# seats and pilots
for s in(-1,1):
    m=seat_mesh(.16).make('ps'); o=ob(m,(s*.53,.46,.06)); ob(P_().rbox('sheep',(s*.53,.40,.535),(.46,.46,.04),.02,3).make('sh'))
CA=Pax('pil'); FO=Pax('pif'); SX=(.53,-.53); SY=.46
def gear(p):
    k=1; q=P_(); p.a; ey=(p.a.d['eye_l'][:3]+p.a.d['eye_r'][:3])/2; k=p.a.k; c=ey+np.array([0,.085,.0])*k
    q.tube('knob',[(.088*k*math.cos(a),c[1]+.0,c[2]+.018*k+.122*k*math.sin(a)) for a in np.linspace(0,pi,22)],.008,8)
    for s in(-1,1): q.lathe('knob',[(0,.022),(.030,.018),(.036,.004),(.034,-.008)],24,Matrix.Translation((s*.083*k,c[1],c[2]-.010*k))@Matrix.Rotation(s*pi/2,4,'Y'))
    m=p.a.mouth if hasattr(p.a,'mouth') else p.a.d['mouth']; q.lathe('emask',[(.044*k,.0),(.050*k,.006),(.049*k,.022),(.040*k,.046),(.024*k,.062),(0,.066)],32,Matrix.Translation((m[0],m[1]+.012*k,m[2]+.012*k))@Matrix.Diagonal((1,1,1.18,1))@Matrix.Rotation(pi/2,4,'X')); q.rbox('ered',(m[0],m[1]-.058*k,m[2]+.010*k),(.030,.012,.018),.004,2)
    for s in(-1,1): q.tube('ered' if s<0 else 'emask',[(s*.046*k,m[1]+.004*k,m[2]+.020*k),(s*.076*k,c[1]-.035*k,m[2]+.035*k),(s*.086*k,c[1]+.02*k,m[2]+.045*k)],.007,8); 
    q.tube('emask',[(m[0],m[1]-.050*k,m[2]-.012*k),(.02,m[1]-.055*k,m[2]-.09*k),(.07,m[1]-.01,m[2]-.17*k),(.13,m[1]+.05,m[2]-.23*k)],.010,8)
    o=ob(q.make('gear')); return o
GR_=[(CA,gear(CA)),(FO,gear(FO))]
_ep=P_(); [_ep.rbox('gold',(0,-.022+.0105*i,.0045),(.048,.005,.002),.0008,1) for i in range(4)]; _ep.rbox('navy',(0,0,0),(.052,.105,.008),.003,2); epm=_ep.make('ep')
def crew(t,hands=None,yk=0,mor={},lkc=(0,0),lkf=(0,0),R=None):
    YK[1].rotation_euler=(0,yk,0); YK[0].rotation_euler=(0,yk,0); c,s=math.cos(yk),math.sin(yk); g=lambda sx,k:np.array([sx+k*.150*c+.09*s,-.10,.80+.09*c-k*.150*s])
    CA.sit(t,(SX[0],SY,0),lk=lkc,lean=-.10,seed=3,seat=.52,L=g(SX[0],1)+[0,.05,-.03],R=R if R is not None else g(SX[0],-1)+[0,.05,-.03],mor=mor); FO.sit(t,(SX[1],SY,0),lk=lkf,lean=-.10,seed=6,seat=.52,L=(-.14,-.12,.93),R=g(SX[1],-1)+[0,.05,-.03],mor=mor)
    for p,o in GR_: on_bone(p.a,o,'Head')
L1=area((0,-.42,1.02),(0,.5,1.2),.9,2.2,(.55,.75,1),.12); L2=area((0,.55,1.86),(0,.2,.6),.8,5.5,(1,.84,.66)); L3=area((0,-1.6,1.9),(0,.3,1.2),1.2,11,(.42,.58,1)); L4=area((.75,-.35,.75),(.53,.4,1.2),.2,.9,(.6,.8,1)); L5=area((-.75,-.35,.75),(-.53,.4,1.2),.2,.9,(.6,.8,1))
g=np.random.default_rng(3); n=9000; a=g.uniform(-pi*.98,-pi*.02,n); d=g.uniform(1500,16000,n); P=np.c_[d*np.cos(a),d*np.sin(a),-2300+0*d]; P=P[(np.sin(P[:,0]/1900)+np.sin(P[:,1]/2300+1))>-.6]; n=len(P); s_=g.uniform(5,14,n)[:,None]; e=np.array([[1,0,0],[-.5,.87,0],[-.5,-.87,0],[0,0,1.5]]); V=(P[:,None]+e[None]*s_[:,None]).reshape(-1,3); F=(np.array([(0,1,3),(1,2,3),(2,0,3)])[None]+np.arange(n)[:,None,None]*4).reshape(-1,3); me=bpy.data.meshes.new('cl'); me.from_pydata(V.tolist(),[],F.tolist()); me.materials.append(MT['cw']); CT=ob(me); CT.visible_diffuse=False; CT.visible_shadow=False
def out(bank,pitch=0): CT.rotation_euler=(pitch,bank,0)
def lite(am=1.,rd=1.): setem(MT['leda'],1.0*am); setem(MT['ledr'],1.5*rd)
SHK=lambda t,s:Vector((s*math.sin(57*t),s*math.sin(49*t+1),s*math.sin(66*t+2)))
def l1(t,x,u): lite(); out(.05*math.sin(t)); crew(t,lkc=(-.15,.1),lkf=(.2,.15),yk=.05*math.sin(2*t)); view(Vector((.0,1.62-.22*u,1.50))+SHK(t,.004),(0,-.5,1.12),23,None)
def l2(t,x,u):
    lite(); out(0); s=np.array([.13,-.06,1.27]); w=x*2*pi*.9; y=smooth(x/.5)*(1-smooth((x-3.4)/.6)); R_=np.array([.40,-.05,.86])*(1-y)+(s+np.array([.02*math.sin(w),-.05*max(0,math.sin(w)),-.10*max(0,math.sin(w))+.03]))*y; crew(t,lkc=(-.62*y-.05,.05),lkf=(.62*y,.02),R=R_,mor={'squint':.8,'worry':.5}); view(Vector((.17+.03*u,-.98,1.40))+SHK(t,.003),(.02,.35,1.17),27,4,1.45)
def l3(t,x,u): b=smooth(x/2.6); lite(); out(-.34*b,-.10*smooth((x-1.6)/2.2)); crew(t,lkc=(.10,.12),lkf=(.15,.12),yk=.55*math.sin(pi*min(1,x/2.4))); view(Vector((.24,1.12-.12*u,1.46))+SHK(t,.004),(.12,-.8,1.12),24,None)
# altimeter
AX=Vector((0,-6,-60)); q=P_(); M_=Matrix.Translation(AX)@Matrix.Rotation(-pi/2,4,'X'); q.lathe('pan2',[(.115,.02),(.106,.03),(.100,.026),(.098,.0)],64,M_); q.lathe('knob',[(0,.0),(.10,.0)],64,M_); q.rbox('pan',AX+Vector((0,-.012,0)),(.6,.01,.4),.004,2)
sm('dialw',(.86,.87,.85),.6)
for k in range(50): a=2*pi*k/50; r0=.078 if k%5==0 else .087; c_=AX+Vector((0,.0015,0)); d_=Vector((math.sin(a),0,math.cos(a))); w_=Vector((math.cos(a),0,-math.sin(a)))*(.0013 if k%5==0 else .0006); q.add([c_+d_*r0-w_,c_+d_*r0+w_,c_+d_*.094+w_,c_+d_*.094-w_],[(0,1,2,3)],'dialw',False)
q.rbox('knob',AX+Vector((0,.004,.030)),(.094,.006,.030),.002,1); [q.lathe('steel',[(0,.012),(.005,.011),(.006,0)],8,Matrix.Translation(AX+Vector((sx*.12,-.008,sz*.12)))@Matrix.Rotation(-pi/2,4,'X')) for sx in(-1,1) for sz in(-1,1)]; ob(q.make('alt'))
def flat(s,loc,sz,mt='dialw'):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.size=sz; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.materials.append(MT[mt]); cu.font=bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',check_existing=True); return ob(cu,loc,(pi/2,0,pi))
for k in range(10): a=2*pi*k/10; flat(str(k),AX+Vector((-.066*math.sin(a),.002,.066*math.cos(a))),.017)
flat('ALTITUDE  FT',AX+Vector((0,.002,-.030)),.0085); ALT=flat('16000',AX+Vector((0,.0075,.030)),.024); ND=ob(P_().add([(-.0032,0,-.018),(.0032,0,-.018),(.0024,0,.072),(0,0,.082),(-.0024,0,.072)],[(0,1,2,3,4)],'dialw',False).lathe('knob',[(0,.004),(.010,.003),(.011,0)],24,Matrix.Rotation(-pi/2,4,'X')).make('nd'),AX+Vector((0,.010,0))); AL=[area(AX+Vector((.25,.5,.3)),AX,.15,1.6,(1,.93,.82)),area(AX+Vector((-.4,.3,-.1)),AX,.2,.5,(.4,.6,1))]
def l4(t,x,u): h=16000-6000*smooth(u*.96+.02); ALT.data.body=f'{int(h/20)*20:05d}'; ND.rotation_euler=(0,-2*pi*(h%1000)/1000,0); view(AX+Vector((.07-.05*u,.36-.05*u,.045))+SHK(t,.0012),AX,48,5.6,.36)
def l5(t,x,u): on=t<185.45; lite(1,1. if on else 0); c_=OT@Vector((.02,.375,-.03)); view(c_+OT.to_3x3()@Vector((-.05+.06*u,-.20+.03*u,-.40+.04*u))+SHK(t,.0012),c_,44,4,.45)
ANIM.update(l1=l1,l2=l2,l3=l3,l4=l4,l5=l5); EXPO=1.0
