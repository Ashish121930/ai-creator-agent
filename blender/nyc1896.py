"""1896 Lower East Side rooftops, night. 100% procedural miniature, Cycles.
python scene.py --frames 1,96 --w 960 --spp 32 --out prev"""
import bpy, math, random, argparse, os, sys, numpy as np
from mathutils import Vector, Matrix, Euler
ap=argparse.ArgumentParser(); ap.add_argument('--frames',default='1'); ap.add_argument('--w',type=int,default=960)
ap.add_argument('--spp',type=int,default=32); ap.add_argument('--out',default='prev'); ap.add_argument('--threads',type=int,default=0); ap.add_argument('--save',default='')
A=ap.parse_args(sys.argv[1:]); FPS=24; N=216
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; R=random.Random(1896)
FOG=(0.027,0.034,0.056)
# ---------- materials
def mat(name): 
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); return m,nt
def finish(nt,shader,fog=1.0):
    n=nt.nodes; l=nt.links; cam=n.new('ShaderNodeCameraData'); mp=n.new('ShaderNodeMapRange'); mp.inputs[1].default_value=26; mp.inputs[2].default_value=300; mp.inputs[3].default_value=0; mp.inputs[4].default_value=.72*fog
    l.new(cam.outputs['View Distance'],mp.inputs[0]); lp=n.new('ShaderNodeLightPath'); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(mp.outputs[0],mu.inputs[0]); l.new(lp.outputs['Is Camera Ray'],mu.inputs[1])
    em=n.new('ShaderNodeEmission'); em.inputs[0].default_value=(*FOG,1); mx=n.new('ShaderNodeMixShader'); l.new(mu.outputs[0],mx.inputs[0]); l.new(shader,mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2])
    o=n.new('ShaderNodeOutputMaterial'); l.new(mx.outputs[0],o.inputs[0])
