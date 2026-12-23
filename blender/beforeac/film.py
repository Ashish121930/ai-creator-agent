"""Before AC - 1-minute sample. python film.py --jobs "s1:1,50;s3:1-20" --w 1920 --spp 32 --out out"""
import argparse,os,sys,math,time
ap=argparse.ArgumentParser(); ap.add_argument('--jobs',required=True); ap.add_argument('--w',type=int,default=960); ap.add_argument('--spp',type=int,default=24); ap.add_argument('--out',default='prev'); ap.add_argument('--threads',type=int,default=0); A=ap.parse_args()
#      name: set, start, end (seconds on the voice)
SH=dict(s1=('city',0,8.15),s2=('tene',8.15,15.30),s3=('city',15.30,20.05),s4a=('city',20.05,22.0),s4b=('city',22.0,24.4),s5a=('town',24.4,28.1),s5b=('hall',28.1,33.95),s6=('paper',33.95,38.1),s7a=('park',38.1,40.6),s7b=('park',40.6,45.05),s8a=('city',45.05,48.15),s8b=('city',48.15,50.25),s9=('pier',50.25,53.25),s10a=('city',53.25,55.7),s10b=('city',55.7,60.0))
JOBS=[j.split(':') for j in A.jobs.split(';')]; SET=SH[JOBS[0][0]][0]; assert all(SH[j[0]][0]==SET for j in JOBS)
if SET=='town': os.environ['FOG']='[.62,.56,.46]'; os.environ['FOGD']='[14,170,.75]'
if SET in('tene','hall','paper'): os.environ['FOGD']='[200,900,0]'
if SET=='park': os.environ['FOGD']='[9,70,.72]'; os.environ['FOG']='[.030,.040,.060]'
if SET=='pier': os.environ['FOGD']='[14,260,.80]'
from moves import *
import kit
EXPO=1.65; SETUP={}; CAM={}
pi=math.pi
def tower(x,y,q,zb=0):
    """Brooklyn Bridge style tower: three granite piers joined by two pointed arches"""
    c=(.25,.215,.18); W_=26*q; H_=84*q; pw=5.6*q; op=(W_-3*pw)/2; z0=zb
    for k in(-1,0,1):
        px=x+k*(pw+op); box('stone',(px,y,z0+H_*.5),(pw,9*q,H_),c); box('stone',(px,y,z0+H_*.5),(pw*.55,10.4*q,H_*.96),tuple(v*.93 for v in c))
        for h in(.33,.62): box('stone',(px,y,z0+H_*h),(pw*1.12,10.8*q,1.1*q),c)
    ys=z0+H_*.60; top=z0+H_*.955
    for s_ in(-1,1):
        cx=x+s_*(pw+op)/2; n=26
        for k in range(n):
            a=(k+.5)/n; zz=ys+(H_*.27)*a; hw=op/2*math.sqrt(max(0,1-(a**1.0*1.0)**2))*(1-.12*a); w=op/2-hw
            for d in(-1,1): box('stone',(cx+d*(op/2-w/2),y,zz),(w+.05,8.6*q,H_*.27/n+.05),c)
        box('stone',(cx,y,(ys+H_*.27+top)/2),(op+.1,8.6*q,top-ys-H_*.27+.1),c)
    box('stone',(x,y,z0+H_*.965),(W_+1.6*q,10.6*q,2.2*q),(.27,.235,.195)); box('stone',(x,y,z0+H_*.99),(W_+3*q,11.6*q,1.4*q),(.29,.25,.21)); box('stone',(x,y,z0+30*q),(W_,9.6*q,2.6*q),c)
def stays(x,y,q,zb,zd):
    for s_ in(-1,1):
        for k in range(1,9): cyl('iron',(x,y,zb+80*q),(x+s_*k*6.2*q,y,zd),.07*q,IR,seg=4)
