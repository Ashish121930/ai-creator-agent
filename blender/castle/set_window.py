# one window: glass was a fortune, so: dark, or snow
EXPO=1.35; blocks('wst',.72,.36,.014); WW,Z0,Z1,DP=1.10,.95,2.75,1.35
def arch(x): return Z1-.45+.45*(1-min(1,abs(x)/(WW/2))**2.2)**.6
for a,b in((-4,-WW/2),(WW/2,4)): box('wst',((a+b)/2,DP/2,2),(b-a,DP,4.4),STN)
box('wst',(0,DP/2,Z0/2-.1),(WW,DP,Z0+.2),STN); box('stone',(0,-.03,Z0+.02),(WW+.26,.22,.10),(.33,.305,.27))
n=24; xs=np.linspace(-WW/2,WW/2,n+1)
for a,b in zip(xs[:-1],xs[1:]): za,zb=arch(a),arch(b); bt('wst').add([Vector(v) for v in((a,0,za),(b,0,zb),(b,DP,zb),(a,DP,za),(a,0,4.2),(b,0,4.2),(b,DP,4.2),(a,DP,4.2))],CF,STN)
for s in(-1,1): # window seats in the thickness of the wall
    box('stone',(s*(WW/2+.02),.70,Z0+.0),(.0,.1,.1),STN)
box('beam',(0,-2,-.05),(8,5,.1),(.13,.085,.05)); box('wst',(-3.6,-2.5,2),(.6,5,4.4),STN); box('wst',(3.6,-2.5,2),(.6,5,4.4),STN)
# leaded glass that slides away
gm,nt=mat('lead'); nn=nt.nodes; b_=nn.new('ShaderNodeBsdfPrincipled'); b_.inputs[0].default_value=(.62,.80,.72,1); b_.inputs['Roughness'].default_value=.14; b_.inputs['Transmission Weight'].default_value=1; b_.inputs['IOR'].default_value=1.12; z=nn.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=9; bp=nn.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.012; ge=nn.new('ShaderNodeTexCoord'); nt.links.new(ge.outputs['Object'],z.inputs[0]); nt.links.new(z.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b_.inputs['Normal']); tr=nn.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.75,.9,.85,1); lp=nn.new('ShaderNodeLightPath'); mx=nn.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); nt.links.new(b_.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); ou=nn.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0],ou.inputs[0]); M['lead']=gm
def pane():
    y=.62; bt('lead').add([Vector(v) for v in [(x,y,Z0+.07) for x in xs]+[(x,y,arch(x)) for x in xs]],[(i,i+1,n+2+i,n+1+i) for i in range(n)],(1,1,1)); p=.185
    for k in range(-14,24):
        for s in(-1,1): # diamonds of lead
            pts=[(x,y-.004,Z0+.07+k*p+s*x*1.35) for x in np.linspace(-WW/2,WW/2,60)]; ok=[q for q in pts if Z0+.07<=q[2]<=arch(q[0])]
            if len(ok)>2: cyl('iron',ok[0],ok[-1],.0065,(.05,.052,.058),seg=6)
    for x in(-WW/2+.02,WW/2-.02,0): cyl('iron',(x,y-.004,Z0+.05),(x,y-.004,arch(x)),.012,(.05,.05,.055),seg=8)
    for z_ in(Z0+.08,Z0+.68,Z0+1.25): cyl('iron',(-WW/2,y-.01,z_),(WW/2,y-.01,z_),.010,(.05,.05,.055),seg=8)
PANE=group(pane)
# shutters: two oak leaves, hinged on the inner edge
def leaf(s):
    def f():
        m=5; w=WW/2
        for i in range(m): x=(i+.5)*w/m; a=x*s*-1; xx=WW/2-x; h=arch(xx)-Z0-.10; box('wood',(-s*x,0,h/2),(w/m-.006,.045,h),jit((.15,.095,.052),.2))
        for z_ in(.28,1.12): box('iron',(-s*w/2,-.030,z_),(w-.06,.012,.05),IR); [ball('iron',(-s*q,-.036,z_),.013,IR,u=8,v=5) for q in(.08,.27,.46)]
        cyl('iron',(-s*(w-.07),-.05,.72),(-s*(w-.07),-.05,.86),.009,IR,seg=8)
    return group(f)
LV=[leaf(-1),leaf(1)]
for s,o in zip((-1,1),LV): o.location=(s*WW/2,.03,Z0+.08)
# candle on the sill
CX,CY=-.36,-.05; cyl('brass',(CX,CY,Z0+.07),(CX,CY,Z0+.085),.05,(.5,.36,.13)); cyl('pil',(CX,CY,Z0+.085),(CX,CY,Z0+.22),.016,(.75,.68,.5)); flush()
FLM=group(lambda:cyl('globe',(0,0,0),(0,0,.045),.0085,(1,1,1),r2=.0015)); FLM.location=(CX,CY,Z0+.225); CL_=light('POINT',(CX,CY-.03,Z0+.27),(0,0,0),5,(1,.55,.22),.02,'cand')
# outside: snow hills, bare trees, a village
def hill(u,v): x,y=u*70,6+(v+1)*60; return (x,y,-7+3.2*math.sin(x*.07+1)*math.cos(y*.05)+.075*(y-6)+1.2*math.sin(x*.19+y*.11))
M['snw']=pbr('snw',rough=.8,noise=.1,nscale=.6,bump=.05,bscale=3,spec=.2); put(grid('hills','snw',hill,90,70,(.60,.70,.82)),(0,0,0)); tr_=random.Random(3)
for i in range(70):
    x,y=tr_.uniform(-28,28),tr_.uniform(24,100); z=hill(x/70,(y-6)/60-1)[2]; h=tr_.uniform(2.5,5); 
    for k in range(4): cyl('wood',(x,y,z+h*(.12+.2*k)),(x,y,z+h*(.45+.2*k)),h*.24*(1-.2*k),(.020,.030,.030),r2=.02,seg=9)
