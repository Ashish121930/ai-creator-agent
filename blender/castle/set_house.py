# an ordinary American house on a winter night, opened like the castle
EXPO=1.42; SN=(.64,.73,.84); M['snk']=pbr('snk',rough=.8,noise=.10,nscale=.8,bump=.05,bscale=2.6,spec=.25); M['wallp']=pbr('wallp',rough=.9,noise=.06,nscale=2,bump=.001,bscale=80,spec=.15); M['fab']=pbr('fab',rough=.95,noise=.15,nscale=8,bump=.003,bscale=190,spec=.1); M['clap']=pbr('clap',rough=.7,noise=.08,nscale=1,bump=.002,bscale=20); M['shiny']=pbr('shiny',rough=.22,noise=.05,spec=.6); q_=random.Random(2)
HWd,HD=6.4,5.2; F1,F2=.45,3.25; CH=2.52; X0,X1_,X2=-HWd,-1.25,1.55; WCOLS=dict(kit=(.62,.60,.52),hall=(.60,.52,.42),liv=(.42,.50,.50),gue=(.50,.56,.62),bath=(.62,.66,.64),bed=(.36,.42,.52)); FLR=(.30,.19,.11)
RM=dict(kit=(X0,X1_,F1),hall=(X1_,X2,F1),liv=(X2,HWd,F1),gue=(X0,X1_,F2),bath=(X1_,X2,F2),bed=(X2,HWd,F2))
for k,(a,b,z) in RM.items():
    c=WCOLS[k]; m=(a+b)/2; w=b-a; box('wallp',(m,HD-.06,z+CH/2),(w,.12,CH),c); [box('wallp',(x,HD/2,z+CH/2),(.10,HD,CH),c) for x in(a+.05,b-.05)]; box('wallp',(m,HD/2,z+CH+.02),(w,HD,.06),(.72,.70,.66)); box('wood' if k not in('kit','bath') else 'shiny',(m,HD/2,z-.02),(w,HD,.05),FLR if k not in('kit','bath') else (.50,.48,.44)); box('wallp',(m,HD-.13,z+.07),(w,.03,.14),(.78,.76,.72))
