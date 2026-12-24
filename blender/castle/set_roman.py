# a Roman villa in England: warm mosaic, and what is under it
EXPO=1.35; RX,RY=4.2,4.6; q_=random.Random(4); blocks('brk',.34,.085,.012); M['mos']=pbr('mos',rough=.42,noise=.10,nscale=30,bump=.0015,bscale=90,spec=.4); M['fres']=pbr('fres',rough=.75,noise=.16,nscale=1.6,bump=.002,bscale=30); M['marb']=pbr('marb',rough=.4,noise=.18,nscale=1.2,bump=.002,bscale=12,spec=.4)
CR,RE,BK,OC,WH=(.62,.55,.43),(.34,.075,.045),(.035,.033,.036),(.52,.30,.09),(.74,.70,.62)
def pat(x,y):
    """mosaic colour at floor position (m): borders, a braid, a star field"""
    ax,ay=abs(x),abs(y-2.3); dx,dy=3.55-ax,2.10-ay; e=min(dx,dy)
    if e<0: return CR if e>-.30 else (BK if e>-.36 else CR)
    if e<.05 or .44<e<.50: return BK
    if e<.44: # braid
        s=(x if dy<dx else y)*1.0; w=(e-.245)/.17; a=math.sin(s*2*pi/.62)*.62; b=-a; da,db=abs(w-a),abs(w-b)
        if da<.17: return OC
        if db<.17: return RE
        if min(da,db)<.29: return BK
        return CR
    u,v=x/.70,(y-2.3)/.70; cu,cv=round(u),round(v); fu,fv=u-cu,v-cv; r=math.hypot(fu,fv); a=math.atan2(fv,fu)
    if r<.10: return OC
    if r<.36*(.62+.38*math.cos(4*a)**2) : return RE if (cu+cv)%2 else (.10,.15,.20)
    if .43<r<.475: return BK
    if abs(fu)+abs(fv)>.84: return OC
    return WH if r<.43 else CR
def mosaic():
    s=.040; nx=int(2*RX/s); ny=int(RY/s); V=[];F=[];C=[]
    g=bt('mos')
    for j in range(ny):
        for i in range(nx):
            x=-RX+(i+.5)*s+q_.uniform(-.0016,.0016); y=(j+.5)*s+q_.uniform(-.0016,.0016); h=s*.455; z=q_.uniform(-.0006,.0006); c=pat(x,y); k=q_.uniform(.80,1.16); g.add([Vector((x-h,y-h,z)),Vector((x+h,y-h,z)),Vector((x+h,y+h,z)),Vector((x-h,y+h,z))],[(0,1,2,3)],tuple(v*k for v in c))
mosaic(); box('stone',(0,RY/2,-.035),(2*RX,RY,.06),(.36,.32,.27)); box('brk',(0,RY/2,-.13),(2*RX,RY,.13),(.44,.22,.13)); box('stone',(0,RY/2,-.225),(2*RX,RY,.06),(.42,.20,.12))
# pillars of brick tiles, ash floor
PZ0,PZ1=-1.10,-.255
for i in range(13):
    for j in range(7):
        x=-RX+.36+i*.625; y=.28+j*.66; n=11
        for k in range(n): w=.22 if 0<k<n-1 else .31; box('stone',(x+q_.uniform(-.006,.006),y+q_.uniform(-.006,.006),PZ0+(k+.5)*(PZ1-PZ0)/n),(w,w,(PZ1-PZ0)/n-.010),jit((.40,.165,.09),.22),rz=q_.uniform(-.03,.03))