def pbr(name,col=None,rough=.8,noise=.25,nscale=3.0,bump=.02,bscale=40,brick=False,metal=0,sss=0,stripe=None):
    m,nt=mat(name); n=nt.nodes; l=nt.links; b=n.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.03,.012,.006)
    geo=n.new('ShaderNodeNewGeometry'); at=n.new('ShaderNodeAttribute'); at.attribute_name='tint'; base=at.outputs['Color']
    if brick:
        sp=n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['Position'],sp.inputs[0]); sn=n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['True Normal'],sn.inputs[0]); ab=n.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; l.new(sn.outputs[0],ab.inputs[0]); gt=n.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.5; l.new(ab.outputs[0],gt.inputs[0])
        mxf=n.new('ShaderNodeMix'); mxf.data_type='FLOAT'; l.new(gt.outputs[0],mxf.inputs[0]); l.new(sp.outputs[0],mxf.inputs[2]); l.new(sp.outputs[1],mxf.inputs[3])
        cb=n.new('ShaderNodeCombineXYZ'); l.new(mxf.outputs[0],cb.inputs[0]); l.new(sp.outputs[2],cb.inputs[1])
        bt=n.new('ShaderNodeTexBrick'); bt.inputs['Scale'].default_value=1; bt.inputs['Brick Width'].default_value=.34; bt.inputs['Row Height'].default_value=.115; bt.inputs['Mortar Size'].default_value=.012; bt.inputs['Mortar Smooth'].default_value=.3
        bt.inputs['Color1'].default_value=(1.25,1.18,1.12,1); bt.inputs['Color2'].default_value=(.62,.58,.56,1); bt.inputs['Mortar'].default_value=(.75,.8,.82,1); l.new(cb.outputs[0],bt.inputs['Vector'])
        mm=n.new('ShaderNodeMix'); mm.data_type='RGBA'; mm.blend_type='MULTIPLY'; mm.inputs[0].default_value=1; l.new(base,mm.inputs[6]); l.new(bt.outputs['Color'],mm.inputs[7]); base=mm.outputs[2]
    if stripe:
        uv=n.new('ShaderNodeUVMap'); wv=n.new('ShaderNodeTexWave'); wv.wave_type='BANDS'; wv.bands_direction='X'; wv.inputs['Scale'].default_value=stripe; l.new(uv.outputs[0],wv.inputs[0]); rp=n.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.62; rp.color_ramp.elements[1].position=.7; rp.color_ramp.elements[0].color=(1,1,1,1); rp.color_ramp.elements[1].color=(.35,.42,.6,1); l.new(wv.outputs[1],rp.inputs[0])
        mm=n.new('ShaderNodeMix'); mm.data_type='RGBA'; mm.blend_type='MULTIPLY'; mm.inputs[0].default_value=1; l.new(base,mm.inputs[6]); l.new(rp.outputs[0],mm.inputs[7]); base=mm.outputs[2]
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=nscale; nz.inputs['Detail'].default_value=6; l.new(geo.outputs['Position'],nz.inputs['Vector']); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=1-noise; mr.inputs[4].default_value=1+noise*.6; l.new(nz.outputs[0],mr.inputs[0])
    vm=n.new('ShaderNodeVectorMath'); vm.operation='SCALE'; l.new(base,vm.inputs[0]); l.new(mr.outputs[0],vm.inputs['Scale']); l.new(vm.outputs[0],b.inputs['Base Color'])
    n2=n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=bscale; n2.inputs['Detail'].default_value=3; l.new(geo.outputs['Position'],n2.inputs['Vector']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.45; bp.inputs['Distance'].default_value=bump; l.new(n2.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    finish(nt,b.outputs[0]); return m
def emis(name,col,st):
    m,nt=mat(name); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=st; finish(nt,e.outputs[0],.5); return m,e
M=dict(brick=pbr('brick',brick=True,rough=.88,noise=.35,nscale=.5),stone=pbr('stone',rough=.8,noise=.25,nscale=2),tar=pbr('tar',rough=.72,noise=.5,nscale=.6,bump=.03,bscale=18),
 wood=pbr('wood',rough=.75,noise=.4,nscale=4),iron=pbr('iron',rough=.45,noise=.2,metal=.5),cloth=pbr('cloth',rough=.95,noise=.12,nscale=5,bump=.006,bscale=120),tick=pbr('tick',rough=.95,noise=.1,stripe=9,bump=.004,bscale=120),
 skin=pbr('skin',rough=.55,noise=.12,nscale=20,sss=.25,bump=.003,bscale=60),hair=pbr('hair',rough=.6,noise=.3,nscale=30,bump=.01,bscale=90),ground=pbr('ground',rough=.6,noise=.45,nscale=1.2,bump=.05,bscale=6),glass=pbr('glass',rough=.12,noise=.1))
WIN,WINe=emis('winlit',(1,.34,.07),1.25); GLOBE,GLe=emis('globe',(1,.50,.16),9); FLAME,FLe=emis('flame',(1,.58,.2),40)
M.update(win=WIN,globe=GLOBE,flame=FLAME)
# ---------- geometry batches
class Batch:
    def __init__(s): s.v=[];s.f=[];s.c=[];s.uv=[];s.sm=[]
    def add(s,V,F,col,smooth=False,uv=None):
        o=len(s.v); s.v+= [tuple(p) for p in V]
        for k,f in enumerate(F):
            s.f.append([i+o for i in f]); s.sm.append(smooth); s.c+= [(*col,1)]*len(f); s.uv += [uv[i] for i in f] if uv else [(0,0)]*len(f)
B={}
def bt(m): return B.setdefault(m,Batch())
CF=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(m,c,s,col,rz=0,rot=None):
    x,y,z=[a/2 for a in s]; V=[Vector(p) for p in [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]]
    Q=rot if rot else Matrix.Rotation(rz,3,'Z'); bt(m).add([Q@p+Vector(c) for p in V],CF,col)
def cyl(m,a,b,r,col,r2=None,seg=10,smooth=True,cap=True):
    a=Vector(a);b=Vector(b); r2=r if r2 is None else r2; q=(b-a).to_track_quat('Z','Y').to_matrix(); L=(b-a).length; V=[]
    for z,rr in((0,r),(L,r2)):
        V+=[a+q@Vector((rr*math.cos(2*math.pi*i/seg),rr*math.sin(2*math.pi*i/seg),z)) for i in range(seg)]
    F=[(i,(i+1)%seg,(i+1)%seg+seg,i+seg) for i in range(seg)]; bt(m).add(V,F,col,smooth)
    if cap: bt(m).add(V,[tuple(reversed(range(seg))),tuple(range(seg,2*seg))],col)
def ball(m,c,r,col,s=(1,1,1),rot=None,u=14,v=9):
    V=[];F=[]
    for j in range(v+1):
        for i in range(u):
            t=math.pi*j/v;p=2*math.pi*i/u; q=Vector((r*s[0]*math.sin(t)*math.cos(p),r*s[1]*math.sin(t)*math.sin(p),r*s[2]*math.cos(t))); V.append((rot@q if rot else q)+Vector(c))
    for j in range(v):
        for i in range(u): F.append((j*u+i,(j+1)*u+i,(j+1)*u+(i+1)%u,j*u+(i+1)%u))
    bt(m).add(V,F,col,True)
def limb(m,a,b,r,col,r2=None):
    cyl(m,a,b,r,col,r2,12,True,False); ball(m,a,r,col,u=12,v=6); ball(m,b,r2 or r,col,u=12,v=6)
def jit(c,a=.12): k=1+R.uniform(-a,a); return tuple(max(0,x*k*(1+R.uniform(-a*.3,a*.3))) for x in c)
BR=[(.30,.105,.07),(.36,.15,.095),(.25,.10,.075),(.40,.20,.12),(.28,.13,.10),(.20,.085,.065)]
ST=(.42,.37,.30); IR=(.030,.034,.036); WD=(.17,.105,.06)
ROOFS=[]; LIT=[]; HERO_ON=True
def facade(x,y0,w,H,fl,sg,col,detail=True):
    """windows on wall plane x, facing sg"""
    nW=4; fh=H/fl; trim=jit(ST,.15); paint=jit(R.choice([(.10,.13,.10),(.20,.16,.11),(.26,.24,.19),(.12,.07,.05)]),.1)
    for f in range(fl):
        for i in range(nW):
            yc=y0+w*(i+.5)/nW; zc=f*fh+fh*.54; ww,wh=.98,1.85
            if f==0 and detail: 
                if i in(1,): box('wood',(x+sg*.03,yc,1.25),(.12,1.1,2.5),paint); box('stone',(x+sg*.35,yc,.12),(.7,1.5,.24),trim); continue
            lit=R.random()<(.16 if detail else .10)
            box('win' if lit else 'glass',(x+sg*.012,yc,zc),(.03,ww,wh),(.012,.016,.022))
            for dy in(-ww/2,ww/2): box('wood',(x+sg*.05,yc+dy,zc),(.09,.075,wh+.08),paint)
            for dz in(-wh/2,0,wh/2): box('wood',(x+sg*.05,yc,zc+dz),(.09,ww+.07,.075),paint)
            if detail or R.random()<.5:
                op=R.uniform(0,.7); 
                if lit and op>.2: box('cloth',(x+sg*.034,yc,zc+wh/2-op*.5),(.012,ww-.1,op),(.40,.34,.24))
            box('stone',(x+sg*.10,yc,zc-wh/2-.09),(.24,ww+.34,.13),trim)
            if detail:
                box('stone',(x+sg*.08,yc,zc+wh/2+.15),(.20,ww+.38,.24),trim); box('stone',(x+sg*.12,yc,zc+wh/2+.30),(.30,ww+.5,.07),trim)
                if R.random()<.10: box('cloth',(x+sg*.16,yc,zc-wh/2-.35),(.05,.75,.75),jit((.42,.36,.30)))
            else: box('stone',(x+sg*.05,yc,zc+wh/2+.10),(.12,ww+.2,.14),trim)
    if detail:
        box('stone',(x+sg*.10,y0+w/2,fh*1.0+.05),(.24,w-.06,.22),trim)
        cc=jit(R.choice([(.13,.16,.12),(.19,.13,.09),(.30,.27,.21)]),.1)
        box('wood',(x+sg*.18,y0+w/2,H-.05),(.42,w-.04,.75),cc); box('wood',(x+sg*.42,y0+w/2,H+.36),(.92,w+.02,.14),cc); box('wood',(x+sg*.36,y0+w/2,H+.24),(.74,w-.02,.12),cc)
        k=int(w/.62)
        for i in range(k): box('wood',(x+sg*.40,y0+w*(i+.5)/k,H+.02),(.42,.13,.34),cc)
def fire_escape(x,y0,w,H,fl,sg):
    fh=H/fl; yA,yB=y0+w*.27,y0+w*.98-w*.0
    for f in range(1,fl):
        z=f*fh+.35; d=1.15; xc=x+sg*(d/2+.05)
        for k in range(9): box('iron',(x+sg*(.12+k*.125),(yA+yB)/2,z),(.055,yB-yA,.03),IR)
        for y in np.linspace(yA,yB,4): box('iron',(xc,y,z-.03),(d,.05,.06),IR)
        for hz in(.5,.95):
            box('iron',(x+sg*(d+.05),(yA+yB)/2,z+hz),(.035,yB-yA,.035),IR)
            for y in(yA,yB): box('iron',(xc,y,z+hz),(d,.035,.035),IR)
        for y in np.arange(yA,yB+.01,.19): box('iron',(x+sg*(d+.05),y,z+.48),(.022,.022,.95),IR)
        if f<fl-1:
            a=Vector((x+sg*.75,yA+.5,z)); b=Vector((x+sg*.75,yB-1.1,z+fh))
            for dx in(-.28,.28): cyl('iron',a+Vector((dx,0,0)),b+Vector((dx,0,0)),.028,IR,seg=5)
            for i in range(1,11): box('iron',a.lerp(b,i/11),(.56,.17,.022),IR)
        if R.random()<.8: sleeper(x+sg*.62,R.uniform(yA+1.2,yB-1.2),z+.03,math.pi/2*0+R.choice([0,math.pi]),R.uniform(.72,.95),mat_=False)
SL=[]
CL=[(.50,.44,.34),(.42,.40,.38),(.20,.26,.36),(.36,.14,.11),(.30,.32,.24),(.52,.47,.40),(.40,.30,.20),(.24,.20,.26)]
SK=[(.62,.36,.24),(.55,.31,.20),(.66,.42,.30)]; HR=[(.03,.018,.012),(.09,.045,.02),(.16,.09,.04),(.05,.03,.02),(.22,.20,.18)]
def sleeper(x,y,z,rz,sc=1.0,mat_=True):
    """lying figure, head toward local +Y"""
    Q=Matrix.Rotation(rz,3,'Z'); O=Vector((x,y,z)); P=lambda a,b,c:O+Q@(Vector((a,b,c))*sc)
    top=0.03
    if mat_:
        # soft mattress
        n=9; V=[];F=[];U=[]
        for side in(1,0):
            for j in range(n*2+1):
                for i in range(n+1):
                    u=i/n*2-1;v=j/(2*n)*2-1; e=(1-u**8)*(1-v**14); V.append(P(u*.47,v*.98,(.03+.13*max(0,e)**.4+.012*math.sin(9*v+3*u)) if side else 0)); U.append((u*.5+.5,v))
        k=(n+1)*(2*n+1)
        for j in range(2*n):
            for i in range(n):
                a=j*(n+1)+i; F.append((a,a+1,a+n+2,a+n+1))
        bt('tick').add(V[:k],F,jit((.55,.50,.42)),True,U[:k]); top=.155
    sd=R.choice([-1,1]); skin=R.choice(SK); hair=R.choice(HR); child=sc<.8
    # pillow
    V=[];F=[];n=10
    for j in range(n+1):
        for i in range(n+1):
            u=i/n*2-1;v=j/n*2-1; e=max(0,(1-u**4)*(1-v**4))**.5; V.append(P(u*.31,.74+v*.19,top+.13*e-.035*math.exp(-((u)**2+v*v)*5)))
    for j in range(n):
        for i in range(n): a=j*(n+1)+i; F.append((a,a+1,a+n+2,a+n+1))
    bt('cloth').add(V,F,jit((.60,.56,.48),.08),True)
    hr=.125 if child else .115
    hz=top+.17; HQ=Q@Matrix.Rotation(sd*R.uniform(.5,1.1),3,'Y')
    ball('skin',P(0,.72,hz),hr*sc,skin,(.86,1.14,.98),HQ,18,12); ball('hair',P(-sd*.012,.765,hz-.012),hr*1.09*sc,hair,(.92,1.05,.96),HQ,18,12)
    ball('skin',P(0,.72,hz)+HQ@(Vector((0,-.02,hr*.98))*sc),.024*sc,skin,(.8,1.2,1),HQ,8,6)
    for s_ in(-1,1):
        for q in range(5):
            a0=-.9+q*.36;a1=a0+.36; e=lambda a:P(0,.72,hz)+HQ@(Vector((s_*.043*(hr/.115)+.019*math.sin(a),.012-.007*math.cos(a),hr*.945))*sc); cyl('hair',e(a0),e(a1),.0032*sc,(.03,.015,.01),seg=4)
        ball('skin',P(0,.72,hz)+HQ@(Vector((s_*hr*.86,.0,0))*sc),.026*sc,skin,(.5,1.2,.9),HQ,8,6)
    ball('skin',P(0,.72,hz)+HQ@(Vector((0,-.062,hr*.90))*sc),.017*sc,(.50,.20,.16),(1.35,.42,.5),HQ,8,6)
    if R.random()<.35: ball('hair',P(sd*.05,.86,hz-.05),.06*sc,hair)
    # shoulders / nightshirt
    ns=jit((.62,.58,.50),.08); ball('cloth',P(0,.46,top+.12),.2*sc,ns,(1.12,.9,.66),Q)
    # arm over blanket
    a=P(sd*.21,.44,top+.17); b=P(sd*.27,.16,top+.20); c=P(sd*.05,.05,top+.285); limb('cloth',a,b,.058*sc,ns,.05*sc); limb('skin',b,c,.04*sc,skin,.034*sc); ball('skin',c,.047*sc,skin,(1,1.2,.6),Q)
    # blanket heightfield
    nx,ny=26,40; col=jit(R.choice(CL),.15); ph=R.uniform(0,9); kn=R.uniform(-.1,.1); bend=R.choice([0,0,.16])*sd; ed=R.uniform(.40,.50); V=[];F=[];U=[]
    for j in range(ny+1):
        v=j/ny; yy=.36-v*1.46
        for i in range(nx+1):
            u=i/nx*2-1; cx=bend*math.sin(max(0,min(1,(v-.1)/.8))*math.pi); X=u*.60
            wd=(.235 if v<.35 else .20-.05*(v-.35)); hh=.20*(1-.35*v)+(.05*math.exp(-((v-.93)/.05)**2))+(.09 if bend else 0)*math.exp(-((v-.5)/.14)**2)
            h=hh*math.exp(-(abs(X-cx)/wd)**2.6); wr=.012*math.sin(17*X+9*v+ph)*math.sin(11*v+ph*2+5*X)+.010*math.sin(31*v+7*X+ph)
            edge=max(0,(abs(X)-ed)/(.60-ed)); zt=top+.030+h+wr*(.4+h*3); zz=zt*(1-edge**1.5)+.012*edge+ (.0 if mat_ else 0)
            if v>.985: zz=.012
            V.append(P(X*(1-.10*edge),yy,max(.01,zz))); U.append((u,v))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; F.append((a,a+nx+1,a+nx+2,a+1))
    bt('cloth').add(V,F,col,True); 
def sitter(x,y,z,rz,fan=False):
    Q=Matrix.Rotation(rz,3,'Z');O=Vector((x,y,z));P=lambda a,b,c:O+Q@Vector((a,b,c)); skin=R.choice(SK);shirt=(.60,.55,.46);tr=(.10,.085,.075)
    limb('cloth',P(0,0,.16),P(0,.10,.62),.17,shirt,.15); limb('cloth',P(-.15,.09,.60),P(.15,.09,.60),.085,shirt)
    for s in(-1,1):
        limb('cloth',P(s*.09,0,.12),P(s*.15,-.42,.42),.085,tr,.065); limb('cloth',P(s*.15,-.42,.42),P(s*.14,-.62,.05),.062,tr,.045); ball('hair',P(s*.14,-.70,.04),.06,(.05,.03,.02),(.8,1.7,.7),Q)
        if s==-1 or not fan: limb('cloth',P(s*.21,.08,.58),P(s*.24,-.16,.40),.055,shirt,.045); limb('skin',P(s*.24,-.16,.40),P(s*.13,-.38,.46),.038,skin,.032); ball('skin',P(s*.12,-.40,.46),.045,skin)
    for s in(-.05,.05): cyl('hair',P(s*1.9,.0,.68),P(s*1.9,-.05,.24),.012,(.12,.06,.03),seg=5)
    limb('skin',P(0,.08,.68),P(0,.06,.78),.05,skin); ball('skin',P(0,.04,.89),.115,skin,(.86,.98,1.14),Q,18,12); ball('hair',P(0,.065,.925),.122,(.05,.03,.02),(.9,.95,1.0),Q,18,12); ball('skin',P(0,-.075,.88),.022,skin); ball('hair',P(0,-.062,.845),.035,(.05,.03,.02),(1.2,.5,.4),Q)
    return Q,O,skin,shirt
# ---------- rooftop props
def tank(x,y,z,s=1):
    for a in range(4):
        an=math.pi/4+a*math.pi/2; bx,by=x+1.05*s*math.cos(an),y+1.05*s*math.sin(an); cyl('wood',(bx*1.0,by,z),(bx,by,z+2.1*s),.085,WD,seg=6)
        an2=an+math.pi/2; cyl('wood',(bx,by,z+.2),(x+1.05*s*math.cos(an2),y+1.05*s*math.sin(an2),z+1.9*s),.04,WD,seg=5)
    box('wood',(x,y,z+2.14*s),(2.5*s,2.5*s,.12),WD); n=26; r=1.16*s;h=2.3*s;z0=z+2.2*s
    for i in range(n):
        a=2*math.pi*i/n; box('wood',(x+r*math.cos(a),y+r*math.sin(a),z0+h/2),(.07,2*math.pi*r/n*.95,h),jit((.21,.125,.07),.28),rz=a)
    cyl('wood',(x,y,z0+.05),(x,y,z0+h-.05),r*.96,(.06,.035,.02),seg=20)
    for k in(.12,.38,.64,.90):
        for i in range(n): a=2*math.pi*i/n; box('iron',(x+(r+.045)*math.cos(a),y+(r+.045)*math.sin(a),z0+h*k),(.02,2*math.pi*r/n*1.08,.055),IR,rz=a)
    cyl('wood',(x,y,z0+h),(x,y,z0+h+.95*s),r*1.13,(.12,.085,.06),r2=.05,seg=18,smooth=False)
def chimney(x,y,z,col):
    h=R.uniform(1.5,2.3); w=R.uniform(.7,1.0); d=R.uniform(1.1,1.9); box('brick',(x,y,z+h/2),(w,d,h),col); box('brick',(x,y,z+h-.12),(w+.16,d+.16,.16),col); box('stone',(x,y,z+h+.03),(w+.10,d+.10,.08),ST)
    for i in range(2 if d<1.5 else 3): yy=y+(i-.5*(1 if d<1.5 else 2))*.48; cyl('stone',(x,yy,z+h),(x,yy,z+h+.42),.13,(.34,.15,.09),r2=.105,seg=12)
def bulkhead(x,y,z,col):
    box('wood',(x,y,z+1.15),(1.7,2.4,2.3),jit((.22,.17,.12))); box('tar',(x,y,z+2.36),(1.95,2.65,.12),(.05,.05,.055)); box('wood',(x+.87,y,z+.98),(.05,.85,1.9),(.09,.11,.09)); 
    for i in range(8): box('wood',(x+.86,y-1.05+i*.3,z+1.15),(.02,.03,2.25),(.10,.075,.05))
def skylight(x,y,z):
    box('wood',(x,y,z+.2),(1.5,1.9,.4),(.16,.15,.13)); rot=Matrix.Rotation(.45,3,'Y'); box('glass',(x+.35,y,z+.55),(.85,1.8,.04),(.05,.07,.09),rot=rot); box('glass',(x-.35,y,z+.55),(.85,1.8,.04),(.05,.07,.09),rot=Matrix.Rotation(-.45,3,'Y'))
LINES=[]
def building(x0,x1,y0,w,fl,front,detail,rooflife):
    H=fl*3.35+R.uniform(-.25,.35); col=jit(R.choice(BR),.15); xc=(x0+x1)/2; box('brick',(xc,y0+w/2,H/2),(x1-x0,w-.03,H),col)
    fx=x1 if front>0 else x0; bx=x0 if front>0 else x1
    facade(fx,y0,w,H,fl,front,col,detail); facade(bx,y0,w,H,fl,-front,col,False)
    p=.62; t=.26
    box('tar',(xc,y0+w/2,H+.03),(x1-x0-.1,w-.1,.08),jit((.060,.060,.066),.2))
    for yy in(y0+t/2,y0+w-t/2-.03): box('brick',(xc,yy,H+p/2),(x1-x0,t,p),col); box('stone',(xc,yy,H+p+.03),(x1-x0+.05,t+.08,.07),jit(ST))
    for xx in(x0+t/2,x1-t/2): box('brick',(xx,y0+w/2,H+p/2),(t,w-.03,p),col); box('stone',(xx,y0+w/2,H+p+.03),(t+.08,w,.07),jit(ST))
    if detail: fire_escape(fx,y0,w,H,fl,front)
    z=H+.07
    for i in range(R.randint(2,4)): box('tar',(R.uniform(x0+2,x1-2),R.uniform(y0+1.5,y0+w-1.5),z+.006),(R.uniform(1,3),R.uniform(1,2.2),.012),jit((.045,.045,.052),.4),rz=R.uniform(-.1,.1))
    occ=[]
    def free(x,y,r):
        if not(x0+r*.8+.3<x<x1-r*.8-.3 and y0+r*.6+.3<y<y0+w-r*.6-.3): return False
        if any((x-a)**2+(y-b)**2<(r+c)**2 for a,b,c in occ): return False
        occ.append((x,y,r)); return True
    sgn=front
    cx=bx+sgn*R.uniform(1.2,2.2); cy=y0+R.choice([1.3,w-1.3]); chimney(cx,cy,z,col); occ.append((cx,cy,1.0))
    cx=fx-sgn*(9.5 if abs(y0-(-22+6*7.6))<.1 and front>0 else R.uniform(5,8)); cy=y0+R.choice([.95,w-.95]); chimney(cx,cy,z,col); occ.append((cx,cy,.95))
    bxx=xc-sgn*R.uniform(1.5,3); byy=y0+R.choice([2.0,w-2.0]); bulkhead(bxx,byy,z,col); occ.append((bxx,byy,1.45))
    if R.random()<.42: tx,ty=bx+sgn*4.4,y0+w/2; tank(tx,ty,z,R.uniform(.85,1.1)); occ.append((tx,ty,1.7))
    elif R.random()<.6: tx,ty=bx+sgn*5,y0+w/2; skylight(tx,ty,z); occ.append((tx,ty,1.2))
    ROOFS.append((x0,x1,y0,w,z,rooflife))
    hero=HERO_ON and front>0 and detail and abs(y0-(-22+6*W))<.1
    if hero:
        occ[:]=[o for o in occ]; occ.append((-11.4,y0+3.6,3.3))
        R2=R.getstate(); R.seed(77)
        sleeper(-12.55,y0+3.75,z,.10,1.05); sleeper(-11.55,y0+3.55,z,-.05,.70); sleeper(-10.75,y0+3.9,z,-.12,1.0); sleeper(-13.6,y0+3.3,z,.2,.82)
        R.setstate(R2)
    if rooflife:
        for k in range(int(75*rooflife)):
            x,y=R.uniform(x0+1,x1-1),R.uniform(y0+1,y0+w-1); sc=R.choice([1,1,1.05,.95,.72,.66,.8])
            if free(x,y,.62*sc+.05):
                sleeper(x,y,z,R.choice([0,0,math.pi/2,math.pi,-math.pi/2])+R.uniform(-.18,.18),sc)
                if R.random()<.45 and free(x+.95,y+R.uniform(-.1,.1),.42): sleeper(x+.95,y,z,occ and R.uniform(-.1,.1),R.choice([.62,.7,.95]))
        for k in range(3):
            x,y=R.uniform(x0+1,x1-1),R.uniform(y0+1,y0+w-1)
            if free(x,y,.25): cyl('wood',(x,y,z),(x,y,z+.33),.16,WD,r2=.19,seg=12)
    return H,z
PH={}
W=7.6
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
def btower(x,y):
    for dx in(-9,0,9): box('stone',(x+dx,y,42),(4.2,9,84),(.24,.21,.18))
    box('stone',(x,y,80),(24,10,9),(.24,.21,.18)); box('stone',(x,y,30),(24,9.4,3),(.24,.21,.18)); box('stone',(x,y,86),(26,11,2.4),(.27,.24,.2))
for bx in(-60,95): btower(bx,372)
for z0 in(-1,1):
    for k in range(40):
        a=k/40;b=(k+1)/40; f=lambda t:(-60+155*t,372+z0*4,84-50*(1-(2*t-1)**2)); cyl('iron',f(a),f(b),.32,IR,seg=5)
        if k%2: q=f(a); cyl('iron',q,(q[0],q[1],31),.08,IR,seg=4)
box('iron',(17,372,30),(420,9,1.6),(.05,.05,.05))
# street
box('ground',(0,150,-.1),(700,700,.2),(.030,.029,.032))
for sd in(-1,1): box('stone',(sd*6.0,60,.10),(3.0,230,.2),(.20,.19,.18))
RR=random.Random(5)
for r_ in range(640):
    for c_ in range(25):
        x=-4.32+c_*.36; y=-32+r_*.27+(.135 if c_%2 else 0); box('stone',(x,y,.0+RR.uniform(-.006,.006)),(.335,.25,.06),jit((.085,.083,.090),.22))
LAMPS=[]
def lamp(x,y):
    cyl('iron',(x,y,.2),(x,y,.7),.15,IR,r2=.09); cyl('iron',(x,y,.7),(x,y,3.6),.055,IR); box('iron',(x,y,3.35),(.06,.8,.05),IR); cyl('globe',(x,y,3.68),(x,y,4.2),.12,(1,1,1),r2=.2,seg=6,smooth=False)
    cyl('iron',(x,y,4.2),(x,y,4.48),.27,IR,r2=.04,seg=6,smooth=False)
    for a in range(6): an=a*math.pi/3; cyl('iron',(x+.13*math.cos(an),y+.13*math.sin(an),3.66),(x+.215*math.cos(an),y+.215*math.sin(an),4.2),.014,IR,seg=4)
    ld=bpy.data.lights.new('L','POINT'); ld.color=(1,.52,.20); ld.energy=560; ld.shadow_soft_size=.18; o=bpy.data.objects.new('L',ld); o.location=(x-.0,y,4.02); S.collection.objects.link(o); LAMPS.append((ld,560,R.uniform(0,99)))
    LAMPPOS.append((x,y))
LAMPPOS=[]
for i in range(-1,8):
    lamp(-4.9,2+i*15); lamp(4.9,9+i*15)
def wagon(x,y,rz):
    Q=Matrix.Rotation(rz,3,'Z');P=lambda a,b,c:Vector((x,y,0))+Q@Vector((a,b,c)); box('wood',P(0,0,1.0),(1.5,2.9,.12),WD,rz)
    for s in(-1,1):
        box('wood',P(s*.74,0,1.3),(.06,2.9,.5),(.13,.16,.12),rz)
        for yy,r in((-1.0,.55),(1.0,.45)):
            for k in range(16): a=2*math.pi*k/16;b=a+2*math.pi/16; cyl('wood',P(s*.86,yy+r*math.cos(a),r+r*math.sin(a)+.05),P(s*.86,yy+r*math.cos(b),r+r*math.sin(b)+.05),.04,WD,seg=5)
            for k in range(8): a=math.pi*k/4; cyl('wood',P(s*.86,yy,r+.05),P(s*.86,yy+r*math.cos(a),r+r*math.sin(a)+.05),.022,WD,seg=4)
    for k in range(6): cyl('wood',P(R.uniform(-.5,.5),R.uniform(-1.2,1.2),1.06),P(0,0,1.06)+Q@Vector((R.uniform(-.5,.5),R.uniform(-1.2,1.2),.6)),.2,WD,seg=10)
wagon(-3.4,20,.03); wagon(3.3,42,3.1); wagon(-3.3,63,0)
# ---------- hero roof extras: lantern group on roof 5
hy,hz=PH[6]; 
Q,O,skin,shirt=sitter(-9.75,hy+2.55,hz,-1.15,fan=True)
def lantern(x,y,z,e=26):
    cyl('iron',(x,y,z),(x,y,z+.05),.1,IR); cyl('flame',(x,y,z+.09),(x,y,z+.19),.022,(1,1,1),r2=.004,seg=8); cyl('iron',(x,y,z+.27),(x,y,z+.36),.085,IR,r2=.03)
    for a in range(4): an=a*math.pi/2+.4; cyl('iron',(x+.085*math.cos(an),y+.085*math.sin(an),z+.04),(x+.085*math.cos(an),y+.085*math.sin(an),z+.28),.008,IR,seg=4)
    for k in range(8): a=math.pi*k/8;b=math.pi*(k+1)/8; cyl('iron',(x+.09*math.cos(a),y,z+.33+.13*math.sin(a)),(x+.09*math.cos(b),y,z+.33+.13*math.sin(b)),.007,IR,seg=4)
    ld=bpy.data.lights.new('T','POINT'); ld.color=(1,.50,.18); ld.energy=e; ld.shadow_soft_size=.05; o=bpy.data.objects.new('T',ld); o.location=(x,y,z+.17); S.collection.objects.link(o); LAMPS.append((ld,e,R.uniform(0,99)))
lantern(-11.12,hy+2.2,hz,17)
for i,dx in((3,-15),(4,-11),(5,-20),(7,-13),(8,-17),(9,-11),(10,-19),(11,-12),(13,-15),(2,-18)): yy,zz=PH[i]; lantern(dx,yy+W/2+R.uniform(-1,1),zz,52)
for (x0,x1,y0,w,z,rl) in ROOFS:
    if (x0>0 or x0<-36) and rl and R.random()<.5: lantern(R.uniform(x0+3,x1-3),y0+w/2+R.uniform(-1.5,1.5),z,45)
# ---------- build meshes
def emit(name,b,m):
    me=bpy.data.meshes.new(name); me.from_pydata(b.v,[],b.f); me.polygons.foreach_set('use_smooth',b.sm); ca=me.color_attributes.new('tint','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.array(b.c,dtype=np.float32).ravel()); uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',np.array(b.uv,dtype=np.float32).ravel()); me.materials.append(m); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); return o
STATIC=B; 
for k,b in B.items(): emit(k,b,M[k])
print('faces',sum(len(b.f) for b in B.values()),flush=True)
# animated: laundry + fan arm
CLOTHS=[]
def line(x0,x1,y,z,seed):
    global B; r=random.Random(seed); B={}
    for x in(x0,x1): cyl('wood',(x,y,z),(x,y,z+2.25),.055,WD,seg=7); box('wood',(x,y,z+2.15),(.05,.8,.06),WD)
    sag=lambda x:z+2.15-.16*(1-((2*(x-x0)/(x1-x0))-1)**2)
    pts=np.linspace(x0,x1,14)
    for a,b in zip(pts[:-1],pts[1:]): cyl('cloth',(a,y,sag(a)),(b,y,sag(b)),.012,(.45,.4,.32),seg=4)
    for k,b in B.items(): emit('ln',b,M[k])
    x=x0+.3
    while x<x1-.8:
        w=r.uniform(.55,1.35); h=r.uniform(.7,1.35)
        if x+w>x1-.2: break
        nx,ny=16,14; me=bpy.data.meshes.new('c'); V=[(x+w*i/nx,y,sag(x+w*i/nx)-h*j/ny) for j in range(ny+1) for i in range(nx+1)]; F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); col=jit(r.choice([(.68,.65,.58),(.66,.62,.55),(.50,.55,.60),(.58,.40,.33),(.62,.56,.42)]),.08)
        ca=me.color_attributes.new('tint','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.tile(np.array([*col,1],dtype=np.float32),len(me.loops))); me.materials.append(M['cloth']); o=bpy.data.objects.new('c',me); S.collection.objects.link(o); CLOTHS.append((me,np.array(V,dtype=np.float32),y,h,sag,r.uniform(0,9),nx,ny)); x+=w+r.uniform(.05,.3)
line(-25,-16.5,PH[6][0]+W-1.3,PH[6][1],3); line(-21,-10,PH[8][0]+1.4,PH[8][1],7); line(-25,-14,PH[10][0]+4,PH[10][1],9); line(-24,-17,PH[3][0]+5.4,PH[3][1],12)
B={}; fp=O+Q@Vector((.21,.08,.58)); el=Vector((.05,-.26,-.10)); 
limb('cloth',(0,0,0),el,.055,shirt,.045); limb('skin',el,el+Vector((-.13,-.12,.17)),.038,skin,.032); hd=el+Vector((-.13,-.12,.17)); ball('skin',hd,.045,skin)
rot=Matrix.Rotation(.5,3,'Z')
for k in range(9): a=-.95+k*1.9/9; box('cloth',hd+Vector((-.02+.17*math.sin(a),-.0,.10+.15*math.cos(a))),(.075,.008,.22),(.62,.52,.34),rot=Matrix.Rotation(a,3,'Y'))
FAN=bpy.data.objects.new('fan',None); S.collection.objects.link(FAN); FAN.location=fp; FAN.rotation_euler=(0,0,-1.15)
for k,b in B.items(): o=emit('fan',b,M[k]); o.parent=FAN
# ---------- light, world, camera
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); n=nt.nodes; tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); rp=n.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=0; e[0].color=(.050,.066,.105,1); e[1].position=.45; e[1].color=(.014,.022,.048,1); nt.links.new(sp.outputs[2],rp.inputs[0]); bg=n.new('ShaderNodeBackground'); bg.inputs[1].default_value=1.25; nt.links.new(rp.outputs[0],bg.inputs[0]); o=n.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],o.inputs[0])
su=bpy.data.lights.new('moon','SUN'); su.color=(.66,.78,1); su.energy=1.1; su.angle=.035; so=bpy.data.objects.new('moon',su); so.rotation_euler=(math.radians(52),0,math.radians(158)); S.collection.objects.link(so)
cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); S.collection.objects.link(cam); S.camera=cam; cd.lens=34; cd.dof.use_dof=True; cd.dof.aperture_fstop=.35; cd.clip_end=900
KEY=[(0,(-10.9,PH[6][0]-.9,hz+2.15),(-11.55,PH[6][0]+3.7,hz+.35)),(.5,(-10.6,PH[6][0]-6.5,hz+5.0),(-11.3,PH[7][0]+2,hz+.0)),(1,(-8.6,PH[6][0]-19,hz+14.5),(-6.2,PH[14][0],hz-6.0))]
def lerpkey(u,i):
    p=[Vector(k[i]) for k in KEY]; a=p[0].lerp(p[1],u);b=p[1].lerp(p[2],u); return a.lerp(b,u)