if SET=='city':
    NOPAR.append(-22+9*W); STRIP.append(-22+7*W)
    PH={}
    for i in range(20):
        y=-22+i*W; 
        H,z=building(-27.5,-7.5,y,W-.0,5 if i not in(12,16) else 6,1,True,1.0 if y<70 else .6); PH[i]=(y,z)
        building(7.5,27.5,y+2.1,W,R.choice([5,5,6]),-1,True,.75 if y<60 else .3)
        if i%1==0:
            building(-56,-37,y+1,W,R.choice([5,5,6,4]),-1,False,.35 if y<50 else 0); building(37,56,y+3,W,R.choice([5,6,5]),1,False,.2 if y<50 else 0)
    # far city
    for i in range(420):
        x=R.uniform(-190,190); y=R.uniform(132,330)
        if abs(x)<9 and y<200: continue
        h=R.uniform(13,21); w=R.uniform(7,13); d=R.uniform(8,16); box('brick',(x,y,h/2),(w,d,h),jit(R.choice(BR),.3))
        for k in range(R.randint(0,3)): box('win',(x+R.uniform(-w/2,w/2)*.8,y-d/2-.03,R.uniform(3,h-2)),(.9,.05,1.5),(1,1,1))
        box('brick',(x+R.uniform(-2,2),y,h+1),(.9,1.6,2.2),jit(BR[2]))
        if R.random()<.16: tank(x,y,h,1.2)
    for sd in(-1,1):
        for i in range(110):
            x=sd*R.uniform(66,190); y=R.uniform(-10,140); h=R.uniform(12,22); box('brick',(x,y,h/2),(R.uniform(8,14),R.uniform(8,16),h),jit(R.choice(BR),.3))
    def steeple(x,y,h,s): box('stone',(x,y,h*.3),(6*s,6*s,h*.6),(.2,.18,.16)); cyl('stone',(x,y,h*.6),(x,y,h),3.6*s,(.12,.13,.13),r2=.05,seg=8,smooth=False)
    steeple(-46,185,38,.62); steeple(84,215,42,.65)
    # Brooklyn Bridge far off
    btower=lambda x,y:tower(x,y,1.)
    for bx in(-60,95): btower(bx,372)
    for z0 in(-1,1):
        for k in range(40):
            a=k/40;b=(k+1)/40; f=lambda t:(-60+155*t,372+z0*4,84-50*(1-(2*t-1)**2)); cyl('iron',f(a),f(b),.32,IR,seg=5)
            if k%2: q=f(a); cyl('iron',q,(q[0],q[1],31),.08,IR,seg=4)
    for bx in(-60,95): stays(bx,368,1.,0,31)
    box('iron',(17,372,30),(420,9,1.6),(.05,.05,.05)); [cyl('iron',(-180+k*7,367.4,31+(k%2)*3.2),(-173+k*7,367.4,31+((k+1)%2)*3.2),.14,IR,seg=4) for k in range(56)]; box('iron',(17,367.4,34.2),(400,.3,.3),IR); [ball('globe',(-150+k*16,367,36.5),.5,(1,1,1),u=8,v=6) for k in range(21)]
    # street
    box('ground',(0,150,-.1),(700,700,.2),(.030,.029,.032))
    for sd in(-1,1): box('stone',(sd*6.0,60,.10),(3.0,230,.2),(.20,.19,.18))
    RR=random.Random(5)
    for r_ in range(640):
        for c_ in range(25):
            x=-4.32+c_*.36; y=-32+r_*.27+(.135 if c_%2 else 0); box('stone',(x,y,.0+RR.uniform(-.006,.006)),(.335,.25,.06),jit((.085,.083,.090),.22))
    for i in range(-1,8):
        lamp(-4.9,2+i*15); lamp(4.9,9+i*15)
    wagon(-3.4,20,.03); wagon(3.3,42,3.1); wagon(-3.3,63,0)
    hy,hz=PH[6]
    LANTL=[]
    def lt(*a): lantern(*a); LANTL.append((LAMPS[-1],a))
    lt(-12.24,hy+4.86,hz,8)
    FAN=Actor('fan',1); mkfan(FAN); box('wood',(-9.6,hy+2.75,hz+.21),(.46,.36,.42),(.26,.17,.10),-1.15); fanL=[]
    flush()
    for (x,y,z) in LANT:
        if abs(y-hy-3.8)<4 and x<0: continue
        near=x<0 and x>-30; lt(x,y,z,26 if near else 34)
    line(-25,-16.5,PH[6][0]+W-1.3,PH[6][1],3); line(-21,-12,PH[8][0]+1.4,PH[8][1],7); line(-25,-14,PH[10][0]+4,PH[10][1],9); line(-24,-17,PH[3][0]+5.4,PH[3][1],12)
    flush(); sky((.050,.066,.105),(.014,.022,.048),1.25)
    moon=light('SUN',(0,0,50),(0,0,0),1.1,(.66,.78,1),.035); moon.rotation_euler=(math.radians(52),0,math.radians(158))
    # family climbing out onto roof 7
    y7,z7=PH[7]; FAM=[]
    WK=[(Actor('father',1),'07_04',-15.25,.05,.15,1.06,'bundle',(.10,.02),2),(Actor('mother',1),'16_15',-16.45,-.22,.35,.93,'quilt',(-.35,.12),5),(Actor('girl',1),'07_01',-14.05,-.30,.4,1.02,None,(.35,-.10),7),(Actor('boy',1),'35_01',-17.45,-.55,.5,1.14,None,(-.2,-.18),9)]; ROLL=spiral(); QU=quilt()
    famL=light('POINT',(-15,y7+2.0,z7+1.9),(0,0,0),30,(1,.52,.2),.12); famL.name='famL'
    # roof edge
    y9,z9=PH[9]; bx,by=-8.17,y9+3.8
    BR10=[]; e1=sleeper(bx,by,z9,0,1,who='man1',blk=0,bm='bl2',bc=(.52,.47,.40),sub=1,breathe=BR10); n0=len(bpy.data.objects)
    e2=[put(grid('mattress','tick',_mt if '_mt' in globals() else kit._mt,28,44,(.62,.57,.48)),(bx,by,z9)),put(grid('pillow','pil',kit._pl,22,16,(.66,.62,.54)),(bx+.10,by+.68,z9+.125),.25)]
    eb=put(amesh('B_edge2','bl2',True),(bx,by,z9),0,(.52,.47,.40)); e2.append(eb); eV=[np.load(f'{HERE}/assets/B_edge{k}.npz')['v'] for k in(0,1,2)]
    lt(bx-1.15,by+.5,z9,17); edgeL=LAMPS[-1]
    kid2=sleeper(bx-2.0,by-.2,z9,.05,.7,who='kid1',bm='bl1')
    stL=light('AREA',(0,by+4,7),(0,by+4,0),230,(1,.62,.34),6); feL=light('AREA',(1.5,PH[7][0]-3,14.5),(-7.5,PH[7][0]+4,11),200,(1,.72,.48),2.5)
    fL1=light('AREA',(-13.3,hy+2.5,hz+1.5),(-12.1,hy+4.4,hz+.2),4.5,(1,.60,.32),.5)
    rr=random.Random(3); OFF=[rr.uniform(.45,3.7) for _ in LANTL]
    flames=[o for o in bpy.data.objects if o.name.startswith('flame')]
    # individual flame markers for the lights-out shot
    fm=bpy.data.meshes.new('fm'); 
    flush(); ball('flame',(0,0,0),.24,(1,1,1),u=8,v=6); mk=flush()[0]; mk.hide_render=True; MK=[]
    for (L_,a) in LANTL: o=bpy.data.objects.new('mk',mk.data); o.location=(a[0],a[1],a[2]+.2); S.collection.objects.link(o); MK.append(o)
    KEY=[(0,(-11.75,hy+2.72,hz+1.22),(-12.12,hy+4.22,hz+.26)),(.45,(-11.2,hy-4.2,hz+3.6),(-11.5,hy+5,hz+.0)),(1,(-8.6,hy-19,hz+14.5),(-6.2,PH[14][0],hz-6.0))]
    def cam1(t,u):
        u=.42*u+.58*(u*u*(3-2*u)); f=lambda i:mix3(mix3(KEY[0][i],KEY[1][i],u),mix3(KEY[1][i],KEY[2][i],u),u); c,g=f(1),f(2); view(c,g,34,.95+.3*u,(g-c).length*(1-.35*u),t,.02)
    def cam3(t,u): u=ease(u)*.6+.4*u; view(mix3((9,-2,43),(13,9,47),u),mix3((-9,44,14),(-7,50,14),u),32,8,None,t,.05)
    def cam4a(t,u): view(mix3((1.2,-9,1.15),(.9,-5.6,1.35),u),(-.4,40,9.5),26,2.8,18,t)
    def cam4b(t,u): view(mix3((-3.5,10,25.0),(-2.5,15,26.0),u),(4,372,-6),37,8,90,t,.03)
    def cam8a(t,u): x=-15.1+1.1*t; view((x+1.9+.25*u,y7+.85,z7+1.25),(x-.25,y7+3.8,z7+.95),30,1.1,None,t)
    def cam8b(t,u): view((-3.4,PH[6][0]+2.2,mix3((0,0,9.6),(0,0,13.4),ease(u)).z),(-7.1,PH[7][0]-1.4,mix3((0,0,7.9),(0,0,11.4),ease(u)).z),27,1.2,None,t)
    def cam10a(t,u): view(mix3((bx-1.75,by-2.5,z9+1.55),(bx-1.45,by-2.15,z9+1.40),u),(bx+.12,by+.35,z9+.2),34,.42,None,t)
    def cam10b(t,u):
        v=ease((t-.25)/3.3); view(mix3((bx-1.45,by-2.15,z9+1.40),(bx+1.15,by-1.1,z9+2.5),v),mix3((bx+.12,by+.35,z9+.2),(bx+4.6,by+4.2,1),v**1.5),mix3((34,0,0),(26,0,0),v).x,.45+3*v,2.6+13*v**3,t)
    CAM=dict(s1=cam1,s3=cam3,s4a=cam4a,s4b=cam4b,s8a=cam8a,s8b=cam8b,s10a=cam10a,s10b=cam10b)
    def anim(sh,t,u):
        for o in e1: o.hide_render= sh not in('s10a','s1','s3')
        for o in e2: o.hide_render= sh!='s10b'
        feL.hide_render= sh!='s8b'; famL.hide_render= sh!='s8a'; fL1.hide_render= sh!='s1'; moon.data.energy=.42 if sh=='s3' else 1.1; stL.hide_render= sh!='s10b'
        w8=sh=='s8a'
        for (a,c_,x,dy,t0_,sp,ca,lk,sd) in WK:
            a.show(w8)
            if w8: warm(a,lambda q:walk(a,c_,q,x,y7+3.8+dy,z7,pi/2,t0_,sp,ca,(lk[0]+.12*math.sin(q*1.1+sd),lk[1]),sd),t)
        show(ROLL,w8); QU.hide_render=not w8
        if w8: place(ROLL,WK[0][0].bund,.1); place(QU,WK[1][0].bund,-pi/2+.10)
        f1=sh=='s1'; FAN.show(f1); show(FAN.fan,f1)
        if f1: sit(FAN,t,-9.6,hy+2.7,hz,-1.15,.42,3,True,(.35+.25*math.sin(t*.5),.10)); breath(BR1,t)
        if sh=='s10a': breath(BR10,t,.3)
        famL.location.x=-13.6+1.1*t
        WINe.inputs[1].default_value=1.25
        for m,(L_,a),of in zip(MK,LANTL,OFF):
            m.hide_render= sh!='s3'
            if sh=='s3': k=1-ease((t-of)/.22); L_[0].energy*=8*k; m.scale=(max(k,.001),)*3; m.hide_render=k<.02
        for f in flames: f.hide_render=sh=='s3'
        if sh=='s3': WINe.inputs[1].default_value=1.25*(1-.75*ease(t/4.2))
        if sh=='s10b': 
            k=min(2,.4+t*.75); a=int(min(k,1.999)); fr=k-a; V=eV[a]*(1-fr)+eV[a+1]*fr; eb.data.vertices.foreach_set('co',V.astype(np.float32).ravel()); eb.data.update()
        S.view_settings.exposure=1.65+(.30*ease((u-.4)/.6) if sh=='s1' else .35 if sh in('s4a','s4b','s8b') else .42 if sh=='s3' else 0)
