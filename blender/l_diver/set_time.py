"""day tiles, clocks and the stay meter"""
env('studio_small_03_1k',.75,1.0,*BG); EXPO=-.15; studio(1.); sm('til',(.80,.81,.82),.35,coat=.4); sm('tilr',(.72,.045,.03),.35,coat=.4); sm('ink',(.015,.02,.045),.5); em('gold',(1,.68,.04),1.3); sm('wtx',(.85,.88,.92),.4,emit=(.7,.8,.9,.35)); sm('rimm',(.10,.12,.16),.3,.5,coat=.5); sm('grn',(.05,.55,.16),.35,coat=.4,emit=(.02,.6,.1,.3)); sm('barb',(.05,.09,.18),.5); em('barf',(.25,.75,1.),1.4)
def tile(tx,sub='DAY'):
    e=empty(); p=P_(); p.rbox('til',(0,0,0),(.74,.09,.86),.045,3); p.rbox('tilr',(0,-.004,.32),(.742,.092,.225),.045,3); [p.tube('spst',[(s*.2,-.02,.40),(s*.2,-.02,.50),(s*.2,.03,.50),(s*.2,.03,.40)],.013,8) for s in(-1,1)]; ob(p.make('tile'),par=e); text3(tx,'ink',.50,.006,e,(0,-.049,-.105),(pi/2,0,0)); text3(sub,'wtx',.15,.004,e,(0,-.053,.315),(pi/2,0,0)); return e
TL=[tile(str(i+1)) for i in range(4)]
class Clock:
    def __init__(s,R=.62):
        s.e=empty(); p=P_(); p.lathe('rimm',[(0,-.07),(R,-.07),(R+.05,-.03),(R+.05,.04),(R,.06),(R-.03,.03)],72,Matrix.Rotation(pi/2,4,'X')); p.lathe('til',[(0,.028),(R-.028,.028)],72,Matrix.Rotation(pi/2,4,'X'))
        for i in range(60): a=2*pi*i/60; b=i%5==0; p.rbox('ink',((R-.10)*math.sin(a),-.031,(R-.10)*math.cos(a)),(.022 if b else .008,.004,.085 if b else .035),0,1,Matrix.Rotation(a,3,'Y'))
        ob(p.make('clk'),par=s.e); s.h=[]
        for L,w,mt,y in((.30,.045,'ink',-.040),(.46,.028,'ink',-.048)): h=empty((0,y,0),par=s.e); q=P_(); q.rbox(mt,(0,0,L/2-.05),(w,.012,L+.10),.004,1); ob(q.make('hd'),par=h); s.h.append(h)
        q=P_(); q.lathe('gold',[(0,.07),(.035,.07),(.035,.02),(0,.02)],20,Matrix.Rotation(pi/2,4,'X')); ob(q.make('pin'),par=s.e); s.w=ob(bpy.data.meshes.new('wd'),par=s.e)
    def set(s,hours,wedge=None,mt='gold'):
        s.h[0].rotation_euler=(0,2*pi*hours/12,0); s.h[1].rotation_euler=(0,2*pi*hours,0); p=P_()
        if wedge and wedge>.01: a=L_(0,min(2*pi,wedge),max(3,int(wedge*12))); R=.40; V=[(0,-.0335,0)]+[(R*math.sin(q),-.0335,R*math.cos(q)) for q in a]; p.add(V,[(0,k+1,k+2) for k in range(len(a)-1)],mt,False)
        old=s.w.data; s.w.data=p.make('wd') if wedge and wedge>.01 else bpy.data.meshes.new('wd'); bpy.data.meshes.remove(old)
CK=[Clock(),Clock()]; TX={}
def txt(k,s,mt='wtx',size=.2): 
    if k not in TX: TX[k]=text3(s,mt,size,.012,None,(0,0,0),(pi/2,0,0))
    return TX[k]