for x in(X0-.09,HWd+.09): box('clap',(x,HD/2,3.05),(.20,HD+.1,5.6),(.40,.44,.48))
for z in(F1-.16,F2-.14,F2+CH+.12): box('clap',(0,HD/2,z),(2*HWd+.38,HD+.1,.24),(.70,.70,.68))
for x in(X1_,X2): box('clap',(x,.0,3.05),(.14,.05,5.4),(.70,.70,.68))
box('stone',(0,HD/2,.10),(2*HWd+.5,HD+.2,.5),(.25,.24,.23))
RZ=F2+CH+.24; RH=2.5
for s in(-1,1): bt('snk').add([Vector(v) for v in((s*(HWd+.75),-.5,RZ-.12),(0,-.5,RZ+RH),(0,HD+.5,RZ+RH),(s*(HWd+.75),HD+.5,RZ-.12),(s*(HWd+.75),-.5,RZ-.34),(0,-.5,RZ+RH-.24))],[(0,1,2,3) if s<0 else (3,2,1,0),(0,4,5,1)],SN)
bt('clap').add([Vector(v) for v in((-HWd,-.02,RZ-.1),(HWd,-.02,RZ-.1),(0,-.02,RZ+RH-.3))],[(0,1,2)],(.44,.48,.52)); box('win',(0,-.05,RZ+.85),(.01,.01,.01),(1,1,1)); cyl('shiny',(0,-.05,RZ+.9),(0,-.02,RZ+.9),.42,(.05,.06,.08),seg=28)
box('stone',(4.3,HD*.6,RZ+2.1),(.9,.8,2.6),(.30,.17,.13)); box('snk',(4.3,HD*.6,RZ+3.45),(1.,.9,.12),SN)
def win(x,z,w=1.0,h=1.25,y=HD-.13): box('shiny',(x,y,z),(w,.02,h),(.012,.02,.045)); [box('wallp',(x+s*w/2,y-.02,z),(.07,.05,h+.12),(.8,.78,.74)) for s in(-1,1)]; [box('wallp',(x,y-.02,z+s*h/2),(w+.12,.05,.07),(.8,.78,.74)) for s in(-1,1)]; box('wallp',(x,y-.02,z),(w,.03,.035),(.8,.78,.74))
# kitchen
k0=F1; CB=(.66,.67,.64)
for i in range(5): x=X0+.55+i*.92; (i!=2) and box('shiny',(x,HD-.42,k0+.45),(.90,.60,.88),CB); (i!=2) and box('brass',(x+.32,HD-.74,k0+.62),(.02,.02,.16),(.4,.3,.12)); (i not in(2,3)) and box('shiny',(x,HD-.30,k0+1.95),(.90,.36,.80),CB)
box('shiny',(X0+2.4,HD-.42,k0+.46),(.90,.62,.90),(.10,.10,.11)); box('shiny',(X0+2.4,HD-.75,k0+.42),(.70,.02,.42),(.02,.02,.025)); box('shiny',(X0+2.4,HD-.40,k0+.93),(4.6,.66,.05),(.16,.15,.15)); box('shiny',(X0+2.4,HD-.28,k0+1.75),(.90,.42,.30),(.30,.30,.31)); win(X0+3.31,k0+1.72,.85,.95); box('shiny',(X1_-.52,HD-.45,k0+.95),(.82,.70,1.90),(.44,.45,.46)); box('shiny',(X1_-.52,HD-.82,k0+1.25),(.80,.02,.02),(.1,.1,.1)); [cyl('brass',(X1_-.82,HD-.84,k0+a),(X1_-.82,HD-.84,k0+b),.014,(.5,.5,.5)) for a,b in((.7,1.15),(1.35,1.7))]
box('wood',(X0+2.35,2.35,k0+.45),(2.2,.85,.88),(.16,.20,.22)); box('shiny',(X0+2.35,2.35,k0+.92),(2.4,1.0,.05),(.62,.60,.56)); [ [cyl('wood',(X0+1.6+i*.75,1.45,k0),(X0+1.6+i*.75,1.45,k0+.62),.025,(.2,.13,.08)),cyl('wood',(X0+1.6+i*.75,1.45,k0+.62),(X0+1.6+i*.75,1.45,k0+.67),.18,(.26,.17,.10),seg=20)] for i in range(3)]; ball('shiny',(X0+2.8,2.35,k0+1.0),.17,(.75,.72,.66),s=(1,1,.45),u=22,v=10); [ball('fab',(X0+2.8+.07*math.cos(a),2.35+.07*math.sin(a),k0+1.08),.048,(.55,.10,.05),u=12,v=8) for a in(0,2.1,4.2)]
# hallway: stairs, a console, a coat
for i in range(12): box('wood',(X1_+.60,HD-.35-i*.27,F1+.10+(11-i)*.215*1.0-.1+.0),(1.0,.29,.05),(.32,.20,.12)); box('wallp',(X1_+.60,HD-.22-i*.27,F1+(11-i)*.215/2),(1.0,.03,(11-i)*.215+.1),(.72,.70,.66))
box('wood',(X2-.35,2.2,F1+.40),(.42,1.2,.06),(.24,.15,.09)); [box('wood',(X2-.35+a,2.2+b,F1+.2),(.05,.05,.4),(.2,.13,.08)) for a in(-.15,.15) for b in(-.5,.5)]; box('fab',(.55,1.7,F1+.012),(.75,3.0,.02),(.32,.07,.05)); ball('fab',(X2-.35,1.9,F1+.60),.16,(.16,.30,.14),u=14,v=9)
# living room
box('fab',(4.0,HD-.75,F1+.30),(2.7,.95,.42),(.20,.26,.30)); box('fab',(4.0,HD-.32,F1+.68),(2.7,.28,.72),(.20,.26,.30)); [box('fab',(4.0+s*1.32,HD-.72,F1+.42),(.26,1.0,.62),(.19,.25,.29)) for s in(-1,1)]; [box('fab',(4.0+s*.9,HD-.52,F1+.68),(.46,.16,.42),(.50,.30,.10),rot=Matrix.Rotation(-.25,3,'X')) for s in(-1,1)]; box('wood',(4.0,2.6,F1+.36),(1.3,.7,.06),(.26,.17,.10)); [box('wood',(4+a,2.6+b,F1+.17),(.05,.05,.34),(.2,.13,.08)) for a in(-.55,.55) for b in(-.28,.28)]; box('fab',(4.,2.5,F1+.012),(3.2,2.3,.02),(.40,.36,.30)); win(4.0,F1+1.75,1.5,1.05); cyl('brass',(6.0,HD-.5,F1),(6.0,HD-.5,F1+1.45),.02,(.4,.3,.12)); cyl('fab',(6.0,HD-.5,F1+1.42),(6.0,HD-.5,F1+1.72),.22,(.8,.72,.55),r2=.15,seg=24)
# guest room: a bed made for nobody
def bedf(x,y,z,c,pil=2,w=1.55): box('wood',(x,y+1.02,z+.62),(w+.12,.08,1.15),(.24,.15,.09)); box('wood',(x,y,z+.20),(w,2.0,.26),(.22,.14,.085)); o=put(grid('hm%d'%int(x*10),'fab',lambda u,v:(u*w*.5,v*1.0,.28*max(0,(1-abs(u)**9)*(1-abs(v)**12))**.3),30,30,(.72,.70,.66)),(x,y,z+.30)); [setattr(put(grid('hp','fab',kit._pl,24,16,(.80,.78,.74)),(x+s*w*.24,y+.72,z+.58),0,sc=1.05),'rotation_euler',(.35,0,0)) for s in((-1,1) if pil==2 else (0,))]
bedf(-3.9,HD-1.25,F2,0); o=put(grid('gq','fab',lambda u,v:(u*.86,v*.70-.28,.61-2.6*max(0,abs(u)-.90)+.004*math.sin(20*u)*math.sin(18*v)),40,30,(.26,.36,.42)),(-3.9,HD-1.25,F2)); win(-5.45,F2+1.5,.9,1.15); box('wood',(-2.55,HD-.45,F2+.30),(.5,.45,.6),(.24,.15,.09)); cyl('fab',(-2.55,HD-.45,F2+.78),(-2.55,HD-.45,F2+1.0),.17,(.8,.72,.55),r2=.12,seg=22); cyl('brass',(-2.55,HD-.45,F2+.6),(-2.55,HD-.45,F2+.8),.02,(.4,.3,.12)); box('fab',(-5.6,3.0,F2+.32),(.65,.42,.62),(.10,.18,.26)); box('fab',(-5.6,2.4,F2+.22),(.6,.5,.44),(.42,.31,.20)); box('fab',(-3.9,2.1,F2+.012),(2.2,1.2,.02),(.44,.40,.34))
# upstairs hall/bath
box('shiny',(.15,HD-.55,F2+.30),(1.9,.85,.58),(.78,.78,.76)); win(.15,F2+1.65,.7,.8)
# bedroom with a sleeper
BXh,BYh=3.95,HD-1.25; bedf(BXh,BYh,F2,1); win(5.6,F2+1.5,.9,1.15); [ [box('wood',(BXh+s*1.12,HD-.42,F2+.28),(.48,.42,.56),(.24,.15,.09))] for s in(-1,1)]; cyl('brass',(BXh+1.12,HD-.42,F2+.56),(BXh+1.12,HD-.42,F2+.76),.02,(.4,.3,.12)); cyl('fab',(BXh+1.12,HD-.42,F2+.74),(BXh+1.12,HD-.42,F2+.96),.16,(.8,.72,.55),r2=.11,seg=22); box('fab',(BXh,2.0,F2+.012),(2.4,1.2,.02),(.40,.36,.30)); box('wood',(2.0,2.0,F2+.42),(.5,1.2,.84),(.24,.15,.09))
flush(); ms,hd=bedmeshes('man1',1); SL=[]
for me,sm in ms:
    me=me.copy(); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); co[:,2]=flat(co); me.vertices.foreach_set('co',co.ravel()); o=put(me,(BXh+.05,BYh-.12,F2+.50),0); SL.append(o)
