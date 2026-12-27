env('studio_small_03_1k',.75,1.0,*BG); EXPO=-.1; os.environ['TMB']='40'; area((.5,-.9,.9),(0,0,.1),.4,13,(1,.95,.88)); area((-.8,-.6,.4),(0,0,.1),.4,8,(.5,.72,1)); area((.3,.9,.7),(0,0,.1),.4,8,(1,.8,.6))
sm('cwat',(.02,.28,.80),.03,alpha=.46,coat=1.,emit=(.01,.18,.7,.12)); sm('cgl',(.75,.88,.95),.02,alpha=.22,coat=1.); sm('cgle',(.85,.94,1.),.1,alpha=.75,coat=1.); sm('sinkm',(.62,.63,.65),.25,1); TW,TD,TH=.30,.22,.20
p=P_(); p.rbox('cgl',(0,TD,TH/2),(TW,.003,TH),0,1); [p.rbox('cgl',(s*TW/2,TD/2,TH/2),(.003,TD,TH),0,1) for s in(-1,1)]; p.rbox('cgle',(0,TD/2,-.003),(TW+.004,TD,.006),.001,1); [p.tube('cgle',[(s*TW/2,y,0),(s*TW/2,y,TH)],.002,8) for s in(-1,1) for y in(0,TD)]; p.tube('cgle',[(-TW/2,0,TH),(-TW/2,TD,TH),(TW/2,TD,TH),(TW/2,0,TH)],.002,8); ob(p.make('tank'))
CUPH=.105; R0,R1=.030,.038; CUP=empty(); p=P_(); p.lathe('cgl',[(0,CUPH),(R0,CUPH),(R1,0),(R1-.0022,0),(R0-.0022,CUPH-.004),(0,CUPH-.004)],72); p.tube('cgle',[(R1*math.cos(a),R1*math.sin(a),0) for a in np.linspace(0,2*pi,60)],.0016,8,False); p.tube('cgle',[(R0*math.cos(a),R0*math.sin(a),CUPH) for a in np.linspace(0,2*pi,60)],.0014,8,False); ob(p.make('cup'),par=CUP); CY=.055
NXW=220; WV=ob(bpy.data.meshes.new('w')); LV=.145
def water(zc,cupin,t):
    """front-cut body of water with a hollow where the cup holds air"""
    x=np.linspace(-TW/2+.002,TW/2-.002,NXW); top=LV+.0012*np.sin(x*70+t*5)*math.exp(-1.2*max(0,t-10.3))+(.006 if cupin else 0); n=NXW; p=P_(); yb=TD-.003; V=[(float(a),0.0,.001) for a in x]+[(float(a),0.0,float(b)) for a,b in zip(x,top)]+[(float(a),yb,float(b)) for a,b in zip(x,top)]; p.add(V,[(k,k+1,n+k+1,n+k) for k in range(n-1)]+[(n+k,n+k+1,2*n+k+1,2*n+k) for k in range(n-1)],'cwat'); old=WV.data; WV.data=p.make('w'); bpy.data.meshes.remove(old)
s=Sol(['cwat']*2); s.add(P_().rbox('steel',(0,TD/2-.001,LV/2+.002),(TW-.004,TD-.004,LV+.002),0,1)); BODY=s.done(None,.6); AIRC=None
def body(zc,lv=LV):
    """exact water block minus the air pocket in the cup"""
    s=Sol(['cwat']*2); s.add(P_().rbox('steel',(0,TD/2-.001,(lv+.001)/2),(TW-.004,TD-.004,lv-.001),0,1)); 
    if zc is not None:
        rise=.10*max(0,lv-zc); L_=lambda P:P_().lathe('steel',P,56,Matrix.Translation((0,CY,0))); s.sub(L_([(0,zc),(R1+.0005,zc),(R0+.0005,zc+CUPH+.0004),(0,zc+CUPH+.0004)]))
        if rise>.0015: s.add(L_([(0,zc-.0015),(R1-.003,zc-.0015),(R1-.0032-(R1-R0)*rise/CUPH,zc+rise),(0,zc+rise)]))
    global BODY; me=BODY.data; bpy.data.objects.remove(BODY); bpy.data.meshes.remove(me); BODY=s.done(None,.5)