txt('6h','6 HOURS DOWN','gold',.20); txt('4d','4 DAYS UP','wtx',.20); txt('12','12 h','gold',.26); txt('18','18 h','gold',.26); txt('1x','ONE DIVE','wtx',.15); txt('2x','SEVERAL DIVES','wtx',.15); txt('s1','STAY 1 DAY','wtx',.19); txt('s2','STAY 28 DAYS','wtx',.19); txt('u1','4 DAYS UP','gold',.19); txt('u2','4 DAYS UP','gold',.19); txt('hh','30+ MINUTES','gold',.17)
RUL=[]; 
def bar(L,mt,h=.13): return ob(P_().rbox(mt,(L/2,0,0),(L,.08,h),.03,2).make('bar'))
BR=[bar(1.,'gold'),bar(1.,'barf'),bar(1.,'gold'),bar(1.,'barf')]; 
def off(): hide(TL+[c.e for c in CK]+list(TX.values())+BR)
def put(o,loc,s=1.): hide([o],s<.02); o.location=loc; o.scale=(max(.01,s),)*3
def cu(a,b,lens,t,amp=2.): view(V3(a)+hand(t,amp),V3(b),lens)
def days(t,t0,dt,z=0.,s0=1.,x0=0.):
    for i,e in enumerate(TL): s=max(0,min(1.12,bump(t,t0+dt*i,10,7))); hide([e],s<.02); e.scale=(max(.01,s)*s0,)*3; e.location=(x0+(i-1.5)*.90*s0,0,z); e.rotation_euler=(.25*(1-min(1,s)),0,-.10+.06*math.sin(t*1.2+i))
def a5(t,x,u): off(); days(t,7.95,.42); q=smooth(u); cu((.55-.55*q,-4.7+.3*q,.35),(0,0,.02),36,t)
ANIM['a5']=a5
def c5(t,x,u):
    off(); lp=smooth((t-63.9)/.5); put(CK[0].e,(-1.42*lp,0,.30-.0*lp),1.-.22*lp); CK[0].e.rotation_euler=(0,0,.18*math.sin(t*.7)); h=max(0,min(6,(t-64.0)/1.1*6)); CK[0].set(9+h,2*pi*h/12) if t>64 else CK[0].set(9+.1*x); 
    if t>64.3: put(TX['6h'],(-1.42,-.05,-.62),bump(t,64.35,10,7))
    if t>65.6: days(t,65.7,.20,.30,.60,.95); put(TX['4d'],(.95,-.05,-.62),bump(t,66.2,10,7))
    q=smooth(u); cu((.3-.3*q,-5.0,.35),(0,0,.0),36,t)
ANIM['c5']=c5
def c7(t,x,u):
    off(); g=smooth((t-75.8)/.7); g2=smooth((t-76.9)/1.3); s1=smooth((t-78.7)/.7)
    for i,(y,w,kt,ku,lab) in enumerate(((.55,.28,'s1','u1',0),(-.42,2.55,'s2','u2',1))): v=(g,g2)[i]; hide([BR[2*i]],v<.02); BR[2*i].location=(-2.,0,y); BR[2*i].scale=(max(.01,w*v),1,1.25); hide([BR[2*i+1]],s1<.02); BR[2*i+1].location=(-2.+w+.04,0,y); BR[2*i+1].scale=(max(.01,1.1*s1),1,1.25); put(TX[kt],(-2.+(.80 if i==0 else .90),-.03,y+.30),bump(t,(75.9,77.1)[i],10,7)); s1>.5 and put(TX[ku],(-2.+w+.72,-.03,y-.30),bump(t,79.1,10,7))
    q=smooth(u); cu((.25-.25*q,-5.0,.25),(-.05,0,.05),36,t)
ANIM['c7']=c7
def h4(t,x,u): off(); put(CK[0].e,(0,0,.12),1.15); m=30*smooth(x/2.6); CK[0].e.rotation_euler=(0,0,.12*math.sin(t)); CK[0].set(4+m/60,2*pi*m/60,'tilr'); put(TX['hh'],(0,-.05,-.88),bump(t,197.1,10,7)); q=smooth(u); cu((-.4+.4*q,-4.3+.2*q,.2),(0,0,-.06),36,t)
ANIM['h4']=h4
def l4(t,x,u):
    off(); h=12*smooth((t-341.8)/1.6); k=smooth((t-344.5)/.4); put(CK[0].e,(-.95*k,0,.28),1.-.12*k); CK[0].e.rotation_euler=(0,0,.10*math.sin(t)); CK[0].set(8+(h if t>341.8 else .15*x),2*pi*h/12); put(TX['12'],(-.95*k,-.05,-.58),bump(t,342.6,10,7)); put(TX['1x'],(-.95*k,-.05,-.82),bump(t,343.2,10,7))
    if k>.02: h2=18*smooth((t-344.75)/.9); put(CK[1].e,(.95,0,.28),.88*k); CK[1].set(8+h2,min(2*pi*.999,2*pi*h2/12)); put(TX['18'],(.95,-.05,-.58),bump(t,345.0,10,7)); put(TX['2x'],(.95,-.05,-.82),bump(t,345.3,10,7))
    q=smooth(u); cu((.3-.3*q,-4.6,.2),(0,0,-.06),36,t)
ANIM['l4']=l4
