# the lord's chamber, straight above the hall
EXPO=1.25; X1,Y0,Y1,H_=3.7,-3.6,3.4,3.9; RD=(.20,.030,.022); GN=(.045,.085,.055)
blocks('bst',.62,.32,.012)
box('bst',(-X1-.4,0,H_/2),(.8,8,H_),STN); box('bst',(X1+.4,0,H_/2),(.8,8,H_),STN); box('bst',(0,Y0-.4,H_/2),(9,.8,H_),STN)
wx,ww,wz0,wz1=-.15,.62,1.55,2.75
for a,b in((-X1,wx-ww/2),(wx+ww/2,X1)): box('bst',((a+b)/2,Y1+.4,H_/2),(b-a,.8,H_),STN)
box('bst',(wx,Y1+.4,wz0/2),(ww,.8,wz0),STN); box('bst',(wx,Y1+.4,(wz1+H_)/2),(ww,.8,H_-wz1),STN)
for s in(-1,1): box('wood',(wx+s*ww/4,Y1+.10,(wz0+wz1)/2),(ww/2-.012,.05,wz1-wz0-.02),(.12,.075,.04)); [box('iron',(wx+s*ww/4,Y1+.07,z),(ww/2-.05,.02,.045),IR) for z in(wz0+.2,wz1-.2)]
for i in range(26): box('beam',(-X1+.15+i*.29,0,-.03),(.283,8,.06),jit((.13,.08,.045),.18))           # floor boards
for i in range(9): box('beam',(0,Y0+.4+i*.85,-.24),(8,.22,.34),jit(BM,.15))
for i in range(6): box('beam',(0,Y0+.6+i*1.2,H_-.12),(8,.24,.30),jit((.12,.074,.042),.12))
box('beam',(0,0,H_+.08),(8,8,.1),BM)
def drape(a,b,z0,z1,col,n=7,amp=.05,mk='velv',ph=0,gather=0):
    a,b=Vector(a),Vector(b); d=b-a; L=d.length; d/=L; no=Vector((-d.y,d.x,0)); nu,nv=n*12,20; V=[]
    for j in range(nv+1):
        v=j/nv
        for i in range(nu+1): u=i/nu; w=amp*(.45+.55*v)*(math.sin(2*pi*n*u+ph)+.35*math.sin(2*pi*n*u*2.3+1.7+v)); uu=.5+(u-.5)*(1-gather*math.sin(pi*v)**2); p=a+d*uu*L+no*w; V.append((p.x,p.y,z1+(z0-z1)*v+.012*math.sin(9*u+ph)*(v==1)))
    bt(mk).add(V,[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)],col,True)
