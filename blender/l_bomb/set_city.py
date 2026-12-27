"""Chelyabinsk, a winter morning; the flash, then the slow wave"""
env('spruit_sunrise_1k',.45,1.2,(.055,.13,.36),(.62,.60,.66)); EXPO=.0; os.environ['TMB']='30'; SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=1.3; SUN.color=(1,.80,.62); SUN.angle=.02; so=ob(SUN); so.rotation_euler=(1.15,.0,.9); FC=(.60,.60,.68)
sm('snow9',(.72,.76,.82),.9,nor='carpet_n',ns=.05,nst=.3); sm('b1',(.50,.46,.40),.85); sm('b2',(.36,.40,.45),.85); sm('b3',(.52,.36,.28),.85); sm('wind',(.05,.07,.10),.15,coat=1.); em('winl',(1,.74,.38),1.8); em('mete',(1,.90,.70),60.); sm('sft',(.75,.88,1.),.02,alpha=.10,coat=1.,emit=(.35,.65,1,.30)); SF=mix_fade(MT['sft']); p=P_(); p.rbox('snow9',(0,0,-1),(9000,9000,2),0,1); r=random.Random(5)
for i in range(-9,10):
    for j in range(-3,16):
        if r.random()<.18 or (abs(i)<1 and j<6): continue
        x,y=i*62+r.uniform(-9,9),j*66+r.uniform(-9,9); w,d=r.uniform(26,46),r.uniform(14,20); h=r.choice((15,15,27,27,36,48)); 
        if r.random()<.4: w,d=d,w
        m=r.choice(('b1','b2','b3','b1')); p.rbox(m,(x,y,h/2),(w,d,h),0,1); p.rbox('snow9',(x,y,h+.4),(w+.8,d+.8,.9),0,1)
        for f in range(int(h/3)):
            z=1.7+3*f; n=int(w/3.4); [p.rbox('winl' if r.random()<.10 else 'wind',(x-w/2+(k+.5)*w/n,y-d/2-.05,z),(1.5,.12,1.6),0,1) for k in range(n)]
            n=int(d/3.4); [p.rbox('wind',(x+s*(w/2+.05),y-d/2+(k+.5)*d/n,z),(.12,1.5,1.6),0,1) for k in range(n) for s in(-1,1)]
ob(p.make('city')); fogify(['b1','b2','b3','wind','snow9','winl'],150,1500,FC,.95); MT_=ob(P_().lathe('mete',[(6*math.sin(q),-6*math.cos(q)) for q in L_(0,pi,20)],24).make('met')); TR=Puffs(130,(.95,.93,.95),1.0); TG=Puffs(60,(1.,.72,.38),5.); tq=np.random.default_rng(3).normal(0,1,(130,4)); FLS=bpy.data.lights.new('fl','SUN'); FLS.energy=0; FLS.color=(1,.95,.86); fo=ob(FLS); fo.rotation_euler=(.75,.35,0); SW=ob(P_().lathe('sft',[(math.sin(q),-math.cos(q)) for q in L_(0,pi,60)],90).make('sw')); P0=np.array([-900.,1500.,640.]); P1=np.array([420.,1150.,250.])
def l1(t,x,u):
    SW.hide_render=True; b=299.95; k=(t-297.2)/(b-297.2); kk=max(0,min(1.12,k)); pos=P0+(P1-P0)*kk; hide([MT_],k<0 or k>1.12); MT_.location=pos; g=1+3.2*math.exp(-((t-b)/.35)**2); MT_.scale=(g,)*3; FLS.energy=.6*max(0,min(1,k*2))*(t<b+.6)+9.*math.exp(-((t-b)/.42)**2); S.view_settings.exposure=EXPO
    f=(np.arange(130)+.5)/130; on=f*1.0<kk; age=np.maximum(0,(kk-f))+max(0,t-b)*.15; Q=P0+(P1-P0)*f[:,None]+tq[:,:3]*(3+16*age[:,None]); TR.set(Q,8+26*age,np.where(on,.55,0),t) if k>0 else TR.off(); f2=np.minimum(1,np.arange(60)/60); Q2=pos-(P1-P0)*(.10*f2)[:,None]+tq[:60,:3]*3; TG.set(Q2,(10*(1-f2)+3)*g**.5,.7*(1-f2)*(k>0)*(k<1.12),t) if 0<k<1.12 else TG.off(); q=smooth(u); cu((-30+30*q,-330,78-6*q),(-60+90*q,900,235),27,t,30)
ANIM['l1']=l1
def l3(t,x,u):
    hide([MT_]); TG.off(); FLS.energy=0; f=(np.arange(130)+.5)/130; Q=P0+(P1-P0)*f[:,None]+tq[:,:3]*24; TR.set(Q,40.,.40,t); r=380+300*max(0,x-.2); SW.hide_render=False; SW.location=P1; SW.scale=(r,)*3; SF.default_value=.9; q=smooth(u); cu((0,-330+20*q,72),(60,900,190),26,t,30)
ANIM['l3']=l3