if SET=='tene':
    EXPO=1.15; rw,fh,dp=3.9,2.85,4.0; nf=4; WALL=[(.33,.24,.15),(.24,.28,.22),(.36,.26,.20),(.30,.29,.24),(.38,.20,.14)]
    X0=-1.5*rw
    for f in range(nf+1): box('wood',(0,dp/2,f*fh-.12),(3*rw+.3,dp,.24),(.20,.12,.07)); box('wood',(0,-.01,f*fh-.12),(3*rw+.9,.05,.26),(.12,.075,.045))
    for f in range(nf+1):
        for k in range(34): box('wood',(X0+k*.35+.1,-.045,f*fh-.13),(.09,.04,.17),jit((.24,.15,.085),.3))
    for s in(-1,1): box('brick',(s*(1.5*rw+.28),dp/2,nf*fh/2+.2),(.46,dp+.05,nf*fh+1.1),BR[1])
    box('brick',(0,dp+.2,nf*fh/2+.3),(3*rw+1.0,.4,nf*fh+1.3),BR[1])
    for s in(-1,0,1):
        pass
    lampsT=[]; ACT=[]
    def table(x,y,z,w=1.0,d=.65):
        box('wood',(x,y,z+.74),(w,d,.05),(.26,.15,.08))
        for a in(-1,1):
            for b in(-1,1): box('wood',(x+a*(w/2-.06),y+b*(d/2-.06),z+.36),(.055,.055,.72),(.22,.12,.065))
    def chair(x,y,z,rz=0):
        Q=Matrix.Rotation(rz,3,'Z'); P=lambda a,b,c:Q@Vector((a,b,c))+Vector((x,y,z)); box('wood',P(0,0,.45),(.42,.40,.04),(.24,.13,.07),rz)
        for a in(-1,1):
            box('wood',P(a*.18,-.17,.22),(.04,.04,.44),(.22,.12,.065),rz); box('wood',P(a*.18,.18,.48),(.04,.04,.96),(.22,.12,.065),rz)
        for k in range(3): box('wood',P(0,.18,.62+k*.14),(.36,.025,.06),(.22,.12,.065),rz)
    def klamp(x,y,z,e=34):
        cyl('brass',(x,y,z),(x,y,z+.03),.075,(.55,.40,.16)); cyl('brass',(x,y,z+.03),(x,y,z+.13),.055,(.55,.40,.16),r2=.03,seg=16); cyl('flame',(x,y,z+.16),(x,y,z+.21),.014,(1,1,1),r2=.004); 
        for a in range(10): cyl('glass',(x+.032*math.cos(a*.628),y+.032*math.sin(a*.628),z+.14),(x+.022*math.cos(a*.628),y+.022*math.sin(a*.628),z+.33),.003,(.5,.45,.35),seg=4)
        o=light('POINT',(x,y,z+.25),(0,0,0),e,(1,.50,.17),.05); LAMPS.append((o.data,e,R.uniform(0,99)))
    def stove(x,y,z):
        box('iron',(x,y,z+.45),(.85,.6,.62),(.035,.035,.038)); box('iron',(x,y,z+.79),(.95,.68,.05),(.045,.045,.048))
        for a in(-1,1):
            for b in(-1,1): cyl('iron',(x+a*.34,y+b*.22,z),(x+a*.34,y+b*.22,z+.16),.03,IR)
        box('glow',(x-.12,y-.305,z+.45),(.30,.012,.14),(1,1,1)); 
        for k in range(5): box('iron',(x-.24+k*.06,y-.315,z+.45),(.018,.012,.16),IR)
        box('iron',(x+.24,y-.31,z+.45),(.22,.02,.34),(.05,.05,.054)); cyl('iron',(x+.25,y+.12,z+.8),(x+.25,y+.12,z+fh-.24),.075,(.04,.04,.042),seg=14)
        cyl('steel',(x-.18,y,z+.82),(x-.18,y,z+.98),.12,(.35,.30,.26),r2=.09,seg=18); cyl('steel',(x-.28,y-.02,z+.90),(x-.40,y-.03,z+.99),.022,(.35,.30,.26)); ball('steel',(x-.18,y,z+1.0),.03,(.2,.12,.08))
        o=light('AREA',(x-.12,y-.36,z+.45),(x-.3,y-2,z+.1),16,(1,.22,.04),.3); LAMPS.append((o.data,16,3))
    def bed(x,y,z,who,**k):
        for s in(-1,1):
            for q in(-1,1): cyl('iron',(x+q*.50,y+s*1.0,z),(x+q*.50,y+s*1.0,z+(1.0 if s>0 else .7)),.022,(.05,.05,.05)); ball('brass',(x+q*.50,y+s*1.0,z+(1.02 if s>0 else .72)),.035,(.55,.4,.16))
            for h in(.42,.68) if s<0 else(.55,.78,.98): cyl('iron',(x-.5,y+s*1.0,z+h),(x+.5,y+s*1.0,z+h),.013,(.05,.05,.05))
            for q in range(5): cyl('iron',(x-.33+q*.165,y+s*1.0,z+.42),(x-.33+q*.165,y+s*1.0,z+(.68 if s<0 else .98)),.009,(.05,.05,.05),seg=5)
        for q in(-1,1): box('iron',(x+q*.48,y,z+.36),(.04,2.0,.05),(.05,.05,.05))
        box('wood',(x,y,z+.37),(.94,1.96,.03),WD); sleeper(x,y,z+.385,0,1,who=who,**k)
    for f in range(nf):
        for r in range(3):
            x0=X0+r*rw; z=f*fh; xc=x0+rw/2; col=WALL[(f*2+r)%5]; box('plaster',(xc,dp-.02,z+fh/2-.1),(rw,.05,fh-.05),col); box('wood',(xc,dp-.055,z+.09),(rw,.03,.18),(.22,.13,.075)); box('wood',(xc,dp-.055,z+1.0),(rw,.025,.05),(.22,.13,.075))
            if r<2: box('plaster',(x0+rw,dp/2,z+fh/2-.1),(.14,dp,fh-.05),WALL[(f*2+r+1)%5]); box('wood',(x0+rw,-.02,z+fh/2-.1),(.17,.05,fh),(.17,.10,.06))
            for s in(-1,1): 
                if (r==0 and s<0) or (r==2 and s>0): box('plaster',(xc+s*(rw/2-.02),dp/2,z+fh/2-.1),(.04,dp,fh-.05),col)
            hero=(f==2 and r==1)
            if not hero:
                wx=xc+R.uniform(-.5,.5); box('wood',(wx,dp-.06,z+1.55),(1.0,.05,1.5),(.30,.22,.14)); box('glass',(wx,dp-.09,z+1.55),(.84,.02,1.34),(.012,.018,.03)); box('wood',(wx,dp-.10,z+1.55),(.86,.03,.05),(.30,.22,.14)); box('wood',(wx,dp-.10,z+1.55),(.04,.03,1.36),(.30,.22,.14))
                for s in(-1,1): cloth(wx+s*.42-.2,.40,z+2.32,1.35,dp-.16,jit((.52,.44,.30),.1),ph=s,amp=.04,nx=22,folds=34)
            k=(f*3+r)%4
            if hero:
                bed(x0+.75,2.35,z,'wom0',blk=0,bm='bl1'); stove(x0+3.25,3.35,z); table(x0+2.0,2.75,z,.8,.6); klamp(x0+1.85,2.75,z+.765,30)
                chair(x0+2.55,1.30,z,-.35); ACT.append((Actor('fan',1),'sit',x0+2.55,1.27,z,-.35)); ACT.append((Actor('girl',1),'stand',x0+1.55,1.55,z,.5))
            elif k==0: bed(x0+.8,2.3,z,'man0'); table(x0+2.5,2.9,z); klamp(x0+2.5,2.9,z+.765); chair(x0+2.9,2.0,z,2.7); ACT.append((Actor('mother',1),'stand',x0+2.2,1.6,z,.4))
            elif k==1: stove(x0+.8,3.35,z); table(x0+2.6,2.5,z,1.2); klamp(x0+2.6,2.5,z+.765); chair(x0+1.5,1.45,z,.5); ACT.append((Actor('father' if f%2 else 'fan',0),'sit',x0+1.5,1.42,z,.5)); chair(x0+3.4,1.8,z,-2)
            elif k==2: bed(x0+3.0,2.3,z,'wom1'); sleeper(x0+1.3,2.0,z,.1,.7); table(x0+.7,3.3,z,.7,.5); klamp(x0+.7,3.3,z+.765)
            else: sleeper(x0+.8,2.2,z,0,1); sleeper(x0+1.85,2.2,z,.05,.7); chair(x0+3.0,1.85,z,-.5); ACT.append((Actor('father',0),'sit',x0+3.0,1.82,z,-.5)); klamp(x0+3.2,3.4,z,34); box('wood',(x0+3.2,3.4,z-.0),(.4,.4,.02),WD)
            if not hero and R.random()<.8: qx=xc+R.uniform(1.0,1.5); box('wood',(qx,dp-.055,z+1.75),(.42,.03,.52),(.20,.12,.05)); box('paper',(qx,dp-.075,z+1.75),(.32,.01,.42),jit((.42,.36,.24),.3))
    zr=nf*fh; 
    for x,rz,sc in((-4.6,0,1),(-3.5,.05,.7),(-1.6,-.05,1),(-.5,.05,1),(.55,0,.7),(2.6,.1,1),(3.7,0,1),(4.7,0,.7)): sleeper(x,1.75+R.uniform(-.2,.2),zr+.01,rz,sc)
    lantern(1.6,1.0,zr+.01,16); lantern(-2.6,.9,zr+.01,16)
    # thermometer on the hero room's back wall
    tx,ty,tz=X0+rw*1.5+.12,dp-.075,2*fh+1.62; box('wood',(tx,ty,tz),(.25,.035,.84),(.30,.17,.08)); box('paper',(tx,ty-.02,tz+.02),(.205,.006,.74),(.74,.68,.53)); cyl('glass',(tx,ty-.034,tz-.27),(tx,ty-.034,tz+.36),.0125,(.50,.48,.42),seg=14); ball('paint',(tx,ty-.036,tz-.29),.027,(.55,.02,.015)); 
    dz=lambda F:tz-.23+(F-60)/70*.60
    for F in range(60,131,2): box('iron',(tx+.030+(.012 if F%10==0 else 0),ty-.025,dz(F)),(.044 if F%10==0 else .02,.003,.0035 if F%10 else .005),(.03,.02,.02))
    flush()
    for F in(60,80,100,120): text(str(F),(tx-.055,ty-.026,dz(F)),.046,'iron',col=(.45,.03,.02) if F==120 else (.04,.03,.025),ext=.001)
    cyl('paint',(0,0,0),(0,0,1),.0082,(.62,.02,.015),seg=12); col_=flush()[0]; col_.location=(tx,ty-.042,tz-.29)
    sky((.05,.066,.105),(.014,.022,.048),.9); light('SUN',(0,-20,30),(0,0,8),.5,(.66,.78,1),.05); thl=light('AREA',(tx-.5,dp-1.1,tz+.35),(tx,dp,tz),5,(1,.62,.30),.35)
    heat=light('AREA',(0,-5,6.5),(0,3,5.7),120,(1,.38,.12),6)
    def cam2(t,u):
        a=ease(t/2.9); b=ease((t-2.5)/3.3); c=mix3((-1.5,-8.8,zr+2.6),(.2,-6.6,2*fh+1.75),a); g=mix3((-.3,2,zr-.1),(.1,3.2,2*fh+1.25),a); c=c.lerp(Vector((tx-.10,dp-1.22,tz+.04)),b); g=g.lerp(Vector((tx,dp,tz+.05)),b); view(c,g,32+10*b,1.6-1.1*b,None,t)
    CAM=dict(s2=cam2)
    def anim(sh,t,u):
        for i,(a,m_,x,y,z,rz) in enumerate(ACT):
            if m_=='sit' and not hasattr(a,'fan'): mkfan(a)
            if m_=='sit': sit(a,t,x,y,z,rz,.47,i,True,(.2*math.sin(t*.6+i),.12))
            else: warm(a,lambda q:stand(a,q,x,y,z,rz,i+20,'down',(.25*math.sin(q*.5+i),.12),(0,.05)),t,3)
        F=88+(120-88)*ease((t-2.6)/3.55)+.35*math.sin(t*9)*(t>6.1)*0; col_.scale=(1,1,dz(F)-(tz-.29)); heat.data.energy=60+200*ease(t/4)*(1-ease((t-3.4)/1.6)); GWe.inputs[1].default_value=14*(1+.15*math.sin(t*6))