box('stone',(0,RY/2,PZ0-.05),(2*RX,RY,.1),(.20,.165,.14)); box('brk',(0,RY+.15,-.6),(2*RX+.6,.3,1.2),(.36,.17,.10)); box('brk',(RX+.15,RY/2,-.6),(.3,RY,1.2),(.36,.17,.10)); 
for s in(-1,1): box('brk',(-RX-.35,1.7+s*1.75,-.6),(.7,2.3,1.2),(.36,.17,.10))
box('brk',(-RX-.35,1.7,-.18),(.7,1.4,.36),(.36,.17,.10)); box('stone',(0,-.9,-1.55),(14,1.7,1.),(.07,.055,.045)); box('stone',(0,-6,-1.35),(16,9,.2),(.05,.042,.036))
# walls, painted; columns; a window on the snow
WR=(.34,.050,.030)
def pwall(c,s,ax): pass
box('fres',(0,RY+.15,1.7),(2*RX+.6,.3,3.4),WR); box('fres',(RX+.15,RY/2,1.7),(.3,RY,3.4),WR); box('fres',(-RX-.15,RY/2,1.7),(.3,RY,3.4),WR)
box('fres',(0,RY-.012,.36),(2*RX,.03,.72),(.045,.040,.042)); [box('fres',(s*(RX-.012),RY/2,.36),(.03,RY,.72),(.045,.040,.042)) for s in(-1,1)]; [box('fres',(0,RY-.02,z),(2*RX,.04,h),c) for z,h,c in((.73,.035,WH),(2.62,.05,OC),(2.72,.02,WH),(3.1,.55,(.60,.55,.45)))]; [box('fres',(s*(RX-.02),RY/2,z),(.04,RY,h),c) for s in(-1,1) for z,h,c in((.73,.035,WH),(2.62,.05,OC),(3.1,.55,(.60,.55,.45)))]
for i in range(6):
    x=-RX+.72+i*1.38
    if abs(x)<.9: continue
    for a,b,w,h in((x-.46,1.62,.018,1.5),(x+.46,1.62,.018,1.5),(x,.87,.92,.018),(x,2.37,.92,.018)): box('fres',(a,RY-.018,b),(w,.02,h),OC)
for s in(-1,1): [cyl('marb',(s*1.05,RY-.42,0),(s*1.05,RY-.42,3.2),.17,(.66,.62,.54),r2=.145,seg=28),box('marb',(s*1.05,RY-.42,.06),(.48,.48,.12),(.66,.62,.54)),cyl('marb',(s*1.05,RY-.42,.12),(s*1.05,RY-.42,.22),.23,(.66,.62,.54),seg=28),cyl('marb',(s*1.05,RY-.42,3.0),(s*1.05,RY-.42,3.2),.15,(.66,.62,.54),r2=.27,seg=28)]
box('win_' if 'win_' in M else 'iron',(0,RY-.03,1.75),(1.35,.02,1.35),(.02,.035,.07)); [box('wood',(x,RY-.05,1.75),(.05,.05,1.4),(.12,.075,.045)) for x in(-.68,-.23,.23,.68)]; [box('wood',(0,RY-.05,z),(1.4,.05,.05),(.12,.075,.045)) for z in(1.07,1.52,1.97,2.43)]; box('snk' if 'snk' in M else 'marb',(0,RY-.10,1.08),(1.5,.22,.06),(.66,.62,.54))
for i in range(7): box('beam',(-RX+.6+i*1.2,RY/2,3.42),(.16,RY,.2),(.10,.065,.04))
box('fres',(0,RY/2,3.55),(2*RX+.6,RY,.08),(.50,.45,.36))
# couch, table, lamps
box('wood',(2.55,RY-1.0,.42),(1.9,.8,.10),(.17,.095,.05)); [cyl('brass',(2.55+a,RY-1.0+b,0),(2.55+a,RY-1.0+b,.40),.035,(.45,.30,.11),r2=.055,seg=14) for a in(-.85,.85) for b in(-.3,.3)]; ball('cloth',(2.55,RY-1.0,.52),.5,(.40,.10,.05),s=(1.85,.78,.22),u=26,v=14); ball('cloth',(3.3,RY-1.0,.68),.22,(.55,.34,.12),s=(.8,1.3,.6),u=18,v=10); cyl('marb',(1.05,2.9,0),(1.05,2.9,.52),.05,(.5,.45,.38),seg=14) if False else None
LMPS=[(-2.9,RY-.7),(3.75,1.1)]
for x,y in LMPS: cyl('brass',(x,y,0),(x,y,1.35),.022,(.45,.30,.11),seg=12); cyl('brass',(x,y,1.35),(x,y,1.40),.12,(.45,.30,.11),seg=22); ball('brass',(x,y,1.44),.08,(.45,.30,.11),s=(1.2,.8,.5)); cyl('globe',(x-.08,y-.02,1.46),(x-.08,y-.02,1.53),.012,(1,1,1),r2=.002); cyl('globe',(x+.08,y-.02,1.46),(x+.08,y-.02,1.53),.012,(1,1,1),r2=.002)
flush(); LP_=[light('POINT',(x,y-.06,1.62),(0,0,0),34,(1,.62,.30),.07,'olamp') for x,y in LMPS]
# the furnace, far left
def lg():
    for q in((.2,1.0,.16,.06,.02,21),(1.0,.9,.20,.055,-.04,22),(2.2,.9,.32,.055,.05,23)): log(*q)
    for i in range(260): a=q_.uniform(0,6.28);r=.42*q_.random()**.6; box('ember',(r*math.cos(a),r*math.sin(a),.05+q_.uniform(0,.04)),(q_.uniform(.012,.034),)*3,(1,1,1),rot=Euler((q_.random()*3,q_.random()*3,q_.random()*3)).to_matrix())