for i in range(5):
    x,y=(-4.5+i*2.3,46+3*math.sin(i*2)); z=hill(x/70,(y-6)/60-1)[2]; box('plaster',(x,y,z+.6),(1.7,1.5,1.4),(.10,.085,.07)); bt('snw').add([Vector(v) for v in((x-1.1,y-1,z+1.2),(x+1.1,y-1,z+1.2),(x,y-1,z+2.2),(x-1.1,y+1,z+1.2),(x+1.1,y+1,z+1.2),(x,y+1,z+2.2))],[(0,1,2),(1,4,5,2),(0,2,5,3)],(.6,.7,.8)); (i%2==0) and box('win',(x,y-.78,z+.7),(.25,.03,.35),(1,1,1))
flush()
OUTS=Snow(9000,(-9,1.7,-3),(9,30,9),(1.6,-1.1,-2.2),r=(.006,.014)); INS=Snow(9500,(-1.7,-4.2,.1),(1.7,.7,2.9),(.35,-3.2,-.55),r=(.0026,.0068),seed=6,shutter=.35); INP=INS.p.copy()
light('SUN',(18,30,32),(0,0,0),2.0,(.50,.67,1),.03); MOON=light('SPOT',(3.4,9.5,9.),(0,.4,1.55),5200,(.40,.60,1),.25,'m'); MOON.data.spot_size=.42; MOON.data.spot_blend=.5; IF_=light('AREA',(1.8,-3.4,2.8),(0,0,1.7),16,(.40,.55,1),1.6); sky((.021,.033,.060),(.010,.016,.032),1.)
HZ=haze((0,-1.0,1.9),(6.6,4.6,4.2),.006,.032); 
TD,TB=6.36,7.14
def s11(t,f):
    HZ.default_value=(-.1*t,.25*max(0,t-TB),-.12*t); OUTS.update(t); up=ease((t-2.45)/.75); PANE.location=(0,0,2.2*up); show(PANE,up<1)
    ang=key(t,(0,1.92),(3.1,1.92),(4.3,1.25),(5.2,1.18),(5.95,1.30))
    if t>=5.95: ang=key(t,(5.95,1.30),(6.10,1.36),(TD,0.)) if t<TD else (.05*math.exp(-(t-TD)*9)*abs(math.sin((t-TD)*30)) if t<TB else 2.0*(1-math.exp(-(t-TB)*9.))*(1+.10*math.exp(-(t-TB)*3)*math.sin((t-TB)*16)))
    for s,o in zip((-1,1),LV): a=ang*(1+.03*s*math.sin(t*1.3)); o.rotation_euler=(0,0,s*a)
    ins=ease((t-3.3)/1.0)*.10 if t<TD else (0 if t<TB else 1.); n=len(INS.p); 
    INS.update(t if t<TB else t*1.0+(t-TB)*.6); keep=np.arange(n)<n*ins; X=np.empty(n*12,np.float32); INS.me.vertices.foreach_get('co',X); X=X.reshape(n,4,3); X[~keep]=X[~keep][:,:1]
    if t>=TB: front=-3.6*(t-TB)*1.35+.5; m=X[:,0,1]<front; X[m]=X[m][:,:1]
    INS.me.vertices.foreach_set('co',X.ravel()); INS.me.update()
    w=max(0,1-(t-TB)/.16) if t>TB else 1.; dr=.0+.3*max(0,min(1,(t-2.9)))*math.sin(t*5)*(t<TD); fl_=(1+.12*math.sin(t*11)+.08*math.sin(t*17))*w; CL_.data.energy=5*fl_; FLM.scale=(1,1,max(.01,(1+.15*math.sin(t*13))*w)); FLM.rotation_euler=(.35*dr+(.9*(1-w)),.2*dr,0); show(FLM,w>.02)
    IF_.data.energy=16 if t<TD else 3+13*ease((t-TB)/.2); u=ease(t/9.7); sk=.012*math.exp(-abs(t-TD)*6)*math.sin(t*70)*(t>TD)+.010*math.exp(-max(0,t-TB)*2.5)*math.sin(t*61)*(t>TB); view(mix3((.62,-2.75,1.62),(.20,-2.10,1.74),u)+Vector((sk,0,sk)),Vector((-.02,.5,1.70+sk)),30,4.,2.7-.5*u,t,.004)
ANIM['s11']=s11