if SET=='town':
    EXPO=.25; AW=[]
    def awn(x,z,w,y=-.12):
        me=bpy.data.meshes.new('aw'); nx,ny=40,12; F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; me.from_pydata([(0,0,0)]*((nx+1)*(ny+1)),[],F); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array([((k%(nx+1))/nx*w*.9,0) for f in F for k in f],np.float32).ravel()); ca=me.color_attributes.new('tint','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.tile(np.array([.82,.76,.62,1],np.float32),(nx+1)*(ny+1))); me.materials.append(M['awn']); o=bpy.data.objects.new('aw',me); S.collection.objects.link(o)
        cyl('wood',(x-w/2,y+.05,z+.05),(x+w/2,y+.05,z+.05),.06,(.30,.24,.16)); AW.append((me,x,z,w,y,nx,ny,R.uniform(0,.5),R.uniform(0,9)))
    def setawn(p,me,x,z,w,y,nx,ny,ph,t):
        i,j=np.meshgrid(np.linspace(-.5,.5,nx+1),np.arange(ny+1)); v=np.clip(j/(ny-2),0,1); a=pi/2-.95*p-.12; L=.25+1.05*p; X=x+i*w; Y=y-v*L*math.cos(a)*1.0-.03*np.sin(v*pi)*p; Z=z-v*L*math.sin(a)-.035*np.sin(v*pi)*p*(1+.3*np.sin(t*2+ph+i*4)); val=np.clip(j-(ny-2),0,2)/2; Z-=val*(.17+.045*np.abs(np.sin(i*pi*7))); Y+=val*.03*np.sin(t*3+i*9+ph)*p; me.vertices.foreach_set('co',np.stack([X,Y,Z],-1).astype(np.float32).ravel()); me.update()
    def house(x0,w,col,trim,sh,door):
        H=11.2; box('brick',(x0+w/2,4,H/2),(w-.02,8,H),col); box('stone',(x0+w/2,-.10,.75),(w,.25,1.5),trim); cols=[x0+w*q for q in(.2,.5,.8)]
        for f,zc,wh in((1,3.4,2.5),(2,6.6,2.2),(3,9.3,1.7)):
            for k,xc in enumerate(cols):
                if f==1 and k==0: continue
                ww=1.12; box('stone',(xc,-.03,zc),(ww+.10,.12,wh+.10),(.72,.68,.58)); box('glass',(xc,-.10,zc),(ww,.02,wh),(.02,.03,.035)); 
                box('cloth',(xc-ww*.36,-.115,zc),(ww*.25,.01,wh),(.72,.66,.52)); box('cloth',(xc+ww*.36,-.115,zc),(ww*.25,.01,wh),(.72,.66,.52))
                for d_ in(-wh/2,0,wh/2): box('paint',(xc,-.13,zc+d_),(ww+.06,.05,.07),(.76,.72,.62))
                for d_ in(-ww/2,0,ww/2): box('paint',(xc+d_,-.13,zc),(.055,.05,wh),(.76,.72,.62))
                box('stone',(xc,-.14,zc-wh/2-.12),(ww+.5,.32,.14),trim); box('stone',(xc,-.12,zc+wh/2+.18),(ww+.5,.26,.28),trim)
                if sh and f>1:
                    for s in(-1,1):
                        xx=xc+s*(ww/2+.30); box('paint',(xx,-.07,zc),(.48,.06,wh),sh)
                        for q in range(int(wh/.085)): box('paint',(xx,-.108,zc-wh/2+.06+q*.085),(.38,.022,.045),tuple(c*.8 for c in sh),rot=Matrix.Rotation(.5,3,'X'))
                if f<3: awn(xc,zc+wh/2+.05,ww+.42,-.16)
        dx=cols[0]; box('stone',(dx,-.08,3.35),(1.75,.3,3.3),trim); box('paint',(dx,-.24,2.95),(1.05,.06,2.3),door); 
        for a in(-.24,.24):
            for b in(-.55,.35): box('paint',(dx+a,-.275,2.95+b),(.34,.02,.72),tuple(c*1.25 for c in door))
        ball('brass',(dx+.42,-.30,2.85),.04,(.6,.44,.18)); box('glass',(dx,-.24,4.40),(1.05,.05,.45),(.05,.05,.045)); box('paint',(dx,-.26,4.14),(1.15,.08,.07),(.76,.72,.62)); box('stone',(dx,-.32,5.1),(2.1,.55,.26),trim)
        for q in range(9): box('stone',(dx,-.35-(8-q)*.30-.0,.09+q*.18),(1.75,.34+.0,.18),trim)
        for q in range(9): box('stone',(dx,-.3-(8-q)*.15,.09+q*.09),(1.7,.3*(8-q)+.01,.09),tuple(c*.95 for c in trim))
        for s in(-1,1):
            a=Vector((dx+s*.92,-2.9,.95)); b=Vector((dx+s*.92,-.35,2.65)); cyl('iron',a,b,.03,IR); cyl('iron',a-Vector((0,0,.95)),a+Vector((0,0,.12)),.05,IR); ball('iron',a+Vector((0,0,.2)),.08,IR)
            for q in range(12): p=a.lerp(b,q/11); cyl('iron',p-Vector((0,0,.85)),p,.013,IR,seg=5)
        box('wood',(x0+w/2,-.30,H+.1),(w,.75,.55),(.30,.24,.17)); box('wood',(x0+w/2,-.50,H+.42),(w+.05,1.15,.14),(.33,.27,.19))
        for q in range(int(w/.55)): box('wood',(x0+.3+q*.55,-.55,H+.18),(.14,.6,.34),(.28,.22,.15))
        chimney(x0+w*.3,5,H,col); chimney(x0+w*.8,3,H,col)
    house(-10.6,6.9,(.42,.16,.10),(.55,.46,.34),(.09,.17,.13),(.10,.20,.16)); house(-3.6,7.2,(.36,.20,.13),(.60,.52,.40),(.10,.14,.20),(.30,.07,.05)); house(3.7,6.9,(.46,.23,.14),(.52,.44,.33),(.20,.10,.06),(.07,.10,.16)); house(10.7,6.9,(.38,.15,.10),(.55,.46,.34),(.09,.17,.13),(.18,.12,.06)); house(-17.7,7.0,(.35,.18,.12),(.55,.46,.34),(.09,.17,.13),(.18,.12,.06)); house(17.7,7.0,(.40,.18,.12),(.55,.46,.34),None,(.10,.2,.16))
    box('ground',(0,0,-.1),(300,300,.2),(.20,.18,.15))
    for i in range(46):
        for j in range(4): box('stone',(-26+i*1.15,-1.0-j*.95+.0,.055),(1.13,.93,.11),jit((.46,.41,.34),.12))
    box('stone',(0,-5.0,.06),(80,.24,.2),(.40,.36,.30))
    for i in range(150):
        for j in range(14): box('stone',(-27+i*.36,-5.35-j*.27,.0),(.335,.25,.06),jit((.24,.215,.18),.18))
    def tree(x,y,h=6.5,s=1.0):
        rr=random.Random(int(x*7+99)); cyl('wood',(x,y,0),(x+.1,y,h*.55),.17*s,(.17,.125,.085),r2=.11*s,seg=12)
        for k in range(8): a=k*.8; e=(x+1.3*s*math.cos(a),y+1.3*s*math.sin(a),h*.75+rr.uniform(-.4,1.0)); cyl('wood',(x+.08,y,h*.45+k*.14),e,.07*s,(.17,.125,.085),r2=.03,seg=7)
        V=[];F=[]
        for c in range(26):
            cc=Vector((x+rr.gauss(0,1.05)*s,y+rr.gauss(0,1.05)*s,h*.88+rr.gauss(0,.75)*s))
            for q in range(210):
                p=Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1))).normalized()*rr.uniform(.55,1)*.72*s+cc; n=Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(.8,1))).normalized(); a=n.orthogonal().normalized()*.085; b=n.cross(a)*.62; k=len(V); V+=[p-a,p-b,p+a,p+b]; F.append((k,k+1,k+2,k+3))
        bt('leaf').add(V,F,(.10,.17,.045))
    tree(-6.9,-4.2,7.2,1.1); tree(7.6,-4.2,7.6,1.15); tree(15.5,-4.2,6.8,1); 
    for x in(.6,): cyl('iron',(x,-4.5,.1),(x,-4.5,3.4),.055,IR); cyl('iron',(x,-4.5,.1),(x,-4.5,.7),.14,IR,r2=.08); cyl('glass',(x,-4.5,3.5),(x,-4.5,3.95),.12,(.5,.45,.35),r2=.19,seg=6,smooth=False); cyl('iron',(x,-4.5,3.95),(x,-4.5,4.2),.25,IR,r2=.03,seg=6,smooth=False)
    LA,GI_=Actor('mother',1),Actor('girl',1)
    flush(); sky((.95,.74,.50),(.28,.42,.62),.75); light('SUN',(-14,-16,13),(0,0,4),5.2,(1,.80,.55),.02)
    CAM=dict(s5a=lambda t,u:view(mix3((-5.2,-16.5,2.3),(-3.4,-13.6,2.5),ease(u)*.5+.5*u),mix3((1.0,0,4.15),(1.1,0,4.1),u),28,1.6,None,t))
    def anim(sh,t,u):
        warm(LA,lambda q:walk(LA,'16_15',q,-5.3,-2.95,.11,pi/2,.25,.95,None,(-.45,.0),4,worry=-.4),t); warm(GI_,lambda q:walk(GI_,'07_01',q,-4.30,-3.45,.11,pi/2,.3,.98,None,(-.7,-.12),6,worry=-.4),t)
        for (me,x,z,w,y,nx,ny,ph,p2) in AW: setawn(ease((t-.35-ph-.05*(x+4))/1.1),me,x,z,w,y,nx,ny,p2,t)
