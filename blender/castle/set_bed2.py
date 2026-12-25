_t=open(HERE_+'/set_bed.py').read(); _i=_t.index("drape((BX+BWd/2,BY-BL_/2+.02,0)"); _j=_t.index("\n",_i); _t=_t[:_i]+_t[_j:]; _t=_t.replace("bench(); box('wood',(.55,2.92","flush(); BEN=group(bench); box('wood',(.55,2.92"); exec(_t)
_h=open(HERE_+'/set_hall.py').read(); _i=_h.index("def tompose("); exec("SEAT=.30\n"+_h[_i:_h.index("\nTOMC=",_i)])
FURO=[o for o in bpy.data.objects if o.type=='MESH' and o.data.name.startswith('fur') and o.data.materials and o.data.materials[0].name=='furm'][0]; FURO.hide_render=True
SH_=lambda *n: any(j[0] in n for j in JOBS)
yF,yB,xR,xL=BY-BL_/2-.07,BY+BL_/2-.03,BX+BWd/2+.08,BX-BWd/2-.02; ym=BY-.02; xm=BX
CU=[Curt((xR,yB),(xR,ym),.10,2.45,RD,9,.032,seed=1),Curt((xR,yF),(xR,ym),.10,2.45,RD,9,.032,seed=2),Curt((xR,yF),(xm,yF),.10,2.45,RD,8,.030,seed=3),Curt((xL,yF),(xm,yF),.10,2.45,RD,8,.030,seed=4),Curt((xL,yF),(xL,yB),.10,2.45,RD,16,.030,seed=5)]
def curt(v,sw=0,t=0): [c.set(q,sw,t+i) for i,(c,q) in enumerate(zip(CU,v))]
OPEN=(.24,.24,.22,.26,1.); SHUT=(1.02,1.02,1.03,1.03,1.)
# ---- the lord in his bed
LIEQ=SH_('b2','b3','b4','b5','c1','d1','d2','e1','e8'); LX2=BX+.40
if LIEQ:
    LB=Person('fan',2,'short02',None,None,hair=(.50,.40),beard=True,LEN=.085,nh=40000); LB.a.parts['shoes03'][0].hide_render=True; LB.a.parts['shoes03'][0]['hid']=1; _P=lie(LB.a,(0,0,0),0,lift=.10); HY=_P[LB.a.I['Head']][1]; LOCB=(LX2,BY+.70-HY,.755)
    lie(LB.a,LOCB,0,up=.34); _V=averts(LB.a); _V=_V[_V[:,1]<BY+.50]; base_=.80; MM=np.stack(np.meshgrid(np.linspace(BX-.90,BX+.90,60),np.linspace(BY-1.1,BY+.42,60)),-1).reshape(-1,2); _V=np.concatenate([_V,np.c_[MM,np.full(len(MM),base_)]]); cP,cn=cover(_V,BX-.985,BX+.985,BY-1.16,BY+.44,.62,nx=110,ny=90,th=.045,am=.016,bl=3.); FC=covermesh(cP,cn,'furm',(.10,.055,.030),'furc',.05)
    SHT=covermesh(np.stack([cP[-333:].reshape(3,111,3)[k]+np.array([0,.035+.05*k,.02-.012*k]) for k in range(3)]).reshape(-1,3),(110,2),'pil',(.72,.68,.60),'sheet',.02)
def lordbed(t,blink=1.,up=.34,mor=None,lk=(0,0),gz=(0,0),br=True):
    m={'blink':blink}; m.update(mor or {}); lie(LB.a,LOCB,0,t,up=up,mor=m,lk=lk,gz=gz); LB.sync(); br and BRE.update(t,LB.a,per=3.4,ph=.6,amp=1.0,sc=.9)
def bedshow(v):
    if LIEQ:
        for o in LB.a.objs+[h.o for h in LB.things]: o.hide_render=(not v) or bool(o.get('hid'))
        FC.hide_render=SHT.hide_render=not v
        FURO.hide_render=v
    else: FURO.hide_render=False