Vb=np.concatenate([np.array([v.co[:] for v in me.vertices]) for me,sm in ms if sm]).astype(np.float32); Vb[:,2]=flat(Vb); Vb=Vb[Vb[:,1]<float(hd[1])-.17]; gx=np.stack(np.meshgrid(np.linspace(-.72,.62,40),np.linspace(-.9,.55,40)),-1).reshape(-1,2); Vb=np.concatenate([Vb,np.c_[gx,np.full(len(gx),.075)]]); P,n=cover(Vb,-.86,.76,-.93,float(hd[1])-.15,-.18,nx=90,ny=90,th=.045,am=.018,bl=2.6,seed=3); DUV=covermesh(P,n,'fab',(.62,.60,.56),'duv',.04); DUV.location=(BXh+.05,BYh-.12,F2+.50); SL.append(DUV); [o.__setitem__('body',1) for o in SL]
# room lamps
RL={}
for k,(a,b,z) in RM.items():
    M['lp_'+k],e_=emis('lp_'+k,(1,.66,.34),7); m=(a+b)/2; y=2.5 if k!='kit' else 2.35; x=m if k!='kit' else X0+2.35
    if k=='bed': cyl('lp_'+k,(BXh+1.12,HD-.42,F2+.80),(BXh+1.12,HD-.42,F2+.90),.06,(1,1,1)); l=light('POINT',(BXh+1.12,HD-.62,F2+.98),(0,0,0),20,(1,.62,.32),.10,k); f_=None
    else: cyl('lp_'+k,(x,y,z+CH-.10),(x,y,z+CH-.01),.20,(1,1,1),seg=28); l=light('POINT',(x,y,z+CH-.42),(0,0,0),62 if b-a>3 else 40,(1,.66,.36),.18,k)
    RL[k]=(l,e_,l.data.energy)
