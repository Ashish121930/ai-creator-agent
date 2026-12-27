"""an ordinary room, a big window"""
env('spruit_sunrise_1k',.30,1.2,(.16,.26,.50),(.62,.62,.68)); EXPO=.1; os.environ['TMB']='30'; sm('rwal',(.55,.48,.38),.85); sm('rflr',(.32,.18,.09),.5,nor='brush_n' if False else 'brushed_n',ns=3,nst=.3,coat=.15); sm('rwd',(.72,.72,.70),.4,coat=.3); sm('snow9',(.72,.76,.82),.9); sm('b1',(.50,.46,.40),.85); sm('b2',(.36,.40,.45),.85); sm('wind',(.05,.07,.10),.15,coat=1.); sm('rgls',(.80,.92,1.),.02,alpha=.10,coat=1.); sm('shrd',(.70,.90,.96),.05,alpha=.45,coat=1.,emit=(.3,.6,.7,.25)); sm('sofr',(.22,.10,.08),.9,nor='weave_n',ns=9,nst=.4); sm('rug9',(.18,.08,.16),.95,nor='carpet_n',ns=4,nst=.6); em('lpp',(1,.80,.52),6.); sm('curr',(.40,.46,.30),.9); sm('tbl9',(.30,.17,.09),.45,coat=.3)
WW,WH,WZ=2.6,1.75,1.45; p=P_(); p.rbox('rflr',(0,0,-.05),(9,7,.1),0,1); p.rbox('rug9',(.2,.2,.006),(3.2,2.0,.014),.005,1)
for a,b,c,d in((-4.5,-WW/2,0,2.8),(WW/2,4.5,0,2.8),(-WW/2,WW/2,0,WZ-WH/2),(-WW/2,WW/2,WZ+WH/2,2.8)): p.rbox('rwal',((a+b)/2,2.5,(c+d)/2),(b-a,.16,d-c),0,1)
p.rbox('rwal',(4.45,-.5,1.4),(.1,6,2.8),0,1); p.rbox('rwal',(-4.45,.6,1.4),(.1,3.9,2.8),0,1); p.rbox('rwd',(0,.6,2.86),(9,3.9,.1),0,1); [p.rbox('rwd',(x,2.44,WZ),(.08,.10,WH),.01,1) for x in(-WW/2,0,WW/2)]; [p.rbox('rwd',(0,2.44,WZ+s*WH/2),(WW+.1,.12,.08),.01,1) for s in(-1,1)]; p.rbox('rwd',(0,2.34,WZ-WH/2-.05),(WW+.3,.30,.05),.01,2); [p.cushion('curr',(s*(WW/2+.28),2.32,1.42),(.46,.14,2.4),.05,None,.03,12) for s in(-1,1)]; p.cushion('sofr',(3.2,.6,.34),(.95,2.1,.32),.10,None,.02,12); p.cushion('sofr',(3.65,.6,.72),(.24,2.1,.70),.10,None,.03,12); p.rbox('tbl9',(-2.6,1.3,.62),(.6,1.4,.05),.012,2); [p.rbox('tbl9',(-2.6+dx,1.3+dy,.31),(.05,.05,.60),.008,1) for dx in(-.24,.24) for dy in(-.62,.62)]; p.lathe('lpp',[(.09,0),(.15,0),(.11,.22),(.08,.22)],28,Matrix.Translation((-2.6,1.7,.95))); p.tube('spst',[(-2.6,1.7,.64),(-2.6,1.7,.98)],.012,8); ob(p.make('room')); p=P_(); p.rbox('snow9',(0,60,-14),(400,110,.2),0,1); r=random.Random(3)
for i in range(16): x=-75+10*i+r.uniform(-2,2); y=r.uniform(38,80); h=r.uniform(12,24); p.rbox(('b1','b2')[i%2],(x,y,-14+h/2),(9,8,h),0,1); p.rbox('snow9',(x,y,-14+h+.2),(9.4,8.4,.5),0,1); [p.rbox('wind',(x-3+2*k,y-4.03,-12+2.4*f),(1.,.05,1.2),0,1) for k in range(4) for f in range(int(h/2.4)-1)]
ob(p.make('out')); fogify(['b1','b2','snow9'],40,170,(.66,.66,.72),.8); GL=ob(P_().rbox('rgls',(0,2.45,WZ),(WW-.05,.012,WH-.05),0,1).make('gl')); WL=area((0,2.9,1.7),(0,0,.9),2.2,60,(.80,.90,1.)); area((-1.8,-2.8,2.3),(0,.8,1),1.4,48,(1,.86,.68)); point((-2.6,1.5,1.05),14,(1,.78,.48),.1); M=Pax('teen'); M2=Pax('aff'); SHN=170; g=np.random.default_rng(7); from scipy.spatial import Voronoi
SHD=[]; pt=np.stack([g.uniform(-WW/2,WW/2,SHN),g.uniform(WZ-WH/2,WZ+WH/2,SHN)],1); mir=np.concatenate([pt,np.stack([-WW-pt[:,0],pt[:,1]],1),np.stack([WW-pt[:,0],pt[:,1]],1),np.stack([pt[:,0],2*(WZ-WH/2)-pt[:,1]],1),np.stack([pt[:,0],2*(WZ+WH/2)-pt[:,1]],1)]); vo=Voronoi(mir)
for i in range(SHN): R=vo.regions[vo.point_region[i]]; q=vo.vertices[R]-pt[i]; q*=.985; n=len(q); p=P_(); p.add([(a,y,b) for y in(-.003,.003) for a,b in q],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(k,n+k,n+(k+1)%n,(k+1)%n) for k in range(n)],'shrd',False); SHD.append(ob(p.make('sh')))
SV=np.stack([.35*pt[:,0]+g.normal(0,.6,SHN),-(3.2+1.8*g.random(SHN)),.5+g.normal(0,.7,SHN)],1); SR=g.uniform(-1,1,(SHN,3))
def glass(y):
    hide([GL],y>=0); hide(SHD,y<0)
    if y<0: return
    for i,o in enumerate(SHD):
        T=y; P=np.array([pt[i,0],2.45,pt[i,1]])+SV[i]*T+np.array([0,0,-4.9*T*T]); 
        if P[2]<.02: tz=(SV[i,2]+math.sqrt(SV[i,2]**2+19.6*(pt[i,1]-.02)))/9.8; P=np.array([pt[i,0],2.45,0])+SV[i]*tz*np.array([1,1,0])+np.array([0,0,.012])+SV[i]*np.array([.12,.12,0])*(1-math.exp(-4*(T-tz))); o.rotation_euler=(pi/2,0,i)
        else: o.rotation_euler=(SR[i,0]*7*T,SR[i,1]*7*T,SR[i,2]*7*T)
        o.location=P