def lordshow(v):
    for o in LORD.a.objs+[h.o for h in LORD.things]+[LORD.ck.o,FURC.o]: o.hide_render=(not v) or bool(o.get('hid'))
    show(BEN,v)
def hidebreath():
    for p in BRE.p: p[0].hide_render=True
# ---- Tom, his corner, the straw, the dog
TOMS=SH_('e1','e2','e3'); TOML=SH_('e5','e6','e7','e8','n1'); CXY=(2.72,-2.02)
if TOMS: TOM=Person('boy',2,'short02',(.17,.115,.065),'cloak_tom.npz'); SEATO=group(lambda:ball('sack',(0,0,.15),.30,(.25,.20,.13),s=(1,1,.56),u=36,v=20)); [SEATO.children[0].__setitem__('hid',0)]
def tomat(t,x,y,rz,**k):
    global TX,TY,TR
    TX,TY,TR=x,y,rz; tompose(TOM.a,t,**k); TOM.sync(); BRE.update(t,TOM.a,ph=1.2,amp=1.2); SEATO.location=(x-.03*math.sin(rz),y+.03*math.cos(rz),0); return Vector((x+math.sin(rz)*.11,y-math.cos(rz)*.11,.80))
_g=np.random.default_rng(5)
def moundz(x,y): return .17*np.exp(-(np.abs(x/.50)**3.2+np.abs(y/.86)**3.4))*(1+.16*np.sin(9*x+3)*np.sin(7*y))
def mound():
    n=36000; x=_g.uniform(-.72,.72,n); y=_g.uniform(-1.12,1.12,n); k=moundz(x,y)>_g.uniform(0,.05,n); x,y=x[k],y[k]; it=iter(range(len(x))); z=moundz(x,y); straw(len(x),6,lambda r:(lambda i:(x[i],y[i],max(.004,z[i]+r.normal(.002,.012))))(next(it)))
MO=newobs(mound); MBM=put(grid('mdb','straw',lambda u,v:(u*.7,v*1.1,float(moundz(np.array(u*.7),np.array(v*1.1)))-.012),40,50,(.16,.115,.055)),(0,0,0)); MO.append(MBM); MOE=bpy.data.objects.new('moe',None); S.collection.objects.link(MOE); MOE.location=(*CXY,0)
for o in MO: o.parent=MOE
def moundset(u): 
    show(MOE,u>0); MOE.scale=(1,1,max(.02,u))
def falling(n=900,seed=9): r=np.random.default_rng(seed); return [(r.uniform(-.5,.5),r.uniform(-.8,.8),r.uniform(0,3.0)) for _ in range(n)]
if SH_('e4'):
    FSO=[]; 
    for b in range(24):
        pr_=set(bpy.data.objects); straw(90,300+b,lambda r:(r.normal(0,.20),r.normal(0,.30),r.uniform(-.10,.10))); FSO+=list(set(bpy.data.objects)-pr_)
if TOML:
    TB=Person('boy',2,'short02',None,None); TB.a.parts['shoes03'][0].hide_render=True; TB.a.parts['shoes03'][0]['hid']=1; _P=lie(TB.a,(0,0,0),0,lift=.10); HT=_P[TB.a.I['Head']][1]; LOCT=(CXY[0]+.06,CXY[1]-.52+HT,.145); WCOL=(.17,.115,.065); WC_=None