# thermostat on the hall side of the living wall, seen close
THX,THY,THZ=0.35,HD-.125,F1+1.55
TG=group(lambda:[cyl('shiny',(0,0,0),(0,-.028,0),.062,(.70,.70,.68),seg=48),cyl('shiny',(0,-.026,0),(0,-.034,0),.050,(.012,.014,.018),seg=48),cyl('shiny',(0,-.004,0),(0,.0,0),.082,(.78,.77,.74),seg=48)]); TG.location=(THX,THY,THZ); M['dig'],de=emis('dig',(1,.55,.22),5); M['dig2'],_=emis('dig2',(.25,.55,1),5); DG={}
def txt(s,z,sz,m): 
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=sz; c.align_x='CENTER'; c.align_y='CENTER'; o=bpy.data.objects.new('t'+s,c); S.collection.objects.link(o); o.rotation_euler=(pi/2,0,0); o.location=(THX,THY-.0352,THZ+z); c.materials.append(M[m]); return o
for v in range(62,71): DG[v]=txt(str(v),.002,.046,'dig' if v>66 else 'dig2')
TK=[]
for i in range(41): a=math.radians(225-i*6.75); o=group(lambda:box('dig',(0,0,0),(.0014,.0010,.0065),(1,1,1),rot=Matrix.Rotation(a-pi/2,3,'Y').inverted())); o.location=(THX+.0445*math.cos(a),THY-.0352,THZ+.0445*math.sin(a)); TK.append(o)
# outside
put(grid('yd','snk',lambda u,v:(u*90,(v+1)*70-46,-.12+.10*math.sin(u*31)*math.cos(v*19)+.05*math.sin(u*70+v*33)+(1.2*math.sin(u*9)*max(0,abs(u)-.35))),100,90,SN),(0,0,0))
for x,y,h in((-13,9,9),(-17,2,7),(13,10,10),(18,4,7.5),(9.5,16,11),(-7,17,11),(1,20,12),(24,14,10),(-24,14,10),(-30,6,8),(31,8,9)): fir(x,y,-.2,h,q_)
for x in(-24,25): box('clap',(x,24,2.6),(9,6,5.4),(.16,.18,.21)); bt('snk').add([Vector(v) for v in((x-5,20.7,5.2),(x+5,20.7,5.2),(x,20.7,8.2),(x-5,27.5,5.2),(x+5,27.5,5.2),(x,27.5,8.2))],[(0,2,5,3),(2,1,4,5),(0,1,2)],SN); [box('win',(x+a,20.9,3.6),(.9,.06,1.1),(1,1,1)) for a in(-2.4,2.)]
flush(); light('SUN',(-30,-34,40),(0,0,0),1.05,(.46,.64,1),.03); sky((.018,.030,.058),(.007,.012,.025),1.); SN1=Snow(9000,(-22,-24,0),(22,14,14),(1.1,.2,-1.5),r=(.008,.020),near=3.)
TH=Thermal(4)
def RESET(): TH.off(); SN1.o.hide_render=False
def rooms(t,**k):
    SN1.update(t)
    for n_,(l,e_,e0) in RL.items(): v=k.get(n_,1.); l.data.energy=e0*v; e_.inputs[1].default_value=7*v