M['velv']=pbr('velv',rough=.9,noise=.22,nscale=5,bump=.002,bscale=260,spec=.15); [n for n in M['velv'].node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs['Sheen Weight'].default_value=.6
# wall hangings
drape((-X1+.06,3.2,0),(-X1+.06,-3.3,0),.35,3.35,GN,9,.035); drape((wx+ww/2+.35,Y1-.05,0),(2.55,Y1-.05,0),.35,3.3,(.17,.065,.03),6,.03); drape((-X1+.2,Y1-.05,0),(wx-ww/2-.3,Y1-.05,0),.35,3.3,GN,8,.03)
for z in(.55,3.12): box('brass',(1.55,Y1-.10,z),(1.95,.012,.05),(.30,.19,.06))
# the bed: oak posts, canopy, red curtains, furs
BX,BY,BWd,BL_=-2.15,1.15,1.95,2.35; PO=(.11,.066,.036)
for sx in(-1,1):
    for sy in(-1,1): x,y=BX+sx*BWd/2,BY+sy*BL_/2; cyl('wood',(x,y,0),(x,y,2.55),.055,PO,seg=16); ball('wood',(x,y,2.60),.075,PO); [cyl('wood',(x,y,z),(x,y,z+.05),.075,PO,seg=16) for z in(.55,1.5,2.3)]
for sy in(-1,1): box('wood',(BX,BY+sy*BL_/2,2.48),(BWd,.07,.12),PO); box('wood',(BX,BY+sy*BL_/2,.42),(BWd,.07,.24),PO)
for sx in(-1,1): box('wood',(BX+sx*BWd/2,BY,2.48),(.07,BL_,.12),PO); box('wood',(BX+sx*BWd/2,BY,.42),(.07,BL_,.24),PO)
box('velv',(BX,BY,2.55),(BWd,BL_,.03),RD); box('wood',(BX,BY+BL_/2-.02,1.0),(BWd-.1,.05,1.1),PO)
for a,b in(((BX-BWd/2,BY-BL_/2),(BX+BWd/2,BY-BL_/2)),((BX+BWd/2,BY-BL_/2),(BX+BWd/2,BY+BL_/2)),): drape((*a,0),(*b,0),2.20,2.52,RD,9,.022)
drape((BX+BWd/2,BY-BL_/2+.02,0),(BX+BWd/2,BY-BL_/2+.55,0),.12,2.45,RD,5,.045,gather=.45); drape((BX+BWd/2,BY+BL_/2-.6,0),(BX+BWd/2,BY+BL_/2-.02,0),.12,2.45,RD,5,.045,gather=.45); drape((BX-BWd/2+.02,BY-BL_/2+.02,0),(BX-BWd/2+.5,BY-BL_/2+.02,0),.12,2.45,RD,5,.04,gather=.4)
def matt(u,v): x=math.copysign(abs(u)**.6,u);y=math.copysign(abs(v)**.6,v); e=max(0,(1-abs(x)**9)*(1-abs(y)**12)); return (x*BWd*.48,y*BL_*.485,.50+.24*e**.35+.02*math.sin(6*x+2*y)*e+.012*math.sin(13*y+4*x)*e)
o=put(grid('lmat','bl0',matt,50,60),(BX,BY,0)); o.color=(.50,.44,.34,1)
def furf(u,v): x,y=u*1.08,v; dr=max(0,abs(x)-.96); return (min(1.0,abs(x))*math.copysign(1,x)*BWd*.50+0,(y*.74-.26)*BL_*.485,.815-dr*3.4+.018*math.sin(5*x+7*y)+.016*math.sin(11*x-5*y)+.010*math.sin(19*y+3*x))
M['furm']=pbr('furm',rough=1,noise=.5,nscale=7,bump=.02,bscale=60,obj=True,spec=.1); o=put(grid('fur','furm',furf,60,50),(BX,BY,0)); o.color=(.10,.055,.030,1)
for i in range(2): o=put(grid('lpil','pil',kit._pl,22,16,(.62,.58,.50)),(BX-.45+.9*i,BY+BL_/2-.33,.75),0,sc=1.25); o.rotation_euler=(.35,0,0)
# fireplace with a hood on the right wall
FX,FY=X1-.62,.75
for s in(-1,1): box('bst',(X1-.45,FY+s*1.05,.75),(.9,.34,1.5),(.34,.315,.28)); box('stone',(X1-.50,FY+s*1.05,1.52),(1.05,.44,.12),(.36,.33,.29))
box('stone',(X1-.50,FY,1.66),(1.08,2.60,.20),(.36,.33,.29))
bt('bst').add([Vector(p) for p in((X1,FY-1.22,1.76),(X1-1.0,FY-1.22,1.76),(X1-1.0,FY+1.22,1.76),(X1,FY+1.22,1.76),(X1,FY-.55,H_),(X1-.42,FY-.55,H_),(X1-.42,FY+.55,H_),(X1,FY+.55,H_))],CF,(.32,.295,.26))
box('stone',(X1-.55,FY,.05),(1.35,2.4,.10),(.16,.15,.14)); box('char',(X1-.03,FY,.8),(.05,1.8,1.5),(.03,.027,.025))
KP=len(B.get('log',Batch()).v)
def logs2():
    for q in((1.45,1.05,.20,.065,.03,11),(1.75,.95,.22,.06,-.04,12),(1.6,.85,.36,.055,.03,13)): log(*q)
    for i in range(220): a=rr.uniform(0,6.28);q=.42*rr.random()**.6; box('ember',(q*math.cos(a)*.6,q*math.sin(a),.11+rr.uniform(0,.03)),(rr.uniform(.01,.03),)*3,(1,1,1),rot=Euler((rr.random()*3,rr.random()*3,rr.random()*3)).to_matrix())
flush(); gl=group(logs2); gl.location=(FX,FY,.05)
ee.inputs[1].default_value=8; F=Fire((FX,FY,.02),1.05,e=50,name='LF')
# stool, chest, candle, rush mat
LX,LY,LR=1.42,.62,pi/2+.10
def bench(): 
    box('wood',(LX-.02,LY,.42),(.46,.62,.07),(.14,.088,.05)); [box('wood',(LX-.02+a,LY+b,.20),(.06,.06,.40),(.11,.07,.04)) for a in(-.17,.17) for b in(-.24,.24)]; box('velv',(LX-.02,LY,.475),(.44,.58,.05),RD)
bench(); box('wood',(.55,2.92,.32),(1.15,.55,.62),(.13,.08,.045)); [box('iron',(.55+q,2.635,.32),(.05,.02,.64),IR) for q in(-.42,0,.42)]; box('wood',(.55,2.92,.65),(1.2,.6,.05),(.15,.095,.055)); cyl('brass',(.35,2.9,.675),(.35,2.9,.70),.07,(.5,.36,.13)); cyl('pil',(.35,2.9,.70),(.35,2.9,.86),.018,(.75,.68,.5)); flush(); bpy.ops.object.select_all(action='DESELECT') if False else None
FLm=ball; cyl('globe',(.35,2.9,.865),(.35,2.9,.905),.009,(1,1,1),r2=.002); flush(); CL_=light('POINT',(.35,2.88,.93),(0,0,0),4,(1,.55,.22),.02,'cand')
straw(26000,9,lambda r:(r.uniform(-1.1,2.6),r.uniform(-2.6,2.4),.004+abs(r.normal(0,.006))))
def lordpose(a,t,sh=1.,lk=(0,.02),gz=(0,.05)):
    k=a.k; q=shiver(t+.7,sh); br=math.sin(2*pi*t/3.0); G=a.rest(); le=.13; root=np.array([.001*q,0,.50+.085*k]); G['Hips']=Rx(-.06); G['LHipJoint']=G['RHipJoint']=G['Hips']; G['LowerBack']=Rx(le*.6); G['Spine']=Rx(le+.005*br)@Rz(.005*q); G['Spine1']=Rx(le*1.7-.011*br)@Rz(.010*q)
    for b in a.bones:
        if b.startswith(('LeftSh','RightSh','Neck','Head')): G[b]=G['Spine1'].copy()
    for sd,l,s in(('Left','LL',1),('Right','RL',-1)): a.ik(G,root,l,np.array([s*.15*k,(-.44+.05*s)*k,a.h(sd+'Foot')[2]-a.floor]),(s*.35,-1,.8)); G[sd+'Foot']=Rz(s*.25); G[sd+'ToeBase']=G[sd+'Foot']
    P=a.fk(G,root)
    for sd,l,s in(('Left','LA',1),('Right','RA',-1)): sho=P[a.I[sd+'Arm']]; rub=.015*math.sin(t*3.1+s); a.ik(G,root,l,sho+np.array([-s*(.075+rub),-.41*k,-.235*k+.006*q]),(s*.8,.3,-.75)); a.hand(G,l[0],Rx(-.55)@G[sd+'ForeArm'])
    look(G,*lk); a.zfloor=0; a.apply(G,root,(LX,LY,0),LR,{'blink':max(.08,blinkf(t,33)),'worry':.3,'squint':.25},gz)
LF_=(math.sin(LR),-math.cos(LR),0); LC='cloak_lord.npz'
if A.sim or not os.path.exists(LC): _a=Actor('fan',1); lordpose(_a,0,0); simcloak(_a,LC,LF_,rad=.74,R0=.080,lift=.030,slope=.55); [bpy.data.objects.remove(o) for o in _a.objs]
LORD=Person('fan',2,'short02',(.23,.030,.024),LC,hair=(.50,.40),beard=True,LEN=.085,nh=52000); BRE=Breath(); FURC=Fur(LORD.ck,hairmat('fur',.62,.35),n=34000,L=.040)
o=light('SPOT',(wx-1.2,Y1+4.2,5.6),(wx,Y1+.1,2.1),2600,(.36,.58,1),.12,'moon'); o.data.spot_size=.5
light('AREA',(-1.2,-3.2,3.2),(-.5,1.2,.9),46,(.36,.52,1),2.2); light('AREA',(0,0,-3.),(0,1,-1),30,(.36,.52,1),2.); sky((.004,.006,.012),(.004,.006,.012),.5)
HZ=haze((0,0,1.2),(7.3,6.8,5.2),.004,.020)
def lord(t,**k): lordpose(LORD.a,t,**k); LORD.sync(); FURC.update(); BRE.update(t,LORD.a,per=3.0,ph=.95,amp=1.9,sc=1.3)
def base(t,f): HZ.default_value=(-.05*t,-.03*t,-.12*t); F.frame(20+f%125); CL_.data.energy=4*(1+.15*math.sin(t*9)); lord(t)
def s6(t,f):
    base(t,int(t*24)); z=key(t,(0,-1.15),(1.05,1.42),(4.8,1.30)); u=ease((t-.8)/4.1); c=Vector((-.35+.50*u,-3.15+.85*u,z)); tz=key(t,(0,-.35),(1.05,1.12),(4.8,1.02)); view(c,(-.18+.42*u,1.4,tz),key(t,(0,19.5),(4.8,23.5)),3.2,3.9-1.0*u,t,.004)
def s7(t,f):
    base(t+4.8,int((t+4.8)*24)); a=LORD.a; h=Vector(a.head_point(a.d['mouth']))+Vector((0,0,.045)); f3=Vector(LF_); sd=Vector((0,-1,0)); u=t/1.65; view(h+f3*.78+sd*(.80-.06*u)+Vector((0,0,.0)),h+f3*.10+Vector((0,0,-.035)),50,4.5,None,t,.003)
ANIM['s6']=s6; ANIM['s7']=s7