def tombed(t,top,blink=1.,lk=(0,0),gz=(0,0),dogin=None):
    """top: how far up the wool reaches (metres past the neck, towards the nose)"""
    global WC_
    lie(TB.a,LOCT,pi,t,up=.24,mor={'blink':blink,'worry':.0},lk=lk,gz=gz); TB.sync(); V=averts(TB.a); ny=TB.a.Pw[TB.a.I['Neck']][1]; yt=ny-top; V=V[V[:,1]>yt-.01]; X,Y=np.meshgrid(np.linspace(CXY[0]-.55,CXY[0]+.6,44),np.linspace(yt,CXY[1]+1.62,74)); g=np.c_[X.ravel(),Y.ravel(),moundz(X.ravel()-CXY[0],Y.ravel()-CXY[1])]; V=np.concatenate([V,g])
    P,n=cover(V,CXY[0]-.56,CXY[0]+.62,yt,CXY[1]+1.60,.0,nx=90,ny=140,th=.016,am=.016,bl=2.9,seed=4,dil=13)
    if WC_ is None: M['twool']=woolmat((.115,.026,.018)); WC_=covermesh(P,n,'twool',(1,1,1),'wool',.014)
    else: WC_.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); WC_.data.update()
    BRE.update(t,TB.a,per=3.2,ph=.4,amp=.8,sc=.7)
def tomlshow(v):
    if TOML:
        for o in TB.a.objs+[h.o for h in TB.things]: o.hide_render=(not v) or bool(o.get('hid'))
        if WC_: WC_.hide_render=not v
DOG=Dog(scale=.95) if SH_('e6','e7','e8','n1') else None
# a copper fire cover, the couvre-feu
def cov_(u,v): a=(u+1)*pi/2; e=(v+1)*pi/4; r=.43; return (-r*math.sin(a)*math.cos(e)*.95,r*math.cos(a)*math.cos(e)*1.15,r*math.sin(e)*1.02)
M['copp']=pbr('copp',rough=.38,noise=.35,nscale=6,bump=.006,bscale=26,metal=1); CVO=put(grid('cvf','copp',cov_,40,24,(.55,.27,.13)),(FX,FY,.10)); CVO.modifiers.new('t','SOLIDIFY').thickness=.012; CVH=group(lambda:[cyl('copp',(-.30,-.10,.40),(-.40,-.10,.47),.012,(.5,.25,.12)),cyl('copp',(-.30,.10,.40),(-.40,.10,.47),.012,(.5,.25,.12)),cyl('copp',(-.40,-.11,.47),(-.40,.11,.47),.016,(.5,.25,.12)),[cyl('copp',(-.43*.95*math.sin(a),.43*1.15*math.cos(a),0),(-.43*.95*math.sin(a+.12),.43*1.15*math.cos(a+.12),0),.016,(.5,.25,.12)) for a in np.arange(0,pi-.06,.12)]]); CVH.parent=CVO; CVH.location=(0,0,0)
CO2=light('POINT',(FX-.25,FY,.34),(0,0,0),0,(1,.32,.08),.18,'coal2'); FIL=light('AREA',(-.4,-2.9,3.0),(1.2,.4,.7),0,(.40,.55,1),1.6,'fil'); INB=light('AREA',(BX-.3,BY-.5,2.35),(BX+.3,BY+.6,.8),0,(1,.62,.36),.8,'inb')
KEYL=light('AREA',(.2,1.55,1.05),(LX2,BY+.75,1.0),0,(1,.45,.16),.5,'key'); TH=Thermal(4); LT=[o for o in bpy.data.objects if o.type=='LIGHT']
def fire(t,f,m=1.,rt=1.,off=2): F.o.hide_render=m<.01; F.frame(off+int(f*rt)%146,max(.001,m)); HZ.default_value=(-.05*t,-.03*t,-.12*t); CL_.data.energy=4*(1+.15*math.sin(t*9))
def coals(t,k=1.): fire(t,0,0); ee.inputs[1].default_value=2.2*k; CO2.data.energy=15*k*(1+.10*math.sin(t*5.1)+.08*math.sin(t*8.3+1))
def RESET():
    TH.off(); lordshow(True); bedshow(False); hidebreath(); curt(OPEN); moundset(0); tomlshow(False); show(CVO,False); CO2.data.energy=0; FIL.data.energy=0; INB.data.energy=0; KEYL.data.energy=0; ee.inputs[1].default_value=8; F.o.hide_render=False; DOG and DOG.show(False)
    if TOMS: [setattr(o,'hide_render',True) for o in TOM.a.objs+[h.o for h in TOM.things]+[TOM.ck.o]]; show(SEATO,False)
    if SH_('e4'): [setattr(o,'hide_render',True) for o in FSO]