if SET=='hall':
    EXPO=.65; yb=3.4; H=3.9; wp=(.40,.44,.34)
    dx,wx=-1.25,1.35; dw,ww=1.05,1.25; zt0,zt1=2.42,2.98; wz0,wz1=.75,3.15
    def wall(x0,x1,z0,z1): box('plaster',((x0+x1)/2,yb+.12,(z0+z1)/2),(x1-x0,.24,z1-z0),wp)
    wall(-3.4,dx-dw/2,0,H); wall(dx-dw/2,dx+dw/2,zt1,H); wall(dx+dw/2,wx-ww/2,0,H); wall(wx-ww/2,wx+ww/2,0,wz0); wall(wx-ww/2,wx+ww/2,wz1,H); wall(wx+ww/2,3.4,0,H)
    for k in range(48):
        x=-3.35+k*.14
        for (a,b) in((0,H),):
            if dx-dw/2-.08<x<dx+dw/2+.08: a=zt1+.1
            if wx-ww/2-.08<x<wx+ww/2+.08: a=wz1+.1
            box('plaster',(x,yb-.004,(a+b)/2),(.035,.012,b-a),(.33,.37,.27))
    for s in(-1,1): box('plaster',(s*3.45,0,H/2),(.1,8,H),wp)
    box('plaster',(0,0,H+.05),(7,8,.1),(.70,.66,.56)); box('paint',(0,yb-.10,H-.12),(6.9,.2,.24),(.74,.70,.60)); box('paint',(0,yb-.05,H-.32),(6.9,.09,.08),(.74,.70,.60))
    box('wood',(0,0,-.08),(7,8,.06),(.05,.03,.02))
    for k in range(38): box('wood',(-3.4+k*.185,0,-.02),(.18,8,.04),jit((.30,.17,.085),.22))
    for a,b in((-3.4,dx-dw/2-.14),(dx+dw/2+.14,3.4)): box('paint',((a+b)/2,yb-.02,.14),(b-a,.05,.28),(.74,.70,.60))
    TR=(.76,.72,.62)
    for s in(-1,1): box('paint',(dx+s*(dw/2+.06),yb-.02,1.5),(.14,.08,3.05),TR); box('paint',(wx+s*(ww/2+.06),yb-.02,(wz0+wz1)/2),(.14,.08,wz1-wz0+.1),TR)
    box('paint',(dx,yb-.03,zt1+.09),(dw+.4,.11,.18),TR); box('paint',(dx,yb,zt0-.05),(dw,.14,.09),TR); box('paint',(wx,yb-.03,wz1+.09),(ww+.4,.11,.18),TR); box('paint',(wx,yb-.06,wz0-.04),(ww+.42,.2,.07),TR)
    dc=(.30,.17,.085); box('wood',(dx,yb+.05,1.18),(dw-.02,.05,2.36),dc)
    for a in(-.24,.24):
        for zc,h in((.55,.75),(1.62,1.1)): box('wood',(dx+a,yb+.015,zc),(.36,.03,h),(.36,.21,.11)); box('wood',(dx+a,yb-.002,zc),(.26,.02,h-.12),(.32,.18,.09))
    ball('brass',(dx+.43,yb-.035,1.08),.038,(.7,.5,.2)); cyl('brass',(dx+.43,yb+.02,1.08),(dx+.43,yb-.01,1.08),.05,(.7,.5,.2))
    box('plaster',(dx,yb+2.6,2.4),(3,.1,3),(.62,.52,.34)); hl=light('POINT',(dx,yb+1.2,2.9),(0,0,0),60,(1,.72,.40),.3)
    # side table, vase, armchair, rug, pictures
    box('wood',(-.10,yb-.28,.74),(.72,.42,.04),(.28,.14,.07))
    for a in(-1,1):
        for b in(-1,1): cyl('wood',(.05+a*.3,yb-.28+b*.16,0),(.05+a*.3,yb-.28+b*.16,.73),.018,(.28,.14,.07),r2=.026)
    cyl('paint',(.12,yb-.28,.76),(.12,yb-.28,.90),.045,(.16,.26,.36),r2=.085,seg=20); cyl('paint',(.12,yb-.28,.90),(.12,yb-.28,1.02),.085,(.16,.26,.36),r2=.035,seg=20)
    rr=random.Random(4)
    for k in range(26):
        a=rr.uniform(0,6.3); r_=rr.uniform(.03,.20); e=Vector((.12+r_*math.cos(a),yb-.30+r_*math.sin(a)*.6,1.22+rr.uniform(0,.22))); cyl('leaf',(.12,yb-.28,1.0),e,.004,(.12,.2,.06),seg=4); ball('cloth',e,rr.uniform(.022,.04),rr.choice([(.75,.68,.55),(.62,.22,.16),(.70,.48,.20)]),u=8,v=6)
    box('wood',(-.12,yb-.30,.785),(.20,.15,.045),(.32,.08,.06)); box('wood',(-.11,yb-.30,.825),(.18,.14,.035),(.10,.16,.20))
    for x,z,w_,h_ in((-.05,2.0,.62,.80),(-2.6,1.95,.8,1.0),(2.75,2.0,.6,.8)):
        box('brass',(x,yb-.03,z),(w_,.05,h_),(.42,.28,.10)); box('paper',(x,yb-.06,z),(w_-.12,.012,h_-.12),(.30,.34,.26)); box('paper',(x,yb-.068,z-.1),(w_-.12,.01,h_*.45),(.18,.22,.12)); ball('paper',(x+.08,yb-.06,z+.14),.06,(.75,.55,.28),(1,.1,1))
    box('cloth',(0,.9,.008),(4.2,2.8,.016),(.30,.09,.07)); box('cloth',(0,.9,.012),(3.8,2.4,.016),(.40,.30,.18)); box('cloth',(0,.9,.016),(3.5,2.1,.016),(.26,.08,.065))
    # double-hung window
    def sash(h,z,y):
        def f():
            for s in(-1,1): box('paint',(s*(ww/2-.035),0,0),(.07,.045,h),TR)
            for s in(-1,1): box('paint',(0,0,s*(h/2-.035)),(ww,.045,.07),TR)
            box('paint',(0,0,0),(.03,.03,h),TR); box('paint',(0,0,0),(ww,.03,.03),TR)
        g=group(f); g.location=(wx,y,z); return g
    hh=(wz1-wz0)/2+.03; up=sash(hh,wz1-hh/2,yb+.13); lo=sash(hh,wz0+hh/2,yb+.075)
    def tf():
        for s in(-1,1): box('brass',(s*(dw/2-.03),0,(zt1-zt0)/2),(.05,.035,zt1-zt0),(.60,.44,.20)); box('wood',(0,0,(zt1-zt0)/2+s*((zt1-zt0)/2-.025)),(dw-.01,.035,.05),(.36,.21,.11))
        for x in(-.17,.17): box('wood',(x,0,(zt1-zt0)/2),(.025,.03,zt1-zt0),(.36,.21,.11))
        box('paint',(0,0,(zt1-zt0)/2),(dw-.08,.006,zt1-zt0-.08),(.62,.60,.50))
    tr=group(tf); tr.location=(dx,yb+.03,zt0); cyl('brass',(dx+dw/2+.05,yb-.09,1.2),(dx+dw/2+.05,yb-.09,2.75),.009,(.7,.5,.2))
    for s in(-1,1): cloth(wx+s*.66-.30,.60,wz1+.05,2.95,yb-.26,(.80,.75,.64),ph=s*.8+1,amp=1,nx=48,ny=40,folds=42,pin=1.7)
    cyl('brass',(wx-1.0,yb-.26,wz1+.08),(wx+1.0,yb-.26,wz1+.08),.02,(.6,.44,.18)); [ball('brass',(wx+s*1.0,yb-.26,wz1+.08),.045,(.6,.44,.18)) for s in(-1,1)]
    flush(); mote,me_=emis('mote',(1,.62,.22),7); M['mote']=mote; ball('mote',(0,0,0),.0040,(1,1,1),u=8,v=6); mm=flush()[0]; mm.hide_render=True; MO=[]; rr=random.Random(8)
    for k in range(620): o=bpy.data.objects.new('m',mm.data); S.collection.objects.link(o); MO.append((o,rr.random(),rr.uniform(-1,1),rr.uniform(-1,1),rr.uniform(.5,1.25)))
    PATH=[Vector(p) for p in((wx,yb+.4,1.25),(wx-.1,yb-.5,1.25),(.75,yb-1.25,1.55),(-.35,yb-1.2,2.25),(-1.1,yb-.62,2.72),(dx,yb+.0,2.90),(dx,yb+.6,3.0))]
    def cr(x):
        x=max(0,min(.9999,x))*(len(PATH)-1); i=int(x); f=x-i; g=lambda k:PATH[max(0,min(len(PATH)-1,k))]; a,b,c,d=g(i-1),g(i),g(i+1),g(i+2); return .5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
    sky((1.0,.84,.62),(.45,.62,.85),1.6); light('SUN',(wx+4.5,yb+9,8.2),(wx-.6,yb-1.6,0),7,(1,.80,.52),.01); light('AREA',(wx,yb+.6,2.0),(wx-.6,0,1),55,(1,.88,.70),1.3); light('AREA',(0,-3.2,3.2),(0,3,1.6),45,(1,.86,.68),3)
    CAM=dict(s5b=lambda t,u:view(mix3((.75,-3.3,1.50),(.05,-1.75,1.75),ease(u)),mix3((.25,yb,1.35),(-.10,yb,1.80),ease(u)),27,1.1,None,t))
    def anim(sh,t,u):
        a=ease((t-.5)/1.3); lo.location.z=wz0+hh/2+.62*a; up.location.z=wz1-hh/2-.34*ease((t-1.0)/1.3); b=ease((t-1.7)/1.2); tr.rotation_euler=(.72*b,0,0)
        for i,c in enumerate(CLOTHS): CLOTHS[i]=c[:6]+(-.55-1.75*a*(1+.25*math.sin(t*1.7+i)),)+c[7:]
        for o,p,q,s,v in MO:
            x=(p+t*.17*v); k=math.floor(x); x-=k; bt_=k/(.17*v)+(1-p)/(.17*v) if k else -9; gate=ease((t-.6-x*2.6)/.6); w=.30*math.sin(pi*min(1,max(0,x)))+.10; o.location=cr(x)+Vector((q*w*.55,s*w*.5,q*s*w*.8+.04*math.sin(t*2+p*30))); sc=gate*(.6+.6*abs(q)); o.scale=(max(sc,.001),)*3; o.hide_render=sc<.02
