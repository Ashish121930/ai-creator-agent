exec(open(DIR9+'/../l_diver/set_body.py').read().split('def gas(')[0]); HW=[]; hide([GD.o,VS,HR]+[o for o,_ in FAT+JG]); hide(OD.o and [OD.o]); os.environ['TMB']='40'; EXPO=-.05
sm('wall9',(.55,.85,1.),.03,alpha=.10,coat=1.,emit=(.25,.6,1,.22)); WF=mix_fade(MT['wall9']); AB=Dots('gdot',.011,1500,1); aq=np.random.default_rng(8).uniform(-1,1,(1500,4)); SH_=[ob(P_().lathe('wall9',[(math.sin(q),-math.cos(q)) for q in L_(0,pi,60)],90).make('sw')) for _ in range(3)]; em('earg',(1,.35,.08),2.4); em('lred',(1,.12,.05),1.6); sm('watb',(.05,.35,.95),.2,alpha=.75,coat=.6,emit=(.02,.25,1,.5)); LIMB=[]; LFR=mix_fade(MT['lung9']); LB=[q for q in MT['lung9'].node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; LB.inputs['Emission Color'].default_value=(1,.08,.03,1)
for sd in('Left','Right'):
    for A_,B_,r0,r1 in((sd+'Arm',sd+'ForeArm',.040,.033),(sd+'ForeArm',sd+'Hand',.032,.022),(sd+'UpLeg',sd+'Leg',.068,.048),(sd+'Leg',sd+'Foot',.046,.030)): a0,a1=J(A_),J(B_); LIMB.append(ob(P_().tube('watb',[tuple(a0+(a1-a0)*q) for q in L_(.06,.94,16)],[r0+(r1-r0)*q for q in L_(0,1,16)],18).make('lm')))
EAR=[ob(P_().tube('earg',[(.024*math.cos(a),0,.030*math.sin(a)) for a in L_(0,2*pi,30)],.006,8,False).make('er')) for _ in range(6)]; T4=[text3(s,mt,.12,.008,None,(0,0,0),(pi/2,0,0),al) for s,mt,al in(('WATER','airb_' if False else 'wtx','LEFT'),('LUNGS: AIR','gold','LEFT'),('EARS: AIR','gold','LEFT'))]
CTR=np.array([-3.4,-.4,.9])
def wave(t,fr,on=True,gap=.35,span=14.):
    """fr = distance of the first front from the centre"""
    for i,o in enumerate(SH_): r=fr-gap*i; hide([o],not on or r<.05); o.location=CTR; o.scale=(max(.01,r),)*3
    if not on: AB.set(np.full((1500,3),-99.)); return
    a=aq; X=np.stack([-3.2+6.4*(a[:,0]*.5+.5),.45+1.*a[:,1],1.05+1.35*a[:,2]],1)+.02*np.sin(t*3+a[:,:3]*20); d=np.linalg.norm(X-CTR,axis=1); u_=(X-CTR)/d[:,None]; push=np.where(d<fr,np.minimum(.75,(fr-d)*.0+.55*np.exp(-((fr-d)/.55))),0); q=np.where(d<fr,1,0); X=X+u_*(push*0+q*.62*np.exp(-np.maximum(0,fr-d)/.9))[:,None]; AB.set(X)
def base(t,lung=0.,see=1.): [setattr(o,'scale',((1+.03*math.sin(t*2)),)*3) for o in LG]; LB.inputs['Emission Strength'].default_value=lung; hide(EAR+T4+LIMB); XF.default_value=.12; hide(HW)
def cam(t,c,r,az,el,lens,amp=2.): view(orbit(c,r,az,el)+hand(t,amp),V3(c),lens)
def d2(t,x,u): base(t); WF.default_value=.9; f=.4+2.55*smooth((t-69.8)/4.6); wave(t,f,t>69.6,.12); q=smooth(u); cam(t,(-.55+.35*q,0,1.12),4.7-.5*q,.28-.35*q,.05,37)
ANIM['d2']=d2
def d3(t,x,u): base(t,1.2*smooth((t-77.4)/.5)); WF.default_value=.9; wave(t,2.95+1.6*smooth((t-75.4)/3.6),True,.12); q=smooth(u); cam(t,(-.15,0,1.18),4.0-.5*q,-.05-.15*q,.04,38)
ANIM['d3']=d3
def d4(t,x,u):
    base(t); wave(t,0,False); k=max(0,min(1.05,bump(t,80.3,9,7))); hide(LIMB,k<.03); T4[0].location=(.62,-.15,.62); s=max(0,min(1.1,bump(t,80.9,10,7))); hide([T4[0]],s<.02); T4[0].scale=(max(.01,s),)*3; q=smooth(u); cam(t,(.12,0,1.0),4.0-.2*q,.15-.2*q,.04,38)
ANIM['d4']=d4
def d5(t,x,u):
    base(t,1.5*smooth((t-84.6)/.5)*(.75+.25*math.sin(t*7))); wave(t,0,False); e=smooth((t-86.3)/.3); hd=J('Head')
    for i,o in enumerate(EAR): sd=(-1,1)[i%2]; f=((t*1.3+(i//2)/3)%1); hide([o],e<.02); o.location=hd+[sd*(.085+.10*f),-.0,.055]; o.rotation_euler=(0,0,pi/2); o.scale=(e*(.6+1.1*f),)*3
    for j,(c,t0) in enumerate((((.42,-.15,1.25),85.0),((.32,-.15,1.62),86.4))): s=max(0,min(1.1,bump(t,t0,10,7))); hide([T4[j+1]],s<.02); T4[j+1].location=c; T4[j+1].scale=(max(.01,s*.85),)*3
    q=smooth(u); cam(t,(.16,0,1.36),2.7-.3*q,-.12+.22*q,.03,38)
ANIM['d5']=d5