def tomsshow():
    for o in TOM.a.objs+[h.o for h in TOM.things]+[TOM.ck.o]: o.hide_render=bool(o.get('hid'))
    show(SEATO,True)
def lhead(a,dz=.045): return Vector(a.head_point(a.d['mouth']))+Vector((0,0,dz))
def a5(t,f):
    lordshow(False); q=ease((t-.5)/2.1); fire(t,f,.62*(1-ease((t-1.2)/1.5))); show(CVO,True); CVO.location=(FX-1.05+1.02*q,FY,.105+.10*math.sin(pi*q)*(1-q)); CO2.data.energy=14*(1-.72*q); ee.inputs[1].default_value=7; FIL.data.energy=26; view(mix3((1.35,-.62,.98),(1.62,-.42,.80),t/5.1),(2.90,.72,.36),34,3.2,None,t,.004)
def l2(t,f): fire(t,f,1.1,.9); lord(t+20,lk=(key(t,(0,-.05),(3,.08)),.06)); u=ease(t/6.5*.9+.05); view(mix3((-.25,-2.55,1.05),(.55,-2.35,1.30),u),mix3((2.25,.62,1.0),(2.55,.75,1.45),u),mix3((25,0,0),(28,0,0),u)[0],4,None,t,.006)
def l4(t,f): fire(t,f,1.15); FIL.data.energy=55; lordshow(False); hidebreath(); u=ease(t/3.7); view(mix3((.75,-.35,.78),(1.05,-.15,.95),u),mix3((3.1,.75,.85),(3.2,.75,2.75),u),24,5,None,t,.005)
def l5(t,f): fire(t,f,1.05,.9); lord(t+30,lk=(key(t,(0,0),(4.4,0),(5.6,-.5)),key(t,(0,.02),(3.5,.10),(5.,.0))),sh=1.6); h=lhead(LORD.a); u=t/6.6; view(h+mix3((.30,-.92,.02),(.62,-.66,-.02),ease(u)),h+Vector((.10,0,-.035)),mix3((52,0,0),(60,0,0),u)[0],4,None,t,.003)
def b1(t,f): fire(t,f,1.); FIL.data.energy=70*ease((t-1.4)/1.5); lord(t+40,lk=(key(t,(0,-.2),(1.3,-.95),(9,-.95)),.02)); h=lhead(LORD.a); u=ease((t-1.5)/2.4); view(mix3((2.55,-.95,1.42),(1.75,-1.30,1.52),u),h.lerp(Vector((-2.1,.75,1.25)),u),mix3((40,0,0),(24,0,0),u)[0],3.5,None,t,.004)
def b2(t,f): fire(t,f,.95,off=20); FIL.data.energy=75; INB.data.energy=3.; lordshow(False); bedshow(True); lordbed(t); u=ease(t/4.6); view(mix3((.55,-2.75,1.50),(-.10,-2.10,1.42),u),mix3((-1.9,.9,1.30),(-1.85,1.0,1.20),u),mix3((25,0,0),(27,0,0),u)[0],5,None,t,.005)
def b3(t,f):
    fire(t,f,.9,off=6); FIL.data.energy=75; lordshow(False); bedshow(True); lordbed(t,br=False); hidebreath(); k=lambda a,b,o,c: key(t,(a,o),(b,c)); v=(k(.55,1.55,.24,1.02),k(.65,1.62,.24,1.02),k(2.85,3.95,.22,1.03),k(1.75,2.65,.26,1.03),1.); sw=max(0,1-abs(t-1.3)/.9)+max(0,1-abs(t-2.3)/.8)+max(0,1-abs(t-3.6)/.8); curt(v,sw,t*1.5); INB.data.energy=3.*max(0,1-t/3.5); u=ease(t/6.); view(mix3((1.05,-2.55,1.55),(.35,-2.05,1.42),u),mix3((-1.75,.75,1.25),(-1.7,.7,1.22),u),mix3((24,0,0),(27,0,0),u)[0],5,None,t,.005)