def people(v1=True,v2=True): hide(M.a.objs,not v1); hide(M2.a.objs,not v2)
def step(P,t,x,y,rz,s,**k): f=math.sin(s*2*pi); c=math.cos(s*2*pi); act(P.a,t,(x,y,0),rz,feet=((.10,.20*f),(-.10,-.20*f)),lift=(.05*max(0,-c),.05*max(0,c)),lean=.05,**k)
def l2(t,x,u):
    hide([XX]); people(); glass(-1); WL.data.energy=60+900*math.exp(-((t-302.25)/.35)**2); k=smooth((t-303.6)/2.6); s=(t-303.6)*.95*(0<k<1); d=1 if k<.98 else 0; step(M,t,.95-.55*k,-.9+2.45*k,pi+.18*(1-k),s*d,seed=3,lk=(0,-.05),mor={'open':.2}); step(M2,t+1,-1.1+.55*k,-.4+1.9*k,pi-.25*(1-k),s*d+.4*d,seed=5,lk=(0,-.05)); q=smooth(u); cu((2.3-1.1*q,-3.6+.7*q,1.72),(.1,1.6,1.25),29,t,3)
ANIM['l2']=l2
def l4(t,x,u):
    hide([XX]); y=t-312.75; ys=y if y<.10 else .10+(y-.10)*.30; glass(-1 if y<0 else ys); WL.data.energy=60; people(); b=smooth(max(0,y)/.35); act(M.a,t,(.40+.1*b,1.55-.35*b,0),pi,L=np.array([.24+.1*b,1.76-.35*b,1.26]) if b>.05 else None,R=np.array([.56+.1*b,1.76-.35*b,1.28]) if b>.05 else None,lean=.0+.35*b,crouch=.02+.25*b,twist_=.4*b,lk=(.3*b,.3*b),seed=3,feet=((.12,-.05),(-.12,.10)),mor={'squint':b}); act(M2.a,t,(-.55-.1*b,1.50-.4*b,0),pi,L=np.array([-.70-.1*b,1.74-.4*b,1.28]) if b>.05 else None,R=np.array([-.40-.1*b,1.74-.4*b,1.30]) if b>.05 else None,lean=.35*b,crouch=.02+.25*b,twist_=-.4*b,lk=(-.3*b,.3*b),seed=5,feet=((.12,-.05),(-.12,.10)),mor={'squint':b}); q=smooth(u); cu((2.7-.4*q,-2.9+.3*q,1.55),(.1,1.5,1.15),28,t,3+40*math.exp(-6*max(0,y))*(y>0))
ANIM['l4']=l4
XX=cross(.42); 
def l5(t,x,u):
    glass(-1); fl=math.exp(-((t-319.9)/.35)**2); WL.data.energy=60+1100*fl; people(True,False); k=smooth((t-324.4)/1.2); lw=smooth((t-325.7)/.5); s=(t-324.4)*1.1*(0<k<1); X=.2+1.95*k; Y=.35-.55*k
    if lw<.02: step(M,t,X,Y,pi if k<.02 else pi/2*.9+(pi/2*1.1)*(1-k)**3,s,seed=3,lk=(.0,-.05))
    else: act(M.a,t,(X+.1,Y,0),pi/2*.9,L=np.array([X+.22,Y+.20,.62+1.0*(1-lw)]),R=np.array([X+.22,Y-.18,.62+1.0*(1-lw)]),lean=.05+.75*lw,crouch=.62*lw,feet=((.14,-.12),(-.14,.12)),lk=(0,.45*lw),seed=3)
    c=max(0,min(1.1,bump(t,323.35,11,8)))*(1-smooth((t-324.6)/.3)); hide([XX],c<.02); XX.location=(.0,2.2,1.5); XX.scale=(max(.01,c),)*3; q=smooth(u); cu((-.9-.3*q,-3.6,1.55),(.55+.25*q,1.1,1.05),28,t,3)
ANIM['l5']=l5
