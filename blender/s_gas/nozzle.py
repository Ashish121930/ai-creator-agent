"""Automatic shut-off gas nozzle, exact cutaway. metres, x forward, z up, cut plane y=0"""
from sk import *
sm('nred',(.50,.006,.006),.34,nor='plastic_n',ns=30,nst=.15,coat=.25); sm('ninn',(.10,.105,.115),.45,.3); sm('nsec',(.52,.55,.60),.5); sm('spsec',(.80,.55,.16),.45); sm('spst',(.80,.81,.83),.30,1,nor='brushed_n',ns=14,nst=.10); sm('rub',(.012,.012,.013),.55); sm('rubo',(.95,.30,.03),.45); sm('grn',(.05,.50,.10),.4,coat=.2); sm('pinb',(.80,.58,.22),.25,1); sm('blk',(.02,.02,.022),.42); sm('fuel',(1.,.62,.06),.10,coat=.8,emit=(1,.55,.04,.30)); sm('fuelv',(.80,.22,.0),.08,alpha=.62,coat=.6,emit=(.9,.22,.0,.10)); em('airb',(.35,.80,1.),1.6)
VX=-.005; DX=.052
SP=[(.066,0,0),(.100,0,-.002),(.150,0,-.022),(.200,0,-.066),(.250,0,-.121)]; SPc,_=resample(SP,[1]*5,200); TIP=V3(SPc[-1]); TD=(V3(SPc[-1])-V3(SPc[-2])).normalized(); NRM=V3((TD.z,0,-TD.x))   # NRM points to the underside
if NRM.z>0: NRM=-NRM
def spn(i): T=V3(SPc[min(i+1,199)])-V3(SPc[max(i-1,0)]); T.normalize(); q=V3((T.z,0,-T.x)); return q if q.z<0 else -q
HI=184; HOLE=V3(SPc[HI])+spn(HI)*.0106
AIR=[tuple(HOLE+spn(HI)*.024),tuple(HOLE+spn(HI)*.006),tuple(HOLE),tuple(V3(SPc[HI-4])+spn(HI-4)*.0068)]+[tuple(V3(SPc[i])+spn(i)*.0068) for i in range(HI-22,30,-22)]+[(.084,0,-.0105),(.072,0,-.0165),(.058,0,-.0175)]
IN=[(-.215,0,-.043),(-.10,0,-.0165),(-.045,0,-.0135),(VX-.002,0,-.0135)]; OUT=[(VX,0,.013),(.018,0,.0120),(.036,0,.0085),(DX,0,.0062),(.066,0,.0030),(.080,0,-.0002)]; OR=[.0130,.0115,.0085,.0042,.0070,.0092]
def body(cut,par):
    s=Sol(['nred','ninn','nsec']); s.add(tube_([(-.205,0,-.0405),(-.16,0,-.029),(-.10,0,-.0165),(-.05,0,-.010),(0,0,-.002),(.05,0,0),(.074,0,-.0005)],[.0195,.0205,.0195,.0230,.0285,.0230,.0165],70)); s.add(cyl_(VX,0,-.036,.040,.0290,64,.004)); s.add(cyl_(DX,0,-.041,.004,.0275,64,.003)); s.add(cyl_(DX,0,-.074,-.036,.0125,48,.002)); s.add(cyl_(VX,0,-.052,-.030,.0105,40,.002))
    s.sub(tube_(IN,[.0125]*4,40)); s.sub(cyl_(VX,0,-.0245,-.0035,.0195)); s.sub(cyl_(VX,0,-.006,.0045,.0125)); s.sub(cyl_(VX,0,.0025,.0330,.0215)); s.sub(tube_(OUT,OR,60)); s.sub(cyl_(DX,0,-.013,.0040,.0021,24)); s.sub(cyl_(DX,0,-.0335,-.0115,.0225)); s.sub(cyl_(DX,0,-.050,-.032,.0045,32)); s.sub(cyl_(DX,0,-.090,-.0465,.0080,32)); s.sub(cyl_(VX,0,-.060,-.020,.0034,24))
    if cut: s.cut((0,-.25,0),(1,.5,1))
    return s.done(par,.6)