def b4(t,f): fire(t,f,.4); lordshow(False); bedshow(True); curt(SHUT); lordbed(t,br=False,lk=(key(t,(0,-.35),(3,-.30),(5,-.15)),0)); hidebreath(); INB.data.energy=10.; h=lhead(LB.a,0); u=ease(t/7.5); view(h+mix3((-.98,-.62,.66),(-.52,-.40,.50),u),h+mix3((-.16,-.16,-.06),(-.02,-.02,-.02),u),mix3((28,0,0),(33,0,0),u)[0],3.5,None,t,.003)
def bodyheat(v):
    for o in LB.a.objs+[FC,SHT]: o['body']=1; o['heat']=(.62 if o in(FC,SHT) else 1.0)*v; o.update_tag()
def b5(t,f):
    lordshow(False); bedshow(True); lordbed(t,br=False); hidebreath(); curt(SHUT,.15*math.sin(t*.8),t); g=ease((t-3.2)/5.4)
    for i,c in enumerate(CU): c.o['body']=0; c.o['heat']=.10+.50*g; c.o.update_tag()
    bodyheat(.95); TH.on(); TH.spots([(BX,BY,1.0,1.05,.16*g),(FX,FY,.3,.5,.18),(BX,BY,2.5,.9,.10*g)]); u=ease(t/10.7); view(mix3((2.2,-3.1,2.35),(.65,-2.45,1.65),u),mix3((-1.2,.6,1.15),(-1.9,.95,1.25),u),mix3((20,0,0),(25,0,0),u)[0],9,None,t,.004)