if SET=='paper':
    EXPO=1.0
    for k in range(16): box('wood',(0,-.9+k*.15,-.03),(5,.146,.06),jit((.24,.135,.07),.2))
    NL,nx,ny=64,20,26; pw,ph_=.44,.58; rr=np.random.default_rng(5); off=rr.normal(0,.0035,(NL,2)); rot=rr.normal(0,.012,NL); phs=rr.uniform(0,6.3,(NL,4)); u,v=np.meshgrid(np.linspace(-.5,.5,nx+1),np.linspace(-.5,.5,ny+1)); base=np.stack([u*pw,v*ph_],-1)
    i=np.arange(ny)[:,None]*(nx+1)+np.arange(nx); F1=np.stack([i,i+1,i+nx+2,i+nx+1],-1).reshape(-1,4); F=np.concatenate([F1+k*(nx+1)*(ny+1) for k in range(NL-1)])
    ps=bpy.data.meshes.new('ps'); ps.from_pydata([(0,0,0)]*((NL-1)*(nx+1)*(ny+1)),[],F.tolist()); ps.polygons.foreach_set('use_smooth',[True]*len(F)); ca=ps.color_attributes.new('tint','FLOAT_COLOR','POINT'); tc=np.repeat(np.clip(rr.normal(.70,.035,NL-1),.55,.8),(nx+1)*(ny+1)); ca.data.foreach_set('color',np.stack([tc,tc*.94,tc*.80,tc*0+1],-1).astype(np.float32).ravel()); ps.materials.append(M['paper']); o=bpy.data.objects.new('ps',ps); S.collection.objects.link(o); STX,STY,STZ=-.12,-.12,0; o.location=(STX,STY,0); o.rotation_euler=(0,0,-.32)
    TX,TY=330,435; ut,vt=np.meshgrid(np.linspace(-.5,.5,TX+1),np.linspace(-.5,.5,TY+1)); i=np.arange(TY)[:,None]*(TX+1)+np.arange(TX); FT=np.stack([i,i+1,i+TX+2,i+TX+1],-1).reshape(-1,4); tm=bpy.data.meshes.new('tp'); tm.from_pydata(np.zeros(((TX+1)*(TY+1),3)).tolist(),[],FT.tolist()); tm.polygons.foreach_set('use_smooth',[True]*len(FT)); ct=tm.color_attributes.new('tint','FLOAT_COLOR','POINT'); tm.materials.append(M['paper']); o2=bpy.data.objects.new('tp',tm); S.collection.objects.link(o2); o2.location=o.location; o2.rotation_euler=o.rotation_euler
    def ink(px,py):
        """original little print: sun over striped hills, border. returns c,m,y,k coverage"""
        A_=lambda c:np.clip(c*260+.5,0,1); r=np.hypot(px,(py-.075)); sun=A_(.078-r); rays=A_(.135-r)*(1-A_(.092-r))*(np.sin(np.arctan2(py-.075,px)*18)>.1); inb=A_(.175-np.abs(px))*A_(.235-np.abs(py)); fr=A_(.187-np.abs(px))*A_(.247-np.abs(py))*(1-A_(.180-np.abs(px))*A_(.240-np.abs(py)))
        h1=A_(-.02+.022*np.sin(px*22+1)-py); h2=A_(-.085+.020*np.sin(px*17+3)-py); h3=A_(-.155+.016*np.sin(px*25)-py); sky_=inb*(1-h1)*(1-sun)
        c=sky_*.38*(1-rays)+inb*(h1*(1-h2)*.35+h2*(1-h3)*.75+h3*.85); m=inb*(sun*.70*(1-h1)+rays*.30*(1-h1)+h1*(1-h2)*.45+h2*(1-h3)*.15+h3*.30); y=inb*(sun*.95*(1-h1)+rays*.75*(1-h1)+h1*(1-h2)*.8+h2*(1-h3)*.75+h3*.45); return c,m,y,fr*.9+inb*h3*.18
    def field(k,uu,vv,t):
        a=ease((t-.35)/2.6); g=(k/NL)**1.7; p=phs[k]; wob=.0065*np.sin(uu*9+p[0]*.04+2)*np.cos(vv*7+p[1]*.03)+.004*np.sin(vv*13+p[2]*.03+uu*4); r1=np.clip(uu+vv-.45,0,1); r2=np.clip(-uu+vv-.52,0,1); r3=np.clip(uu-vv-.50,0,1); r4=np.clip(np.abs(uu)-.36,0,1); curl=.30*r1**1.6+.20*r2**1.6+.17*r3**1.7+.10*r4**1.5; return .0012*k*1.9+a*g*(wob+.010+curl*(1+.06*math.sin(t*1.8+p[3]*.1))*(.93+.07*math.sin(p[3])**2))
    # press behind
    ROT=[]
    def roller(x,y,z,r,L,col,m,sp,teeth=0):
        def f():
            cyl(m,(-L/2,0,0),(L/2,0,0),r,col,seg=56); 
            for s in(-1,1): cyl('steel',(s*L/2,0,0),(s*(L/2+.16),0,0),r*.25,(.4,.4,.42),seg=20)
            if teeth:
                cyl('iron',(L/2+.03,0,0),(L/2+.075,0,0),r*1.03,(.10,.105,.11),seg=60)
                for k in range(teeth): a=2*pi*k/teeth; box('iron',(L/2+.052,r*1.07*math.cos(a),r*1.07*math.sin(a)),(.045,r*.10,2*pi*r/teeth*.5),(.12,.125,.13),rot=Matrix.Rotation(a,3,'X'))
                for k in range(5): a=2*pi*k/5; cyl('brass',(L/2+.07,r*.6*math.cos(a),r*.6*math.sin(a)),(L/2+.085,r*.6*math.cos(a),r*.6*math.sin(a)),r*.14,(.55,.4,.16),seg=16)
        g=group(f); g.location=(x,y,z); ROT.append((g,sp/r))
    PX,PY=.30,1.05
    roller(PX,PY,.52,.24,1.15,(.55,.52,.46),'paper',.55,44); roller(PX,PY+.02,.92,.155,1.15,(.10,.24,.34),'paint',-.55,28); roller(PX,PY-.34,.66,.10,1.15,(.50,.09,.12),'paint',-.55,20); roller(PX,PY+.02,1.17,.09,1.15,(.05,.05,.05),'paint',.55,18); roller(PX,PY-.30,.86,.065,1.15,(.55,.40,.08),'paint',.55,14)
    for s in(-1,1): box('paint',(PX+s*.70,PY+.1,.62),(.07,1.15,1.45),(.075,.13,.105)); box('brass',(PX+s*.70,PY-.485,.62),(.09,.02,1.40),(.45,.32,.12))
    box('paint',(PX,PY+.1,1.38),(1.6,.35,.10),(.075,.13,.105)); box('paint',(PX,PY+.05,.08),(1.6,1.2,.16),(.075,.13,.105))
    def fw():
        for k in range(48): a=2*pi*k/48;b=a+2*pi/48; cyl('paint',(0,.52*math.cos(a),.52*math.sin(a)),(0,.52*math.cos(b),.52*math.sin(b)),.035,(.34,.055,.04),seg=8)
        for k in range(6): a=pi*k/3; cyl('paint',(0,0,0),(0,.5*math.cos(a),.5*math.sin(a)),.028,(.34,.055,.04),r2=.02)
        cyl('steel',(-.12,0,0),(.08,0,0),.075,(.4,.4,.42),seg=20)
    g=group(fw); g.location=(PX+.93,PY+.15,.72); ROT.append((g,1.35))
    # ink cans
    for x,y,c in((.52,-.02,(.06,.22,.34)),(.66,.12,(.50,.07,.11)),(.50,.20,(.60,.44,.07))): cyl('steel',(x,y,0),(x,y,.13),.062,(.45,.43,.40),seg=28); cyl('paint',(x,y,.13),(x,y,.1305),.055,c,seg=28)
    box('plaster',(0,3.2,1),(9,.1,4),(.16,.11,.075)); flush(); sky((.02,.02,.025),(.02,.02,.03),1)
    light('AREA',(-1.0,-.35,1.15),(0,-.05,0),17,(1,.72,.42),.22); light('AREA',(1.5,-1.0,1.3),(.2,.5,.4),9,(.62,.75,1),.9); light('AREA',(-.9,1.4,2.0),(.4,1.0,.6),40,(1,.60,.30),.5)
    CAM=dict(s6=lambda t,u:view(mix3((-.66,-1.12,.66),(-.52,-.92,.47),ease(u)),mix3((.02,.10,.16),(-.02,.02,.12),u),36,2.6,mix3((1.12,0,0),(.92,0,0),ease(u)).x,t,.003))
    def anim(sh,t,u):
        Vs=[]
        for k in range(NL-1): c,s=math.cos(rot[k]),math.sin(rot[k]); X=base[...,0]*c-base[...,1]*s+off[k,0]; Y=base[...,0]*s+base[...,1]*c+off[k,1]; Vs.append(np.stack([X,Y,field(k,u_g,v_g,t)],-1).reshape(-1,3))
        ps.vertices.foreach_set('co',np.concatenate(Vs).astype(np.float32).ravel()); ps.update()
        tm.vertices.foreach_set('co',np.stack([ut*pw,vt*ph_,field(NL-1,ut,vt,t)+.0030],-1).astype(np.float32).ravel()); tm.update(); a=.0095*ease((t-.8)/2.4)
        px,py=ut*pw,vt*ph_; c=ink(px-a,py+a*.6)[0]; m=ink(px+a*.8,py+a*.3)[1]; y_,k_=ink(px,py)[2:]; C_=np.stack([.74*(1-.92*c)*(1-.10*m)*(1-k_*.9),.70*(1-.35*c)*(1-.88*m)*(1-.10*y_)*(1-k_*.9),.58*(1-.12*c)*(1-.45*m)*(1-.93*y_)*(1-k_*.9),c*0+1],-1); ct.data.foreach_set('color',C_.astype(np.float32).ravel())
        for g,w_ in ROT: g.rotation_euler=(w_*t*1.0,0,0)
    u_g,v_g=u,v