def pose(f):
    t=(f-1)/FPS; u=(f-1)/(N-1); u=.5*u+.5*(u*u*(3-2*u)); c=lerpkey(u,1); tg=lerpkey(u,2); c+=Vector((.03*math.sin(t*.9),.0,.03*math.sin(t*1.3+1))); cam.location=c; cam.rotation_euler=(tg-c).to_track_quat('-Z','Y').to_euler(); cd.dof.focus_distance=(tg-c).length*(1.0-.35*u)
    for ld,e0,ph in LAMPS: ld.energy=e0*(1+.07*math.sin(t*7.3+ph)+.05*math.sin(t*13.1+ph*2)+.04*math.sin(t*23+ph))
    FLe.inputs[1].default_value=40*(1+.12*math.sin(t*11)); 
    for me,V0,y,h,sag,ph,nx,ny in CLOTHS:
        V=V0.copy(); top=np.array([sag(x) for x in V[:,0]]); d=np.clip((top-V[:,2])/h,0,1); sw=.16+.10*math.sin(t*1.05+ph)+.05*math.sin(t*2.3+ph); V[:,1]=y+d**1.4*sw+d*.05*np.sin(V[:,0]*6+t*2.2+ph)+.035*np.sin(V[:,0]*13+ph)*(.3+d); V[:,2]+=d*d*.05; me.vertices.foreach_set('co',V.ravel()); me.update()
    FAN.rotation_euler=(.22*math.sin(t*5.2),0,-1.15+.20*math.sin(t*5.2+.4))
r=S.render; r.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=A.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=1; c.sample_clamp_indirect=3; c.caustics_reflective=False; c.use_light_tree=True; r.use_persistent_data=True
r.resolution_x=A.w; r.resolution_y=A.w*9//16; r.image_settings.file_format='PNG'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=1.65
if A.threads: r.threads_mode='FIXED'; r.threads=A.threads
os.makedirs(A.out,exist_ok=True)
fr=[]
for p in A.frames.split(','):
    if '-' in p: a,b=p.split('-'); fr+=range(int(a),int(b)+1)
    else: fr.append(int(p))
import time
for f in fr:
    t0=time.time(); pose(f); r.filepath=os.path.abspath(f'{A.out}/f{f:04d}.png'); bpy.ops.render.render(write_still=True); print('frame',f,round(time.time()-t0,1),'s',flush=True)