def c1(t,f): fire(t,f,.25); lordshow(False); bedshow(True); curt((1.02,1.02,1.03,1.03,1.)); o_=t>1.95; lordbed(t,blink=(1. if t<1.9 else max(0,1-(t-1.9)/.14)) if t<3.3 else blinkf(t,5),mor={'worry':.7*ease((t-2.2)/.8),'squint':.0},gz=(key(t,(2.3,0),(2.6,-.35),(3.3,-.35),(3.5,.3),(9,.3)),.0),lk=(key(t,(2.4,0),(3.,-.10),(3.6,.10)),0)); hidebreath(); INB.data.energy=5.; h=lhead(LB.a,0); u=ease(t/4.6); view(Vector((h.x-.10,h.y-.42,h.z+mix3((.62,0,0),(.50,0,0),u)[0])),h+Vector((0,.05,-.02)),36,3.2,None,t,.002)
def d1(t,f): coals(t+3,.75); lordshow(False); bedshow(True); lordbed(t,blink=.05,up=.75,lk=(.55,0)); curt((.22,1.0,1.03,1.03,1.),.2,t); KEYL.data.energy=9*(1+.08*math.sin(t*6)); FIL.data.energy=34; h=lhead(LB.a,0); u=ease(t/5.); view(mix3((.15,1.25,1.12),(-.10,1.35,1.10),u) if t<2.5 else mix3((.9,-.55,.72),(1.45,-.25,.62),(t-2.5)/2.6),(h+Vector((.05,0,-.03))) if t<2.5 else Vector((3.0,.75,.30)),mix3((40,0,0),(46,0,0),u)[0] if t<2.5 else 36,3.4,None,t,.003)
def d2(t,f): coals(t+8,.7); lordshow(False); bedshow(True); m=.75*max(0,math.sin(max(0,t-.35)*4.2))*(t<2.3); lordbed(t,blink=.12,up=.95,lk=(.75,.1),mor={'open':m,'squint':.5,'worry':.3}); curt((.22,1.0,1.03,1.03,1.),.4,t); KEYL.data.energy=11*(1+.08*math.sin(t*6)); FIL.data.energy=40; h=lhead(LB.a,0); view(h+Vector((1.30-.1*t,-.50,.12)),h+Vector((.05,0,.02)),58,3.6,None,t,.004)
def e1(t,f): coals(t+12,1.15); lordshow(False); bedshow(True); curt(SHUT,.1,t); lordbed(t,br=False); tomsshow(); moundset(.55); MOE.location=(1.55,-.55,0); MOE.rotation_euler=(0,0,.5); FIL.data.energy=46; tomat(t+5,1.86,-.05,1.95,yaw=.05,pit=.10); u=ease(t/7.8); view(mix3((-.65,-3.3,1.65),(.15,-3.05,1.35),u),mix3((.15,.85,1.0),(1.1,.55,.80),u),mix3((20,0,0),(24,0,0),u)[0],6,None,t,.006)
def e2(t,f): coals(t+20,1.4); lordshow(False); tomsshow(); moundset(.55); MOE.location=(1.55,-.55,0); curt(SHUT); FIL.data.energy=30; h=tomat(t+30,1.86,-.05,1.95,yaw=key(t,(0,.0),(2.,.0),(3.2,-.35)),pit=key(t,(0,.14),(1.6,.14),(2.4,-.10)),sh=.4); view(h+mix3((.86,-.68,-.04),(.80,-.70,-.03),t/4.),h+Vector((0,0,-.05)),48,4,None,t,.003)
def e3(t,f): coals(t+26,1.2); lordshow(False); tomsshow(); moundset(.12); MOE.location=(*CXY,0); MOE.rotation_euler=(0,0,0); curt(SHUT); FIL.data.energy=42; h=tomat(t+40,2.80,-2.25,-.75+2*pi,yaw=key(t,(0,.0),(3.8,.0),(5,.45)),pit=.05,sh=.2); u=ease((t-.35)/2.2); w=ease((t-3.6)/2.4); view(mix3((.55,.15,1.55),(.75,-.35,1.35),u).lerp(Vector((1.05,-.75,.95)),w),mix3((-.15,3.3,2.0),(2.75,-2.2,.50),u).lerp(Vector((2.75,-1.75,.48)),w),mix3((26,0,0),(27,0,0),u)[0],4.5,None,t,.005)
def e4(t,f):
    coals(t+33,1.3); lordshow(False); curt(SHUT); MOE.location=(*CXY,0); MOE.rotation_euler=(0,0,0); moundset(.08+.92*ease((t-.3)/3.0)); FIL.data.energy=60
    for b,o in enumerate(FSO):
        t0=.10+b*.115; a=(t-t0)/.50; o.hide_render=not(0<a<1); r=random.Random(b); x,y=CXY[0]+r.uniform(-.34,.34),CXY[1]+r.uniform(-.6,.6); o.location=(x-.30*(1-a),y+.10*(1-a),1.05-1.0*a*a-.02); o.rotation_euler=(.6*a,.4*a*(b%3-1),r.uniform(0,6)+a)
    view(mix3((1.25,-.55,.62),(1.35,-.75,.48),t/3.8),(2.66,-2.0,.20),30,4,None,t,.004)