def spout(cut,par):
    s=Sol(['spst','ninn','spsec']); s.add(P_().tube('steel',[SPc[i] for i in range(2,200,3)]+[SPc[199]],.0107,40)); s.add(P_().tube('steel',[(.0655,0,0),(.079,0,-.0003)],.0135,40)); s.sub(P_().tube('steel',[(.060,0,0)]+[SPc[i] for i in range(2,200,3)]+[tuple(TIP+TD*.004)],.0093,40)); q=V3(SPc[HI]); s.sub(P_().tube('steel',[tuple(q+spn(HI)*.004),tuple(q+spn(HI)*.02)],.00165,20))
    if cut: s.cut((0,-.2503,0),(1,.5,1))
    return s.done(par,.6)
def airtube(cut,par):
    P,_=resample(AIR[2:],[1]*(len(AIR)-2),90); s=Sol(['pinb','ninn','spsec']); s.add(P_().tube('steel',P[2:],.0026,20)); s.sub(P_().tube('steel',[tuple(V3(P[0])*2-V3(P[1]))]+[tuple(q) for q in P[1:]]+[tuple(V3(P[-1])+V3((-.003,0,0)))],.0018,20))
    if cut: s.cut((0,-.2506,0),(1,.5,1))
    return s.done(par,.7)
NA=V3(SPc[118]); ND=(TIP-NA).normalized(); NK=[NA-ND*.012,TIP+ND*.035,TIP+ND*.060+V3((.004,0,-.035)),TIP+ND*.066+V3((.004,0,-.12)),TIP+ND*.066+V3((.004,0,-.30))]
sm('neckw',(.60,.63,.68),.35,coat=.2); sm('neckin',(.30,.33,.38),.5); sm('paintb',(.02,.10,.42),.22,.35,coat=1.)
class Neck:
    """the car's filler pipe, cut open, with a rising fuel level"""
    def __init__(s,par):
        s.par=par; P=[tuple(q) for q in NK]; x=Sol(['neckw','neckin','nsec']); x.add(tube_(P,[.0310,.0300,.0290,.0290,.0290],70)); x.add(P_().tube('steel',[tuple(NA-ND*.0135),tuple(NA-ND*.0085)],.040,48)); q=[tuple(NA-ND*.03)]+P[1:-1]+[tuple(V3(P[-1])+V3((0,0,-.02)))]; x.sub(tube_(q,[.0275]*5,70)); x.cut((0,-.2504,0),(2,.5,2)); s.o=x.done(par,.6); s.q=q; s.f=None
        s.bub=Dots('foam',.0013,170,2,par); r=np.random.default_rng(5); s.rb=r.uniform(0,1,(170,4))
    def level(s,z,t=0.,tilt=0.):
        if s.f: d=s.f.data; bpy.data.objects.remove(s.f); bpy.data.meshes.remove(d); s.f=None
        if z is None: s.bub.set(np.full((170,3),-99.)); return
        x=Sol(['fuelv']*3); x.add(tube_(s.q,[.0273]*5,60)); x.cut((0,-.25+.0008,0),(2,.5,2),0); c=P_().rbox('fuelv',(TIP.x,0,z+.5),(2,2,1.),0,1,Matrix.Rotation(tilt,3,'Y')); c.v=[(a,b,e-math.sin(tilt)*0) for a,b,e in c.v]; x.op('DIFFERENCE',c,0); s.f=x.done(s.par,.6)
        P,_=resample(s.q,[1]*5,200); i=int(np.argmin(np.abs(P[:,2]-z))); cx=P[i,0]; w=.0265/max(.35,abs(np.gradient(P,axis=0)[i,2])/np.linalg.norm(np.gradient(P,axis=0)[i])); r=s.rb; a=r[:,0]*pi; q=np.sqrt(r[:,1]); life=(r[:,2]+t*(.5+r[:,3]))%1; s.bub.set(np.stack([cx+w*q*np.cos(a),.0260*q*np.sin(a)+.001,z-.010*(1-life)**2*(r[:,3]>.5)+.0004*np.sin(t*9+r[:,0]*30)-math.tan(tilt)*w*q*np.cos(a)],1))