def dig(v): 
    [setattr(o,'hide_render',q!=v) for q,o in DG.items()]
    for i,o in enumerate(TK): show(o,i<=(v-55)*2)
def i1(t,f):
    rooms(t,liv=1); dig(70); c=lambda a:key(t,(0,a[0]),(1.1,a[0]),(2.2,a[1]),(3.2,a[1]),(3.8,a[2]),(4.35,a[2]),(5.1,a[3]),(9,a[3])); C=[Vector(v) for v in((0,-15.5,3.9),(-3.7,-4.2,2.15),(.25,-4.0,2.0),(-3.7,-4.6,4.7))]; T_=[Vector(v) for v in((0,2,3.55),(-3.8,3.5,1.75),(.25,3.6,1.7),(-3.9,3.6,4.25))]
    ca=Vector(key(t,*[(a,tuple(C[i])) for a,i in((0,0),(.9,0),(2.1,1),(3.1,1),(3.75,2),(4.3,2),(5.1,3),(9,3))])); tg=Vector(key(t,*[(a,tuple(T_[i])) for a,i in((0,0),(.9,0),(2.1,1),(3.1,1),(3.75,2),(4.3,2),(5.1,3),(9,3))])); view(ca+Vector((.06*t,.05*t,0)),tg,29,7,None,t,.01)
def i2(t,f): rooms(t+8,kit=1-ease((t-.35)/.12),hall=1-ease((t-.75)/.12),liv=1-ease((t-1.1)/.12),gue=1-ease((t-1.45)/.12),bath=1-ease((t-1.75)/.12)); view((0+.1*t,-15.2+.25*t,3.9),(0,2,3.55),29,7,None,t,.01)
def i3(t,f):
    rooms(t+11,kit=0,liv=0,gue=0,bath=0,hall=.16,bed=1); v=70-int(8*ease((t-.7)/1.9)+.02); dig(v); FL.data.energy=1.1
    if t<4.3: u=t/4.3; view((THX-.16+.05*u,THY-.52+.06*u,THZ+.05),(THX,THY-.03,THZ),62,5,None,0,0)
    else: u=(t-4.3)/3.; rooms(t+11,kit=0,liv=0,gue=0,bath=0,hall=0,bed=.55); view((3.3+.1*u,-3.6+.5*u,5.0-.1*u),(3.95,3.9,4.05),31,5,None,t,.006)
def i4(t,f):
    rooms(t+19,**{k:0 for k in RM}); SN1.o.hide_render=True; dig(62); g=ease(t/1.); [o.__setitem__('heat',(.74 if o is DUV else 1.)*(.92+.05*math.sin(t*3))) for o in SL]; TH.on(); TH.spots([(BXh+.05,BYh,F2+.65,.95,.30*g)]); u=ease((t-.2)/4.6); view(mix3((2.6,-6.5,4.9),(0,-16.5,4.1),u),mix3((3.6,3,4.1),(0,2,3.6),u),29,9,None,t,.008)
FL=light('AREA',(THX-.5,THY-1.0,THZ+.6),(THX,THY,THZ),0,(1,.72,.45),.4,'fl')
for q in('i1','i2','i3','i4'): ANIM[q]=globals()[q]