def corner(t,k=1.): coals(t+40,1.5*k); lordshow(False); curt(SHUT); moundset(1.); MOE.location=(*CXY,0); MOE.rotation_euler=(0,0,0); FIL.data.energy=105; tomlshow(True)
def tface(): return lhead(TB.a,0)
def e5(t,f): corner(t); tombed(t,key(t,(0,-.10),(.5,-.10),(1.7,.036)),blink=blinkf(t,8) if t<1.9 else .3,gz=(0,.1)); h=tface(); view(h+mix3((-.72,.62,.62),(-.62,.55,.50),t/2.3),h+Vector((0,.10,-.03)),34,3.4,None,t,.003)
def dogat(t,q,lift=0,yaw=0,pit=0,shut=.70): DOG.show(True); w=math.sin(t*13)*.02*(0<q<1); DOG.pose((CXY[0]-.37-.62*(1-q),CXY[1]-.16+.18*(1-q)+w,.075+.02*abs(math.sin(t*13))*(0<q<1)),.45*(1-q)-.08+w,yaw,pit,lift,shut=shut)
def e6(t,f): corner(t+3); q=ease((t-.35)/1.35); tombed(t+4,.036,blink=max(blinkf(t,9),.25) if t<2.6 else .9,lk=(key(t,(.4,0),(1.2,.22),(2.6,.10)),0)); dogat(t,q,key(t,(0,.10),(1.7,.10),(2.7,.0)),key(t,(0,.0),(1.6,.35),(2.8,-.25)),key(t,(0,-.15),(1.8,-.10),(2.8,.12)),key(t,(2.5,0),(3.1,.70))); u=ease(t/3.6); view(mix3((1.05,-.95,.95),(1.35,-1.25,.82),u),(2.45,-2.15,.18),mix3((30,0,0),(36,0,0),u)[0],4,None,t,.003)
def e7(t,f):
    corner(t+8); tombed(t+8,.036,blink=1.); dogat(9,1.,0,-.25,.12); h=tface()
    if t<.95: view((.55,-.15,1.25),(2.75,-2.3,.35),26,5,None,t,.004)
    elif t<1.9: view((1.75,-.62+.05*t,.20),(2.6,-1.05,.10),50,2.4,None,t,.002)
    elif t<2.85: view((1.85,-1.05,.62-.04*t),(2.70,-1.62,.25),46,2.8,None,t,.002)
    else: d=DOG.hd.matrix_world.translation if False else Vector(DOG.root.location)+Vector((-.02,-.36,.13)); view(d+Vector((-.55,-.42+.03*(t-2.85),.16)),d+Vector((0,.04,0)),50,3,None,t,.002)
def e8(t,f): corner(t+14,.95); bedshow(True); lordbed(t,br=False); hidebreath(); FIL.data.energy=120; tombed(t+12,.036,blink=1.); dogat(9,1.,0,-.25,.12); u=ease((t-.2)/5.2); view(mix3((1.6,-.75,1.05),(.95,3.05,3.25),u),mix3((2.5,-2.1,.25),(.30,-.75,.35),u),mix3((28,0,0),(20,0,0),u)[0],7,None,t,.004)
def m3(t,f): fire(t,f,1.); lord(t+60,lk=(key(t,(0,.0),(2,.12)),key(t,(0,-.02),(2.5,.10))),sh=2.0); h=lhead(LORD.a); u=ease(t/3.9); view(h+mix3((1.05,-.70,.10),(.72,-.44,.02),u),h+Vector((.03,0,-.03)),50,4,None,t,.003)
def n1(t,f): corner(t+20,1.1); FIL.data.energy=150; tombed(t+20,.036,blink=1.); dogat(9,1.,key(t,(0,0),(.9,0),(1.5,.10)),key(t,(0,-.2),(.9,-.2),(1.6,-.95)),key(t,(0,.12),(.9,.12),(1.5,-.12)),key(t,(.7,.70),(1.05,0))); u=ease(t/3.9); view(mix3((1.25,-2.72,.62),(1.42,-2.70,.48),u),(2.46,-2.10,.17),mix3((32,0,0),(37,0,0),u)[0],3.6,None,t,.003)
for q in('a5','l2','l4','l5','b1','b2','b3','b4','b5','c1','d1','d2','e1','e2','e3','e4','e5','e6','e7','e8','m3','n1'): ANIM[q]=globals()[q]