sm('foam',(1.,.86,.55),.15,coat=.6)
class Noz:
    def __init__(s,cut=True,loc=(0,0,0),rot=(0,0,0),fluid=True):
        s.e=empty(loc,rot); s.cut=cut; e=s.e; s.b=body(cut,e); s.s=spout(cut,e); s.a=airtube(cut,e)
        p=P_(); p.lathe('rub',[(.0060,.0000),(.0165,.0000),(.0170,.0008),(.0170,.0034),(.0165,.0042),(.0060,.0042)],48); p.lathe('pinb',[(0,.0042),(.0125,.0042),(.0125,.0062),(.005,.0062),(.005,.012),(0,.012)],48); p.lathe('pinb',[(0,-.0555),(.0030,-.0555),(.0030,.001),(0,.001)],24); s.v=ob(p.make('valve'),par=e); s.sp=Tube('spst',.0009,160,e)
        # rubber disk (a grid so that it can bend), pin, balls, plunger
        s.nr,s.na=14,64; V=[];F=[]
        for k in(0,1):
            for i in range(s.nr+1):
                for j in range(s.na): V.append((0,0,0))
        q=lambda k,i,j:(k*(s.nr+1)+i)*s.na+j%s.na
        for i in range(s.nr):
            for j in range(s.na): F+=[(q(0,i,j),q(0,i+1,j),q(0,i+1,j+1),q(0,i,j+1)),(q(1,i,j),q(1,i,j+1),q(1,i+1,j+1),q(1,i+1,j))]
        s.d=ob(P_().add(V,F,'grn').make('disk'),par=e); p=P_(); p.lathe('pinb',[(0,.0016),(.0085,.0016),(.0085,-.0004),(.0026,-.0008),(.0026,-.0180),(.0038,-.0195),(.0038,-.0265),(0,-.0265)],32); s.pin=ob(p.make('pin'),par=e); s.dsp=Tube('spst',.0006,110,e)
        s.balls=[ob(P_().lathe('spst',[(.0030*math.sin(a),-.0030*math.cos(a)) for a in np.linspace(0,pi,14)],24).make('ball'),par=e) for _ in range(2)]
        p=P_(); p.lathe('spst',[(.0050,0),(.0076,0),(.0076,-.0300),(.0050,-.0320),(0,-.0320),(0,-.0200),(.0050,-.0200)],40); s.pl=ob(p.make('plunger',True),par=e)
        # lever: hinge at the plunger foot, runs back under the handle
        p=P_(); L=[(0,0,0),(-.030,0,.004),(-.057,0,.004),(-.100,0,-.016),(-.165,0,-.047),(-.225,0,-.079)]; P,_=resample(L,[1]*6,40); V=[];F=[]
        for i,c in enumerate(P):
            w=.0085; h=.0022; V+=[(c[0],-w,c[2]-h),(c[0],w,c[2]-h),(c[0],w,c[2]+h),(c[0],-w,c[2]+h)]
        for i in range(39): F+=[(4*i+a,4*i+(a+1)%4,4*i+4+(a+1)%4,4*i+4+a) for a in range(4)]
        F+=[(3,2,1,0),(156,157,158,159)]; p.add(V,F,'spst',False); s.lv=ob(p.make('lever',True),par=e); b=s.lv.modifiers.new('b','BEVEL'); b.width=.0012; b.segments=3
        p=P_(); G,_=resample([(.062,0,-.052),(.052,0,-.098),(.010,0,-.112),(-.07,0,-.112),(-.150,0,-.110),(-.196,0,-.085),(-.200,0,-.050)],[1]*7,60); p.tube('blk',G,.0042,14); s.g=ob(p.make('guard'),par=e)
        p=P_(); p.tube('rub',[(-.200,0,-.0395),(-.232,0,-.0478)],.0215,40); H,_=resample([(-.225,0,-.046),(-.30,0,-.075),(-.36,.0,-.16),(-.37,0,-.32),(-.36,0,-.62)],[1]*5,60); p.tube('rub',H,.0165,28); s.h=ob(p.make('hose'),par=e)
        s.fl=s.ar=None
        if fluid:
            R=IN+[(VX,0,-.004),(VX,0,.004)]+OUT[1:]+[tuple(SPc[i]) for i in range(20,200,25)]+[tuple(TIP)]+[tuple(q) for q in NK[1:]]; rr=[.0115]*4+[.0110,.0110]+[.010,.0078,.0037,.0062,.0082]+[.0062]*8+[.0060,.0052,.0060,.0075,.0085]
            s.fl=Flow(R,rr,620,1,.84); s.fd=Dots('fuel',.0019,620,3,e); s.ax=Flow(AIR+[(DX+.001,0,-.0150),(DX,0,-.008),(DX,0,.003)],[.0130,.0040,.0014]+[.0013]*(len(AIR)-4)+[.0016]+[.0030,.0014,.0013],90,2,.7,vexp=.5); s.ad=Dots('airb',.00115,90,2,e)
            x=Sol(['fuelv']*3); x.add(tube_([(a,b,c) for a,b,c in IN],[.0123]*4,40)); x.add(cyl_(VX,0,-.0243,-.0037,.0193)); x.cut((0,-.25+.0006,0),(1,.5,1),0); s.fu=x.done(e); x=Sol(['fuelv']*3); x.add(cyl_(VX,0,.0027,.0328,.0213)); x.add(tube_(OUT,[r-.0002 for r in OR],60)); x.add(P_().tube('steel',[(.066,0,0)]+[SPc[i] for i in range(4,200,5)],.0090,32)); x.cut((0,-.25+.0006,0),(1,.5,1),0); s.fw=x.done(e)
        s.set()
    def set(s,open_=1.,suck=0.,drop=0.,x=0.,air=None,flow=1.,squeeze=1.,aflow=1.):
        """open_: valve lift; suck: disk pulled up; drop: latch released; x: flow distance"""
        lift=.0085*open_; s.v.location=(VX,0,.0045+lift); spring_(s.sp,(VX,0,.0110+lift),(VX,0,.0325),.0095,6)
        z0=-.0225+.0065*suck; V=[]
        for k in(0,1):
            for i in range(s.nr+1):
                r=.0224*i/s.nr; u=max(0,1-((r-.0085)/(.0224-.0085) if r>.0085 else 0)); h=-.0225+(z0+.0225)*smooth(u)+.0016*math.sin(pi*min(1,max(0,(r-.0085)/.0139)))*(1-2*suck)*(1 if r>.0085 else 0)+(.0006 if k else -.0006)
                for j in range(s.na): a=2*pi*j/s.na; V.append((DX+r*math.cos(a),r*math.sin(a),h))
        s.d.data.vertices.foreach_set('co',np.array(V,np.float32).ravel()); s.d.data.update(); s.pin.location=(DX,0,z0+.0004); spring_(s.dsp,(DX,0,z0+.002),(DX,0,-.0118),.0058,5)
        dz=-.0125*drop; bi=.0065-.0034*min(1,drop*3); bz=-.0475+dz*0.6
        for b,sg in zip(s.balls,(-1,1)): b.location=(DX+sg*bi,-.0002,bz)
        s.pl.location=(DX,0,-.0490+dz); H=V3((DX,0,-.0830+dz)); s.lv.location=H; cz=-.0555+.0045+lift; a=math.atan2(cz-.0022-.004-H.z,.057); s.lv.rotation_euler=(0,a*(1),0)
        if s.fl:
            s.fd.set(s.fl.at(x) if flow>0 else np.full((s.fl.ph.size,3),-99.)); s.ad.set(s.ax.at((x if air is None else air)) if aflow>0 else np.full((90,3),-99.)); s.fw.hide_render=flow<=0