hide([WV]); AD=Dots('airb',.0026,150,2); aq=np.random.default_rng(3).uniform(-1,1,(150,4)); UP=[arrow_(.030,.0040,'ablu') for _ in range(5)]; PA=arrow_(.060,.0085); BUB=Dots('airb',.0022,60,2); bq=np.random.default_rng(6).uniform(-1,1,(60,4))
# wooden box, seen from below at an angle
WB=empty(); p=P_(); BWX,BWY,BWH=.115,.070,.040
for j in range(5): p.rbox('tim1' if j%2 else 'tim2',(0,0,BWH-.004-.0056*j*1.0+0) if j<2 else (0,0,BWH-.004-.0056*j),(BWX*(1.) if j<2 else .001,BWY if j<2 else .001,.0054),.0006,1)
for s in(-1,1):
    for j in range(5): p.rbox('tim1' if (j+(s>0))%2 else 'tim2',(s*(BWX/2-.003),0,.0032+.0060*j),(.006,BWY,.0058),.0005,1); p.rbox('tim2' if (j+(s>0))%2 else 'tim1',(0,s*(BWY/2-.003),.0032+.0060*j),(BWX-.012,.006,.0058),.0005,1)
[p.rbox('iron',(0,s*(BWY/2-.002),.0004),(BWX+.001,.006,.0020),.0003,1) for s in(-1,1)]; [p.rbox('iron',(s*(BWX/2-.002),0,.0004),(.006,BWY+.001,.0020),.0003,1) for s in(-1,1)]; ob(p.make('wbox'),par=WB)
def common(zc,t,air=0.,cup=True): hide([CUP],not cup); CUP.location=(0,CY,zc); hide(UP+[PA,WB]); BUB.set(np.full((60,3),-9.)); a=aq; P=np.stack([(R0-.006)*a[:,0]*np.sqrt(1-a[:,1]**2*.5)+.0012*np.sin(t*6+a[:,3]*9),CY+(R0-.006)*a[:,1]*np.sqrt(1-a[:,0]**2*.5),zc+.014+(CUPH-.022)*(a[:,2]*.5+.5)+.0015*np.sin(t*7+a[:,0]*20)],1); P[np.arange(150)>=150*air]=(0,0,-9); AD.set(P)
def b1(t,x,u): k=smooth((t-7.15)/.75); zc=.205; common(zc,t); body(None); CUP.rotation_euler=(pi*(1-k),0,0); CUP.location=(0,CY,zc+CUPH*(1-k)*1.0+.03*math.sin(pi*k)); q=smooth(u); view(orbit((0,.08,.175),.98-.08*q,-.30+.12*q,.16)+hand(t,.6),V3((0,.08,.175)),42)
ANIM['b1']=b1
def zc_(t): return .205-.190*smooth((t-8.25)/1.75)
def b2(t,x,u): zc=zc_(t); CUP.rotation_euler=(0,0,0); common(zc,t); body(zc if zc<LV else None); hide([PA],False); PA.rotation_euler=(pi,0,0); PA.location=(0,CY,zc+CUPH+.078+.004*math.sin(t*7)); PA.scale=(min(1.05,bump(t,8.15,11,8)),)*3; q=smooth(u); view(orbit((0,.07,.135),.92-.06*q,-.18+.10*q,.10)+hand(t,.6),V3((0,.07,.135)),42)
ANIM['b2']=b2
def b3(t,x,u):
    zc=.015; CUP.rotation_euler=(0,0,0); common(zc,t,smooth((t-11.9)/.6)); body(zc,LV+.003); s=smooth((t-12.4)/.3)
    for i,a in enumerate(UP): hide([a],s<.03); a.scale=(max(.02,min(1.1,bump(t,12.45+.07*i,11,8))),)*3; a.location=((i-2)*.0115,CY-.012,zc-.006+.0015*math.sin(t*7+i)-.012)
    q=smooth(u); view(orbit((0,.06,.072),.56-.13*q,-.10+.16*q,.07)+hand(t,.5),V3((0,.055,.070)),42)
ANIM['b3']=b3
def b4(t,x,u):
    k=smooth((t-14.75)/.35); zc=.015+.05*smooth(x/.7); hide([BODY]); [hide([o],False) for o in S.objects if o.name.startswith('tank')]; common(zc,t,0,k<.5); CUP.scale=(1-.9*k,)*3; hide([WB],k<.5); hide([o for o in S.objects if o.name.startswith(('tank','sol'))],True); s=min(1.12,bump(t,14.95,9,7)); WB.scale=(max(.02,s)*1.75,)*3; WB.location=(0,CY,.045); WB.rotation_euler=(-1.05+1.35*smooth((t-15.6)/1.6),0,-.6+.75*smooth((t-14.9)/2.8)); q=smooth(u); view(orbit((0,.055,.075),.64-.06*q,0,-.12)+hand(t,.5),V3((0,.055,.082)),42)
    CUP.location=(0,CY,.03)
ANIM['b4']=b4