if SET=='park':
    EXPO=1.55
    box('ground',(0,0,-.1),(200,200,.2),(.030,.036,.024))
    for i in range(22):
        for j in range(12): box('stone',(-11+i*1.02+(.5 if j%2 else 0),-.6-j*.78,.0),(1.0,.76,.07),jit((.13,.125,.12),.2))
    for j in range(44):
        for i in range(7): box('stone',(-1.9+i*.63+.15*math.sin(j*.13)*0,.6+j*.62,.0),(.61,.60,.05),jit((.17,.155,.13),.2))
    GI=(.022,.026,.028)
    for s in(-1,1):
        x=s*2.35; box('stone',(x,0,1.55),(.75,.75,3.1),(.30,.27,.23))
        for q in range(8): box('stone',(x,0,.2+q*.385),(.79,.79,.33),jit((.32,.29,.25),.12))
        box('stone',(x,0,3.2),(1.0,1.0,.18),(.34,.31,.26)); cyl('stone',(x,0,3.29),(x,0,3.45),.3,(.34,.31,.26),r2=.18); ball('globe',(x,0,3.72),.21,(1,1,1),u=20,v=12); o=light('POINT',(x,-.0,3.72),(0,0,0),150,(1,.56,.24),.22); LAMPS.append((o.data,150,s*3))
        for q in range(56):
            xx=s*(2.85+q*.17); cyl('iron',(xx,0,.45),(xx,0,2.35),.016,GI,seg=6); cyl('iron',(xx,0,2.35),(xx,0,2.52),.028,GI,r2=.002,seg=6)
        for z in(.55,2.15): box('iron',(s*7.6,0,z),(9.6,.05,.05),GI)
        box('stone',(s*7.6,0,.22),(9.6,.42,.44),(.27,.245,.21))
    def leaf_gate(s):
        def f():
            for q in range(13): x=-s*(.08+q*.145); h=2.55+.55*(q/12)**1.6; cyl('iron',(x,0,.10),(x,0,h),.017,GI,seg=8); cyl('iron',(x,0,h),(x,0,h+.18),.032,GI,r2=.002,seg=8)
            for z in(.16,1.05,2.3): box('iron',(-s*.95,0,z),(1.88,.05,.055),GI)
            for q in range(6): 
                x=-s*(.23+q*.29)
                for k in range(14): a=2*pi*k/14;b=a+2*pi/14; cyl('iron',(x+.11*math.cos(a),0,1.25+.11*math.sin(a)),(x+.11*math.cos(b),0,1.25+.11*math.sin(b)),.009,GI,seg=5)
            for k in range(16):
                a=k/16;b=(k+1)/16; f_=lambda q:(-s*(.08+1.74*q),0,2.40+.55*q**1.6); cyl('iron',f_(a),f_(b),.02,GI,seg=6)
            box('iron',(-s*1.86,0,1.32),(.04,.05,2.45),GI)
            if s>0: box('brass',(-s*1.80,-.035,1.12),(.13,.06,.20),(.42,.30,.12))
        g=group(f); g.location=(s*1.95,0,0); return g
    GL,GR=leaf_gate(-1),leaf_gate(1)
    # sign on the left pillar-side fence
    box('wood',(-3.75,-.12,1.62),(1.25,.05,.82),(.10,.14,.105)); box('wood',(-3.75,-.14,1.62),(1.17,.03,.74),(.60,.55,.42))
    def leafball(x,y,z,r,n,rr):
        V=[];F=[]
        for q in range(n):
            p=Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1))).normalized()*r*rr.uniform(.6,1.02); p.z*=.8; n_=Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(.8,1))).normalized(); a=n_.orthogonal().normalized()*.10; b=n_.cross(a)*.62; k=len(V); c=Vector((x,y,z)); V+=[c+p-a,c+p-b,c+p+a,c+p+b]; F.append((k,k+1,k+2,k+3))
        bt('leaf').add(V,F,(.060,.105,.035))
    rr=random.Random(12)
    for (x,y,h) in((-4.8,3.5,7),(4.6,4.2,7.5),(-3.6,9,8),(3.9,10,8),(-7.5,8,8),(8,8,8),(-4.2,16,9),(4.4,17,9),(-10,3,7),(10.5,3.5,7),(-3.9,25,9),(4,27,9)):
        cyl('wood',(x,y,0),(x+.15,y,h*.6),.2,(.10,.075,.055),r2=.12,seg=12)
        for k in range(7): a=k*.9; cyl('wood',(x+.1,y,h*(.4+.02*k)),(x+1.5*math.cos(a),y+1.5*math.sin(a),h*.8),.07,(.10,.075,.055),r2=.03,seg=6)
        for c in range(15): leafball(x+rr.gauss(0,1.2),y+rr.gauss(0,1.2),h*.85+rr.gauss(0,.8),.95,330 if y<12 else 130,rr)
    for y in(8.5,17.5,27): lamp(-2.5,y)
    for y,s in((5.6,1),(13,-1)):
        for k in range(4): box('wood',(s*2.6,y,.42+(0 if k<3 else .0)),(.12,1.6,.03),WD) if 0 else box('wood',(s*(2.45+k*.11),y,.44),(.085,1.7,.03),(.16,.10,.06))
        for k in range(3): box('wood',(s*(2.86+k*.02),y,.58+k*.12),(.03,1.7,.085),(.16,.10,.06))
        for q in(-.7,.7): box('iron',(s*2.62,y+q,.22),(.45,.05,.44),GI)
    # the street behind the family, and a tree line that closes the park
    rq=random.Random(44)
    for k in range(9):
        w_=rq.uniform(6.5,8.5); x_=-34+k*8.2; h_=rq.uniform(11,15); cb=jit(BR[k%3],.15); box('brick',(x_,-24,h_/2),(8.1,8,h_),cb); box('stone',(x_,-19.8,h_-.1),(8.2,.9,.5),(.20,.18,.15)); box('stone',(x_,-19.9,3.6),(8.1,.3,.25),(.22,.20,.17))
        for fl_ in range(int(h_//3.3)):
            for c_ in range(4):
                xx,zz=x_-3+c_*2,2.0+fl_*3.25; box('stone',(xx,-19.95,zz-1.05),(1.35,.3,.16),(.24,.22,.18)); box('stone',(xx,-19.95,zz+1.05),(1.4,.24,.24),(.24,.22,.18)); box('win' if rq.random()<.38 else 'glass',(xx,-19.97,zz),(1.02,.06,1.9),(.02,.025,.035)); box('wood',(xx,-19.93,zz),(1.05,.05,.07),(.16,.15,.12)); box('wood',(xx,-19.93,zz),(.06,.05,1.9),(.16,.15,.12))
    box('stone',(0,-17.8,.05),(120,3.4,.16),(.16,.15,.14)); [lamp(x_,-16.4) for x_ in(-9,-1.8,5.5)]
    for k in range(26): x_=-40+k*3.2; leafball(x_,38+rq.uniform(-3,3),rq.uniform(2.2,4.2),rq.uniform(2.6,3.6),240,rq); ball('leaf',(x_,40,2.4),rq.uniform(2.6,3.6),(.030,.050,.022),u=16,v=10)
    NB_=group(lambda:[cyl('iron',(x,.02,.2),(x,.02,2.6),.017,GI,seg=12) for x in(.120,-.385)]+[box('iron',(0,.02,1.13),(1.2,.05,.05),GI)]); COP=Actor('cop',1); HEL=helmet(COP); FAMP=[(Actor('father',2),-.95,-3.15,pi-.32,'bundle',(.05,.03),1),(Actor('mother',2),-2.12,-3.30,pi-.62,'quilt',(.1,.05),2),(Actor('girl',2),-1.50,-2.70,pi-.55,'down',(.15,-.12),3),(Actor('boy',2),-.12,-3.35,pi-.15,'down',(-.2,-.10),4)]; ROLL=spiral(); QU=quilt()
    flush(); [text(a,(-3.75,-.16,z),sz,'iron',col=(.05,.03,.02)) for a,z,sz in(('NO SLEEPING',1.74,.155),('IN THE PARK',1.50,.155))]
    sky((.050,.066,.105),(.014,.022,.048),1.3); m_=light('SUN',(9,14,20),(0,0,0),1.0,(.62,.75,1),.03); fill=light('AREA',(-4.5,-6.5,3.0),(-.5,-1,1.2),45,(1,.62,.34),1.6); fill2=light('AREA',(1.8,1.6,2.3),(-1.0,-3.0,1.2),38,(1,.60,.30),.9)
    CAM=dict(s7a=lambda t,u:view(mix3((-4.6,-7.6,1.75),(-3.7,-6.9,1.6),u),mix3((-.45,-.8,1.55),(-.35,-.8,1.5),u),30,.9,None,t),s7b=lambda t,u:view((-.12-.86*ease((u-.22)/.78),.30-.62*ease(u),1.42-.04*u),mix3((-1.08,-3.0,1.14),(-1.20,-3.1,1.22),ease(u)),42,1.5,mix3((3.50,0,0),(2.92,0,0),ease(u)).x,t,.006))
    def anim(sh,t,u):
        ga=1.25*(1-ease(t/2.0)) if sh=='s7a' else 0; GL.rotation_euler=(0,0,ga); GR.rotation_euler=(0,0,-ga); show(GL,sh=='s7a'); show(GR,sh=='s7a'); show(NB_,sh=='s7b'); fill.hide_render=sh!='s7a'; fill2.hide_render=sh!='s7b'
        S.view_settings.exposure=1.55 if sh=='s7a' else 1.30; WINe.inputs[1].default_value=.75; b_=sh=='s7b'; T_=t+(2.5 if b_ else 0)
        for k,(a,x,y,rz,ar,lk,sd) in enumerate(FAMP):
            tr=[.12,.62,.30,-.30][k] if b_ else 0
            yw=lk[0]+(.16*math.sin(T_*.9+k*1.7) if k!=2 else -.45*ease((T_-3.6)/.7)+.45*ease((T_-5.4)/.7)); pt=lk[1]+(.05*math.sin(T_*.7+k) if k!=0 else .20*ease((T_-4.6)/1.2))
            warm(a,lambda q:stand(a,q,x,y,.035,rz+tr,sd,ar,(yw,pt),(.12*math.sin(T_*1.3+k),0),1.2,.55 if b_ else .4,mor={'open':.10*ease((T_-4.8)/.5) if k==0 else 0}),T_,2)
        place(ROLL,FAMP[0][0].bund,.1); place(QU,FAMP[1][0].bund,-pi/2+.10)
        stand(COP,t if not b_ else 5+t,-1.6,-1.0,.035,.12,11,'halt' if not b_ else 'back',(.10*math.sin(t*.8),.02),(0,0),.6,0,mor={'squint':.4}); on_bone(COP,HEL,'Head')
if SET=='pier':
    EXPO=1.75
    m,nt=mat('water'); n=nt.nodes;l=nt.links; b=n.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(.006,.012,.018,1); b.inputs['Roughness'].default_value=.10; geo=n.new('ShaderNodeNewGeometry'); h=[]; WT=[]
    for sc,st in((.55,.30),(2.1,.085)):
        nz=n.new('ShaderNodeTexNoise'); nz.noise_dimensions='4D'; nz.inputs['Scale'].default_value=sc; nz.inputs['Detail'].default_value=3; l.new(geo.outputs['Position'],nz.inputs['Vector']); WT.append(nz); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=st; l.new(nz.outputs[0],mu.inputs[0]); h.append(mu)
    ad=n.new('ShaderNodeMath'); l.new(h[0].outputs[0],ad.inputs[0]); l.new(h[1].outputs[0],ad.inputs[1]); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=1; l.new(ad.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); finish(nt,b.outputs[0]); M['water']=m
    box('water',(0,150,-2.0),(900,700,.1),(1,1,1)); pw_=4.2
    for k in range(620): box('wood',(0,-6+k*.27,-.05+R.uniform(-.008,.008)),(2*pw_+R.uniform(-.06,.06),.255,.09),jit((.20,.145,.10),.28))
    for s in(-1,1):
        box('wood',(s*(pw_-.1),25,.12),(.26,62,.24),(.17,.115,.075))
        for k in range(21): y=-5+k*3; cyl('wood',(s*(pw_+.12),y,-4),(s*(pw_+.12),y,.55+(.25 if k%3==0 else 0)),.17,jit((.13,.09,.06),.2),r2=.155,seg=14)
        for k in range(5): y=1+k*9; cyl('iron',(s*(pw_-.55),y,0),(s*(pw_-.55),y,.35),.11,GI if 0 else (.05,.05,.05)); cyl('iron',(s*(pw_-.55),y,.35),(s*(pw_-.55),y,.44),.17,(.05,.05,.05))
    for y in np.arange(.4,40,1.35):
        for x,rz in((-2.55,pi/2),(2.55,-pi/2)):
            if R.random()<.86: sleeper(x+R.uniform(-.15,.15),y+R.uniform(-.1,.1),.0,rz+R.uniform(-.1,.1),R.choice([1,1,1,.7]))
    for x,y in((-1.35,2.6),(1.3,8.3),(-1.3,15),(1.25,22),(-1.3,31)): lantern(x,y,0,24)
    # moored ships
    def ship(x,y,s=1):
        V=[];F=[]
        for i in range(13):
            q=i/12*2-1; w_=1.9*s*(1-abs(q)**3.2)+.05; zt=1.5*s+1.1*s*q*q
            for (a,z) in((-1,zt),(-.8,-.6),(-.1,-2.2),(.1,-2.2),(.8,-.6),(1,zt)): V.append((x+a*w_,y+q*11*s,z))
        for i in range(12):
            for j in range(5): a=i*6+j; F.append((a,a+6,a+7,a+1))
        bt('paint').add(V,F,(.035,.040,.045),True); box('wood',(x,y,1.4*s),(3.0*s,18*s,.1),WD)
        for q,h in((-.5,17),(.05,20),(.55,15)):
            cyl('wood',(x,y+q*11*s,1),(x,y+q*11*s,h*s),.16*s,(.13,.085,.05),r2=.06*s)
            for z in(.45,.65,.82): cyl('wood',(x-3.2*s*(1.25-z),y+q*11*s,h*s*z),(x+3.2*s*(1.25-z),y+q*11*s,h*s*z),.07*s,(.13,.085,.05)); cyl('cloth',(x-2.9*s*(1.25-z),y+q*11*s,h*s*z+.12),(x+2.9*s*(1.25-z),y+q*11*s,h*s*z+.12),.13*s,(.42,.38,.30))
            for a in(-1,1):
                for z in(.62,.95): cyl('iron',(x+a*1.7*s,y+q*11*s-1,1.5*s),(x,y+q*11*s,h*s*z),.018,IR,seg=4)
    ship(-9.5,26,1.0); ship(11,40,1.15); ship(-12,62,1.1)
    for bx_ in(-34,60):
        tower(bx_,190,.72,-2); stays(bx_,186,.72,-2,21)
    for z0 in(-1,1):
        for k in range(44):
            f=lambda q:(-34+94*q,190+z0*4,58-34*(1-(2*q-1)**2)); cyl('iron',f(k/44),f((k+1)/44),.25,IR,seg=5)
            if k%2: q=f(k/44); cyl('iron',q,(q[0],q[1],21),.06,IR,seg=4)
            for sg in(-1,1): g=lambda q:((-34 if sg<0 else 60)+sg*70*q,190+z0*4,58-40*q**.8); cyl('iron',g(k/44),g((k+1)/44),.25,IR,seg=5)
    box('iron',(13,190,20),(300,9,1.4),(.05,.05,.05))
    for k in range(18): ball('globe',(-120+k*15,186,22.6),.35,(1,1,1),u=8,v=6)
    for k in range(90):
        x=R.uniform(-170,170); h_=R.uniform(8,17); box('brick',(x,232+R.uniform(0,20),h_/2-2),(R.uniform(8,14),10,h_),jit(BR[2],.3))
        for q in range(2): box('win',(x+R.uniform(-4,4),226.5,R.uniform(2,h_-4)),(.9,.1,1.4),(1,1,1))
    WK=[(Actor('father',1),'07_04',-.40,3.5,.2,1.03,'bundle',(.10,.02),2),(Actor('mother',1),'16_15',.50,3.1,.4,.92,'quilt',(-.2,.1),5),(Actor('girl',1),'07_01',-1.02,2.85,.45,1.0,None,(-.5,-.05),7),(Actor('boy',1),'35_01',.02,2.35,.6,1.12,None,(.5,.05),9)]; ROLL=spiral(); QU=quilt()
    flush(); sky((.060,.080,.125),(.014,.022,.048),1.25); light('SUN',(-26,120,46),(0,0,0),1.5,(.68,.80,1),.03)
    ball('globe',(-52,330,92),6.5,(.4,.4,.4),u=30,v=18); mo_,_e=emis('moon',(.80,.88,1),6); M['moon']=mo_; ball('moon',(-46,300,78),4.2,(1,1,1),u=36,v=20); flush()
    CAM=dict(s9=lambda t,u:view(mix3((1.35,-2.9,2.35),(1.05,-1.1,2.15),u),mix3((-.25,8,.95),(-.3,10,1.0),u),28,1.3,6.5,t))
    def anim(sh,t,u):
        for q in WT: q.inputs['W'].default_value=t*.42
        for (a,c_,x,y,t0_,sp,ca,lk,sd) in WK: warm(a,lambda q:walk(a,c_,q,x,y,0,pi,t0_,sp,ca,(lk[0]+.12*math.sin(q*1.1+sd),lk[1]),sd),t)
        place(ROLL,WK[0][0].bund,.1); place(QU,WK[1][0].bund,-pi/2+.10)
r=S.render; r.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=A.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.transparent_max_bounces=20; c.max_bounces=5 if SET in('hall','tene') else 4; c.diffuse_bounces=3 if SET in('hall','tene') else 2; c.glossy_bounces=2; c.transmission_bounces=1; c.sample_clamp_indirect=3; c.caustics_reflective=False; c.use_light_tree=True; r.use_persistent_data=True
r.resolution_x=A.w; r.resolution_y=A.w*9//16; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=EXPO
if A.threads: r.threads_mode='FIXED'; r.threads=A.threads
os.makedirs(A.out,exist_ok=True)
for sh,fl in JOBS:
    _,t0,t1=SH[sh]; f0,f1=round(t0*FPS),round(t1*FPS); fr=[]
    for p in fl.split(','):
        if '-' in p: a,b=p.split('-'); fr+=range(int(a),int(b)+1)
        elif '%' in p: a,b=p.split('%'); fr+=[f for f in range(f1-f0) if (f+f0)%int(b)==int(a)]
        else: fr.append(int(float(p)*(f1-f0-1)) if '.' in p else int(p))
    for f in fr:
        T0=time.time(); t=f/FPS; u=f/max(1,f1-f0-1); wave(t+t0*.37); CAM[sh](t,u); anim(sh,t,u); r.filepath=os.path.abspath(f'{A.out}/'+(f'{f0+f:05d}.png' if '%' in fl else f'{sh}_{f:03d}.png')); bpy.ops.render.render(write_still=True); print('frame',sh,f,round(time.time()-T0,1),'s',flush=True)
