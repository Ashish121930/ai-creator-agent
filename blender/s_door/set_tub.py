"""bathtub drain and its plug, cut open"""
env('studio_small_03_1k',.8,1.0,(.030,.110,.34),(.006,.018,.075)); area((.35,-.6,.6),(0,0,0),.35,5.,(1,.96,.9)); area((-.5,-.3,.3),(0,0,0),.3,3.2,(.5,.72,1)); area((.2,.5,.4),(0,0,0),.3,3.,(1,.8,.6))
sm('tubw',(.74,.75,.76),.10,coat=1.); sm('tubs',(.50,.54,.60),.5); sm('plg',(.02,.021,.024),.5,nor='plastic_n',ns=20,nst=.2); sm('wat',(.03,.30,.85),.05,alpha=.46,coat=1.,emit=(.02,.25,.9,.10))
s=Sol(['tubw','spst','tubs']); s.add(P_().rbox('steel',(0,0,-.012),(.50,.40,.024),.004,2)); s.add(cyl_(0,0,-.10,-.01,.030,56)); s.sub(P_().lathe('steel',[(0,-.12),(.0215,-.12),(.0215,-.030),(.0262,-.002),(.0290,.01),(0,.01)],56)); s.cut((0,-.25,0),(1,.5,1)); s.done(None,.5)
PG=empty(); p=P_(); p.lathe('plg',[(0,-.030),(.0208,-.030),(.0220,-.029),(.0258,-.003),(.0258,.001),(.0315,.002),(.0320,.006),(.0300,.0085),(.008,.0095),(0,.0095)],56); p.lathe('spst',[(0,.013),(.003,.013),(.003,.009)],16); R_=np.linspace(0,2*pi,30); p.tube('spst',[(.0045*math.cos(a),0,.0155+.0045*math.sin(a)) for a in R_],.0009,8,False); ob(p.make('plug'),par=PG); CH=Dots('spst',.0017,60,3)
x=Sol(['wat']*3); x.add(P_().rbox('steel',(0,0,.060),(.498,.398,.118),0,1)); x.sub(cyl_(0,0,-.01,.0088,.0318,48),0); x.cut((0,-.25+.0006,0),(1,.5,1),0); x.done(None,.6)
AR=[ob(P_().lathe('arr',[(0,0),(.0085,.0125),(.0038,.0125),(.0038,.034),(0,.034)],28).make('a')) for _ in range(3)]
cam_=lambda c,r,az,el,lens,t=0,fs=None,a=1.: view(orbit(c,r,az,el)+hand(t,.12*a*r),c,lens,fs,r)
def d2(t,x,u):
    y=.0015*max(0,math.sin((t-28.7)*9))*(t>28.7); PG.location=(0,0,y); a=np.linspace(0,1,60)[:,None]; g=smooth((t-28.55)/.3); A0=np.array([0,-.001,.0195+y]); B=np.array([.05-.03*g,-.004,.17]); P=A0*(1-a)+B*a+np.array([.016*(1-g),0,-.022*(1-g)])*np.sin(a*pi); CH.set(P)
    for i,o in enumerate(AR): s=max(0,min(1.12,bump(t,27.3+.12*i,11,8))); hide([o],s<=.02); o.scale=(s,)*3; o.location=((i-1)*.021,-.006,.0125-.002*math.sin(t*6))
    k=smooth(u); cam_(V3((0,0,.012)),.40-.08*k,-.50+.38*k,.20,52,t)
ANIM['d2']=d2
