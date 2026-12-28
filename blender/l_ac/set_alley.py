"""the back alleys"""
sky((.10,.28,.62),(.80,.78,.70),.7,rot=1.2+pi); EXPO=.7; SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=3.2; SUN.color=(1,.88,.70); SUN.angle=.012; so=ob(SUN); so.rotation_euler=(.50,.35,.3); FC=(.62,.56,.46); p=P_(); r=random.Random(5); p.rbox('cobl',(0,14,-.1),(5.4,46,.2),0,1)
for s in(-1,1):
    for i in range(6):
        y=-3+6.2*i; h=14+r.uniform(-1,1.5); p.rbox(('brk1','brk3','brk2')[(i+(s>0))%3],(s*(2.7+2.5),y,h/2),(5,6.15,h),0,1)
        for f in range(4):
            for k in(-1.6,1.4): z=1.75+3.0*f; g='gln'; p.rbox(g,(s*2.69,y+k,z),(.05,.95,1.5),0,1); [p.rbox('whtp',(s*2.65,y+k+d,z),(.07,.07,1.56),.01,1) for d in(-.48,0,.48)]; [p.rbox('whtp',(s*2.65,y+k,z+d),(.07,1.02,.07),.01,1) for d in(-.75,0,.75)]; p.rbox('limes',(s*2.62,y+k,z-.83),(.2,1.2,.09),.01,1)
        p.rbox('brst',(s*2.35,y-3.0+.0,.14),(.7,1.4,.28),.01,1); p.lathe('wodm',[(0,0),(.24,0),(.29,.35),(.25,.72),(0,.72)],20,Matrix.Translation((s*2.2,y+2.4,0)))
for i in range(9):
    y=1.5+2.7*i; z=4.6+1.1*(i%3); p.tube('lin9',[(-2.7+5.4*j/16,y,z-.25*(1-((j-8)/8)**2)) for j in range(17)],.010,5); [p.rbox(('lin9','blu9','red9','grn9')[(i+j)%4],(-2.1+.72*j,y,z-.62-.10*(1-((j-3)/3)**2)),(.55,.02,.85),.01,1) for j in range(7) if r.random()<.72]
p.rbox('brk2',(0,37,8),(9,4,16),0,1); ob(p.make('al')); fogify(['brk1','brk2','brk3','limes','cobl'],14,48,FC,.75); area((-1.6,-2.8,3),(0,2,1),1.4,90,(1,.92,.80)); area((1.8,6.5,3.4),(0,3.5,1),1.4,80,(1,.92,.80)); CM=Man('cop',0); F=Man('father',None,True); K=Man('kid0'); K2=Man('girl'); W=Man('mother',None); p=P_(); p.rbox('wodl',(1.65,5.4,.22),(.52,.46,.44),.01,1); q=P_(); q.rbox('icem',(0,0,0),(.40,.30,.22),.03,3); ICE=ob(q.make('i')); ICE.location=(1.62,5.35,.56); ob(p.make('bx'))
def c4(t,x,u):
    CM.walk('07_01',x+.3,.05,-1.9,0,pi,speed=.72,lk=(-.25*smooth((x-1.8)/.8),0)); h=np.array(CM.a.Pw[CM.a.I['Hips']]); F.act(t,(1.62,5.95,0),.0,L=np.array([1.80,5.55,.86]),R=np.array([1.46,5.52,1.02+.09*abs(math.sin(t*4))]),lean=.42,crouch=.10,lk=(0,.3),seed=4); K.act(t,(1.0,5.2,0),.9,lk=(.2,.2),seed=5); K2.act(t,(.72,5.75,0),1.0,lk=(.1,.15),seed=6); W.act(t,(-1.75,7.3,0),.5,lk=(.1,0),seed=7); q=smooth(u); cu((-1.0+.3*q,h[1]-3.4+.2*q,1.95),(.35+.25*q,h[1]+3.,1.22),30,t,5)
ANIM['c4']=c4