g=group(lg); g.location=(-RX-.25,1.55,PZ0); FF=Fire((-RX-.25,1.55,PZ0-.02),.80,e=120,name='RF'); HOTV=Vol((0,RY/2-.1,-.66),(2*RX,RY-.3,.78),'hotair',5.,5.,glow=(1,.20,.03),scale=1.4); HLT=[light('POINT',(x,.9,-.62),(0,0,0),0,(1,.36,.09),.25,'h%d'%i) for i,x in enumerate((-2.9,-1.0,.9,2.9))]
light('AREA',(0,-3.4,3.2),(0,2,.8),70,(1,.80,.60),2.2); light('AREA',(0,-3.,.4),(0,1,-.6),16,(.5,.6,1),2.5); sky((.010,.010,.014),(.006,.006,.010),.7); RIMW=light('AREA',(0,RY-.25,1.8),(0,0,0),30,(.45,.62,1),1.2)
KID=Person('kid0',2,None,None,None,tunic=(.50,.44,.32)); 
KID.a.parts['male_casualsuit03'][0].data.materials[0]=woolmat((.50,.44,.32))
def boy(t):
    a=KID.a; g=lambda s:walk(a,'07_01',s,1.35,2.0,0,-pi/2,t0=.3,speed=.72,lk=(-.10,.10),seed=6); warm(a,g,t); KID.sync()
def heatf(t,k): 
    FF.frame(3+int(t*24)%146,1.1); [setattr(l.data,'energy',9*max(0,min(1,k*4-i))*(1+.12*math.sin(t*7+i*2))) for i,l in enumerate(HLT)]; HOTV.set(t,.16*min(1,k),0); HOTV.loc.default_value=(-t*.9,0,-t*.1); HOTV.o.hide_render=k<.01; [setattr(l.data,'energy',34*(1+.06*math.sin(t*9+i))) for i,l in enumerate(LP_)]
def m1(t,f):
    boy(t); heatf(t,0); a=KID.a; fx=a.Pw[a.I['Hips']][0]; u=ease((t-3.0)/4.2); view(mix3((fx-.62,.55,.20),(-.4,-5.4,2.3),u),mix3((fx-.10,2.0,.12),(0,2.2,1.05),u),mix3((40,0,0),(25,0,0),u)[0],3.2+4*u,None,t,.004)
def m2(t,f): boy(t+7.2); heatf(t+8,ease(t/2.2)); u=ease((t+.05)/2.6); view(mix3((-.4,-5.4,2.3),(-.9,-3.9,-.05),u),mix3((0,2.2,1.05),(-.45,1.2,-.32),u),mix3((25,0,0),(27,0,0),u)[0],6,None,t,.005)
ANIM['m1']=m1; ANIM['m2']=m2
