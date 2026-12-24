# the whole castle: a great square keep in the snow, and its front opens like a refrigerator
EXPO=1.45; KW,KD_,KH=12.,9.,25.; WT=2.7; IX=KW-WT; IY=KD_-WT; Z1_,Z2_,Z3_=6.2,15.2,21.4
blocks('ks',1.25,.62,.03); ST_=(.30,.285,.26); SN=(.62,.71,.82); M['snk']=pbr('snk',rough=.8,noise=.10,nscale=.35,bump=.06,bscale=2.2,spec=.25)
M['wlit'],_w=emis('wlit',(1,.40,.10),7); q_=lambda *a:[Vector(p) for p in a]
# heat: how far the warmth has soaked into the cut stone (value nodes driven per frame)
def cutmat():
    m,nt=mat('cut'); n=nt.nodes;l=nt.links; b=n.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=.9; g=n.new('ShaderNodeNewGeometry'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'],sp.inputs[0])
    def M_(op,a,b_=None):
        k=n.new('ShaderNodeMath'); k.operation=op
        for i,v in enumerate((a,b_)):
            if v is None: continue
            if isinstance(v,(int,float)): k.inputs[i].default_value=v
            else: l.new(v,k.inputs[i])
        return k.outputs[0]
    dx=M_('SUBTRACT',M_('ABSOLUTE',sp.outputs[0]),IX); dz=M_('MAXIMUM',M_('SUBTRACT',Z1_+.1,sp.outputs[2]),M_('SUBTRACT',sp.outputs[2],Z2_-.5)); dx=M_('MAXIMUM',dx,0.); dz=M_('MAXIMUM',dz,0.); d=M_('SQRT',M_('ADD',M_('MULTIPLY',dx,dx),M_('MULTIPLY',dz,dz)))
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.3; nz.inputs['Detail'].default_value=5; l.new(g.outputs['Position'],nz.inputs[0]); d=M_('ADD',d,M_('MULTIPLY',M_('SUBTRACT',nz.outputs[0],.5),.9))
    fr=n.new('ShaderNodeValue'); st=n.new('ShaderNodeValue'); fr.outputs[0].default_value=-1; st.outputs[0].default_value=0
    mr=n.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; l.new(M_('SUBTRACT',fr.outputs[0],d),mr.inputs[0]); mr.inputs[1].default_value=-.25; mr.inputs[2].default_value=1.2
    fade=M_('POWER',2.718,M_('MULTIPLY',d,-.75)); h=M_('MULTIPLY',mr.outputs[0],fade); rp=n.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=0; e[0].color=(.0,.0,.0,1); e[1].position=1; e[1].color=(1,.42,.10,1); q=e.new(.30); q.color=(.35,.03,.012,1); q=e.new(.62); q.color=(1,.15,.02,1); l.new(h,rp.inputs[0])
    br=n.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=1.1; br.inputs['Row Height'].default_value=.55; br.inputs['Mortar Size'].default_value=.025; br.inputs['Color1'].default_value=(.30,.285,.26,1); br.inputs['Color2'].default_value=(.20,.19,.18,1); br.inputs['Mortar'].default_value=(.10,.10,.10,1); cb=n.new('ShaderNodeCombineXYZ'); l.new(M_('ADD',sp.outputs[0],sp.outputs[1]),cb.inputs[0]); l.new(sp.outputs[2],cb.inputs[1]); l.new(cb.outputs[0],br.inputs[0]); l.new(br.outputs[0],b.inputs['Base Color']); bb=n.new('ShaderNodeMapRange'); bb.inputs[3].default_value=1; bb.inputs[4].default_value=.35; l.new(br.outputs['Fac'],bb.inputs[0]); l.new(rp.outputs[0],b.inputs['Emission Color']); l.new(M_('MULTIPLY',st.outputs[0],bb.outputs[0]),b.inputs['Emission Strength']); kit.finish(nt,b.outputs[0]); M['cut']=m; return fr.outputs[0],st.outputs[0]
HF,HS=cutmat()
# side walls, back wall, floors (cut faces use the heat material)
for s in(-1,1): box('cut',(s*(KW-WT/2),0,KH/2),(WT,2*KD_,KH),ST_); box('ks',(s*(KW+.02),.3,KH/2),(.1,2*KD_-.6,KH),ST_)
box('cut',(0,KD_-WT/2,KH/2),(2*IX,WT,KH),ST_)
for z,h in((Z1_-.35,.8),(Z2_-.1,.8),(Z3_,.7)): box('cut',(0,-WT*.25,z),(2*IX,2*IY+WT*.5+.0,h),ST_)
box('snk',(0,0,Z3_+.40),(2*IX,2*IY+2,.18),SN)
# the two halves of the front, hung on the corners
def slit(x,z,h=1.5,w=.34,lit=0): box('wlit' if lit else 'iron',(x,-.03,z),(w,.10,h),(1,1,1) if lit else (.008,.009,.012)); lit and box('iron',(x,-.09,z),(.05,.03,h),(.02,.02,.02)); [box('stone',(x+s*(w/2+.10),-.03,z),(.16,.14,h+.3),(.36,.34,.31)) for s in(-1,1)]
LITW=[]
gi=random.Random(8); M['ice_']=pbr('ice_',rough=.12,noise=.05,spec=.7,sss=.0)
def door(s):
    def f():
        box('ks',(-s*KW/2,WT/2,KH/2+.2),(KW-.02,WT-.35,KH+.4),ST_); box('cut',(-s*KW/2,WT-.10,KH/2+.2),(KW-.5,.24,KH),ST_)
        for i in range(5): x=-s*(1.3+i*2.35); box('ks',(x,.55,KH+1.0),(1.45,1.1,1.9),ST_); box('snk',(x,.55,KH+2.02),(1.55,1.2,.20),SN)
        box('snk',(-s*KW/2,.6,KH+.42),(KW,1.3,.14),SN)
        for z in(9.6,): [slit(-s*x,z,1.9,.42,s==-1 and x==3.4) for x in(3.4,7.6)]
        for z in(18.2,): [slit(-s*x,z,2.2,.9,s==1 and x==6.4) for x in(2.6,6.4)]
        for z in(3.4,): slit(-s*7.6,z,1.2)
        for x in(.9,5.6,10.2): box('ks',(-s*x,-.22,8.6),(1.1,.5,17.2),ST_); bt('snk').add([Vector(v) for v in((-s*x-.6,-.52,17.2),(-s*x+.6,-.52,17.2),(-s*x+.6,.05,18.1),(-s*x-.6,.05,18.1),(-s*x-.6,.05,17.2),(-s*x+.6,.05,17.2))],[(0,1,2,3),(0,3,4),(1,5,2),(0,4,5,1)],SN); box('ks',(-s*x,-.40,1.1),(1.45,.9,2.2),ST_); box('snk',(-s*x,-.42,2.26),(1.5,.95,.12),SN)
        for z in(6.6,14.4,23.2): box('stone',(-s*KW/2,-.10,z),(KW-.1,.34,.26),(.37,.35,.32)); box('snk',(-s*KW/2,-.13,z+.17),(KW-.1,.40,.10),SN); [cyl('ice_',(-s*q,-.24,z-.12),(-s*q,-.24,z-.12-gi.uniform(.15,.85)*(gi.random()<.8)-.05),.045*gi.uniform(.6,1.4),(.75,.86,.95),r2=.004,seg=6) for q in [gi.uniform(.3,KW-.4) for _ in range(34)]]
        # refrigerator handle: a great iron bar
        cyl('iron',(-s*(KW-1.0),-.75,9.8),(-s*(KW-1.0),-.75,15.6),.16,IR,seg=14); [cyl('iron',(-s*(KW-1.0),-.75,z),(-s*(KW-1.0),.1,z),.13,IR,seg=12) for z in(9.9,15.5)]
    g=group(f); g.location=(s*KW,-KD_,0); return g
DR=[door(-1),door(1)]
# corner towers
for sx in(-1,1):
    for sy in(-1,1):
        x,y=sx*(KW+.9),sy*(KD_+.4 if sy>0 else KD_-1.6); cyl('ks',(x,y,-1),(x,y,KH+3.6),2.3,ST_,seg=36); cyl('ks',(x,y,KH+3.0),(x,y,KH+4.2),2.62,ST_,seg=36); cyl('ks',(x,y,-1),(x,y,3.4),2.95,ST_,r2=2.3,seg=36); [cyl('stone',(x,y,z),(x,y,z+.28),2.42,(.37,.35,.32),seg=36) for z in(7.4,15.2,22.6)]; [cyl('snk',(x,y,z+.28),(x,y,z+.36),2.46,SN,seg=36) for z in(7.4,15.2,22.6)]; cyl('snk',(x,y,KH+4.2),(x,y,KH+4.36),2.5,SN,seg=36); cyl('snk',(x,y,KH+4.5),(x,y,KH+9.4),2.05,SN,r2=.05,seg=24); cyl('iron',(x,y,KH+9.2),(x,y,KH+10.9),.05,IR,seg=6); [box('iron',(x+2.33*math.cos(a),y+2.33*math.sin(a),z),(.14,.20,1.3),(.008,.009,.012),rz=a) for a in(-pi/2,-pi/2-.9*sx,-pi/2+.9*sx) for z in(5.2,12.2,19.)]
        for i in range(9): a=2*pi*i/9; box('ks',(x+2.35*math.cos(a),y+2.35*math.sin(a),KH+4.9),(.55,.95,1.5),ST_,rz=a); box('snk',(x+2.35*math.cos(a),y+2.35*math.sin(a),KH+5.72),(.60,1.0,.16),SN,rz=a)
# gate, drawbridge, moat, ground
GT=group(lambda:[box('wood',(-1.65+i*.55,.0,2.1),(.53,.16,4.2),jit((.12,.075,.042),.2)) for i in range(7)]+[box('iron',(0,-.1,z),(3.9,.06,.20),IR) for z in(.7,2.1,3.5)]); GT.location=(0,-KD_-.12,.6)
for s in(-1,1): box('stone',(s*2.25,-KD_-.18,2.6),(.55,.42,5.2),(.37,.35,.32))
box('stone',(0,-KD_-.18,5.3),(5.05,.42,.6),(.37,.35,.32))
for i in range(15): box('wood',(0,-KD_-.5-i*.62,.45),(3.7,.58,.22),jit((.13,.082,.046),.2)); box('snk',(rr.uniform(-.3,.3),-KD_-.5-i*.62,.58),(2.4+rr.uniform(-.5,.8),.5,.06),SN)
for s in(-1,1): 
    a,b=Vector((s*1.7,-KD_-9.,.55)),Vector((s*1.7,-KD_-.2,6.6))
    for k in range(34): p=a.lerp(b,k/34); q=a.lerp(b,(k+.8)/34); cyl('iron',p,q,.075 if k%2 else .05,IR,seg=6)
box('wat_' if 'wat_' in M else 'glass',(0,-KD_-4.5,-.75),(80,8.6,.1),(.10,.15,.21))
def gr(u,v): x,y=u*130,v*130+20; r_=max(abs(x)/ (KW+4),abs(y)/(KD_+3)); m=0 if y>-KD_-.4 or y<-KD_-8.8 else 1; return (x,y,(-1.6 if m and abs(x)<60 else 0)+.12*math.sin(x*.21+y*.13)+.9*math.sin(x*.045+2)*math.cos(y*.04)*min(1,max(0,(math.hypot(x,y)-32)/30)))
def ground():
    nx,ny=170,220; X=np.linspace(-150,150,nx+1); Y=np.sort(np.r_[np.linspace(-130,150,ny-7),[-KD_-.6,-KD_-.45,-KD_-.44,-KD_-8.6,-KD_-8.7,-KD_-8.71,-KD_-.5,-KD_-8.65]]); V=[(x,y,gr(x/130,(y-20)/130)[2]) for y in Y for x in X]; bt('snk').add(V,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],SN,True)
ground()
gt=random.Random(11)
for i in range(260):
    a=gt.uniform(0,2*pi); d=gt.uniform(44,135); x,y=d*math.cos(a),d*math.sin(a)*.9+22
    if y<-8 and abs(x)<46: continue
    h=gt.uniform(5,10)
    fir(x,y,0,h,gt,(.55,.64,.76))
box('ks',(0,-KD_+1.25,-1.05),(2*KW+.2,2.6,2.08),ST_)
# the outer ward: low walls, towers, sheds, a village, a road through the snow
def cwall(a,b,h=6.2,th=1.5):
    a,b=Vector((*a,0)),Vector((*b,0)); d=b-a; L=d.length; rz=math.atan2(d.y,d.x); c=(a+b)/2; box('ks',(c.x,c.y,h/2-.5),(L,th,h+1),ST_,rz=rz); box('snk',(c.x,c.y,h+.06),(L,th+.15,.14),SN,rz=rz); n=int(L/2.3); u=d/L; nrm_=Vector((-u.y,u.x,0))
    for i in range(n): p=a+u*(L*(i+.5)/n); [box('ks',(p.x+nrm_.x*q,p.y+nrm_.y*q,h+.70),(1.25,.42,1.3),ST_,rz=rz) for q in(-th/2+.2,)]; box('snk',(p.x-nrm_.x*(th/2-.2),p.y-nrm_.y*(th/2-.2),h+1.41),(1.3,.47,.14),SN,rz=rz)
def rtower(x,y,h=9.5,r_=2.7,roof=1):
    cyl('ks',(x,y,-1),(x,y,2.2),r_*1.22,ST_,r2=r_,seg=32); cyl('ks',(x,y,1),(x,y,h),r_,ST_,seg=32); cyl('ks',(x,y,h-.5),(x,y,h+.5),r_*1.12,ST_,seg=32)
    if roof: cyl('snk',(x,y,h+.4),(x,y,h+5.0),r_*1.28,SN,r2=.05,seg=28); cyl('wood',(x,y,h+.25),(x,y,h+.45),r_*1.30,(.08,.055,.035),seg=28)
    for a in(-pi/2,-pi/2-.8,-pi/2+.8): box('iron',(x+r_*1.01*math.cos(a),y+r_*1.01*math.sin(a),h*.62),(.12,.16,1.1),(.008,.009,.012),rz=a)
for s in(-1,1):
    P=[(s*15.5,3),(s*31,1.5),(s*47,9),(s*52,30)]
    for a,b in zip(P[:-1],P[1:]): cwall(a,b) if s>0 else cwall(b,a)
    for p in P[1:3]: rtower(*p)
def hut(x,y,rz,w=5.,d=4.,h=2.3,lit=True):
    g=group(lambda:[box('plaster',(0,0,h/2),(w,d,h),(.20,.165,.125))]+[box('beam',(q*w/2,-d/2-.03,h/2),(.16,.10,h),(.06,.042,.03)) for q in(-.98,-.33,.33,.98)]+[box('beam',(0,-d/2-.03,z),(w,.10,.14),(.06,.042,.03)) for z in(.1,h-.08)]+[box('wood',(-w*.18,-d/2-.05,.95),(.85,.08,1.8),(.10,.065,.04))]+([box('wlit',(w*.20,-d/2-.05,1.35),(.55,.06,.55),(1,1,1)),box('beam',(w*.20,-d/2-.10,1.35),(.05,.05,.6),(.05,.035,.025)),box('beam',(w*.20,-d/2-.10,1.35),(.6,.05,.05),(.05,.035,.025))] if lit else [])+[bt('snk').add([Vector(v) for v in((-w/2-.5,-d/2-.55,h-.25),(w/2+.5,-d/2-.55,h-.25),(w/2+.5,0,h+2.35),(-w/2-.5,0,h+2.35),(w/2+.5,d/2+.55,h-.25),(-w/2-.5,d/2+.55,h-.25))],[(0,1,2,3),(3,2,4,5)],SN)]+[bt('plaster').add([Vector(v) for v in((q*w/2,-d/2,h),(q*w/2,d/2,h),(q*w/2,0,h+2.2))],[(0,1,2)],(.18,.15,.115)) for q in(-1,1)]+[box('stone',(w*.30,.6,h+2.1),(.6,.6,1.6),(.26,.24,.22)),box('snk',(w*.30,.6,h+2.95),(.66,.66,.10),SN)]); g.location=(x,y,0); g.rotation_euler=(0,0,rz)
for q in((-27,-17,.25,5.4,4.,2.3,1),(-37,-13,.1,4.6,3.8,2.2,0),(-34,-25,.5,5.,4.,2.3,1),(26,-19,-.3,5.6,4.2,2.4,1),(35,-14,-.12,4.6,3.8,2.2,1),(38,-25,-.45,5.,4.,2.3,0),(-48,-20,.35,5.,4.,2.3,1),(49,-19,-.4,5.,4.,2.3,1)): hut(*q[:6],lit=q[6])
fq=random.Random(21)
for s in(-1,1): # a fence by the road, a snowed-in cart, stacks of wood
    for i in range(13): y=-21.5-i*2.1; x=s*(4.6+.12*i); cyl('wood',(x,y,-.2),(x,y,1.15+fq.uniform(-.1,.1)),.075,(.09,.06,.04),seg=7); cyl('snk',(x,y,1.12),(x,y,1.26),.10,SN,seg=7); (i<12) and [box('wood',(x+s*.06,y-1.05,z),(.05,2.1,.10),(.10,.065,.042)) for z in(.45,.85)]
    for i in range(16): cyl('wood',(s*20.5+(i%6)*.42*s,-22.-.0,.22+.36*(i//6)),(s*20.5+(i%6)*.42*s,-20.4,.22+.36*(i//6)),.19,jit((.13,.085,.05),.2),seg=10)
    box('snk',(s*21.6,-21.2,1.16),(2.6,1.7,.16),SN)
for i in range(150): # trodden road
    y=-19.5-i*.42; o_=(i%4)*.55-.85; ball('snk',(o_+fq.uniform(-.2,.2),y,gr(0,(y-20)/130)[2]-.02),.21,(.30,.37,.47),s=(1,1.4,.22),u=10,v=5)
cyl('wood',(0,KD_-3,KH),(0,KD_-3,KH+8.5),.09,(.12,.08,.05),seg=8)
flush()
NF_=30; fl_me=bpy.data.meshes.new('flag'); fl_me.from_pydata(np.zeros(((NF_+1)*9,3)).tolist(),[],[(j*(NF_+1)+i,j*(NF_+1)+i+1,(j+1)*(NF_+1)+i+1,(j+1)*(NF_+1)+i) for j in range(8) for i in range(NF_)]); fl_me.materials.append(M['cloth']); fc=fl_me.color_attributes.new('tint','FLOAT_COLOR','POINT'); fc.data.foreach_set('color',np.tile(np.array([.24,.03,.025,1],np.float32),(NF_+1)*9)); fl_o=bpy.data.objects.new('flag',fl_me); S.collection.objects.link(fl_o); fl_me.polygons.foreach_set('use_smooth',np.ones(8*NF_,bool))
def flag(t):
    u=np.linspace(0,1,NF_+1); V=[]
    for j in range(9): v=j/8; w=.42*u**.8*np.sin(9*u-t*8.5+v*.6)+.12*np.sin(17*u-t*13); V.append(np.stack([u*4.2,KD_-3+w*.9,KH+8.3-2.1*v*(1-.35*u)-.5*u+.10*w],1))
    fl_me.vertices.foreach_set('co',np.concatenate(V).astype(np.float32).ravel()); fl_me.update()
# ---- inside: undercroft
for x,y,n_ in((-6.3,-2.5,3),(5.4,-1.2,4),(7.6,-3.4,2)):
    for i in range(n_): bx,by=x+(i%2)*1.35,y+(i//2)*1.3; cyl('wood',(bx,by,.05),(bx,by,1.5),.52,(.15,.092,.052),seg=20); [cyl('iron',(bx,by,z),(bx,by,z+.08),.545,IR,seg=20) for z in(.3,1.15)]
for i in range(14): ball('sack',(-2.4+.85*(i%5)+.2*(i//5),2.2-.8*(i//5),.35),.48,jit((.30,.24,.16),.15),s=(1,.8,.75),u=14,v=9)
for x in(-4.8,0,4.8): cyl('stone',(x,0,0),(x,0,5.5),.55,(.20,.185,.165),seg=20); cyl('stone',(x,0,4.9),(x,0,5.5),.6,(.33,.31,.28),r2=1.1,seg=20)
# hall: fire in the middle, sleepers round it
box('flag',(0,-1,Z1_+.06),(2*IX,2*IY,.08),(.17,.155,.14)); 
for x in(-6.2,6.2):
    for y in(-3.4,0,3.4): cyl('stone',(x,y,Z1_),(x,y,Z2_-.5),.34,(.20,.185,.165),seg=18); cyl('stone',(x,y,Z2_-1.5),(x,y,Z2_-.5),.36,(.21,.195,.175),r2=.95,seg=18)
def hh(): hearth()
flush(); HG=group(hh); HG.location=(0,-2.6,Z1_+.10); HG.scale=(1.5,)*3; ee.inputs[1].default_value=9; F=Fire((0,-2.6,Z1_+.10),2.0,e=210,k=44,name='KF')
_s0=straw
def straw(*a,**k): pass
SPK_=[(-3.0,-4.2,1.35),(-4.6,-2.9,1.5),(-3.4,-1.2,1.0),(-1.5,.3,.25),(.6,.5,-.1),(2.6,-.4,-.7),(3.4,-2.2,-1.4),(3.0,-4.0,-1.6),(5.0,-3.2,-1.4),(-7.6,-3.6,1.4),(7.8,-1.6,-1.5),(-7.4,-1.0,1.5)]
pre=set(bpy.data.objects)
for i,(x,y,z) in enumerate(SPK_): pallet(x,y,z,['cas0','cas1','cas2','cas3','cas4','cas0'][i%6],(i*5+1)%6,200+i)
for o in set(bpy.data.objects)-pre: o.location.z+=Z1_+.10; o.location=(o.location.x,o.location.y,o.location.z); o.scale=tuple(q*1.12 for q in o.scale)
_s0(9000,3,lambda r:(r.uniform(-IX,IX),r.uniform(-6.6,IY),Z1_+.13)); 
# chamber on top: bed, hanging, chimney
Zt=Z2_+.32
box('wood',(-4.6,.6,Zt+.5),(3.3,4.2,.5),(.12,.075,.04)); ball('pil',(-4.6,.6,Zt+.85),1.,(.60,.56,.48),s=(1.55,1.95,.30),u=24,v=12); box('cloth',(-4.6,-.2,Zt+1.02),(3.35,2.6,.22),(.22,.035,.028))
for sx in(-1,1):
    for sy in(-1,1): cyl('wood',(-4.6+sx*1.65,.6+sy*2.1,Zt),(-4.6+sx*1.65,.6+sy*2.1,Zt+3.7),.11,(.12,.075,.04),seg=10)
box('cloth',(-4.6,.6,Zt+3.75),(3.7,4.6,.16),(.24,.038,.030)); [box('cloth',(-4.6+sx*1.68,2.2,Zt+2.1),(.14,1.1,3.2),(.24,.038,.030)) for sx in(-1,1)]
for x,c_ in((0.2,(.05,.09,.06)),(3.0,(.17,.07,.03))): box('cloth',(x,IY-.08,Zt+2.4),(2.3,.10,3.4),c_)
box('stone',(IX-.75,.2,Zt+1.1),(1.5,.35,2.2),(.34,.32,.29)); box('stone',(IX-.75,2.6,Zt+1.1),(1.5,.35,2.2),(.34,.32,.29)); box('stone',(IX-.75,1.4,Zt+2.4),(1.7,3.1,.4),(.36,.34,.31)); box('stone',(IX-.55,1.4,Zt+4.0),(1.1,1.9,2.9),(.33,.31,.28)); flush()
F2=Fire((IX-.85,1.4,Zt),1.25,e=150,name='KG')
# ---- light and weather
light('SUN',(-60,-55,60),(0,0,0),1.7,(.50,.67,1),.025); sky((.021,.033,.062),(.006,.010,.022),1.); RIM=light('AREA',(46,30,34),(0,0,14),9000,(.45,.6,1),18)
COLD=[light('AREA',(0,-KD_+3.2,z),(0,4,z-2.4),0,(.42,.70,1),4.) for z in(5.0,14.2,20.4)]; [setattr(o.data,'size',5) for o in COLD]
SN1=Snow(26000,(-46,-62,0),(46,30,44),(3.4,1.4,-2.7),r=(.014,.034),near=5.); SN2=Snow(1500,(-16,-60,0),(16,-34,24),(3.4,1.4,-2.7),r=(.004,.009),seed=5,near=6.)
def nmist(loc,sc,name):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=sc; m,nt=mat(name); n=nt.nodes;l=nt.links; tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); l.new(tc.outputs['Object'],mp.inputs[0]); mp.inputs['Scale'].default_value=(sc[0]/6,sc[1]/6,sc[2]/3); z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=1.; z.inputs['Detail'].default_value=5; z.inputs['Distortion'].default_value=1.; l.new(mp.outputs[0],z.inputs[0]); a=n.new('ShaderNodeMapRange'); a.inputs[1].default_value=.42; a.inputs[2].default_value=.75; l.new(z.outputs[0],a.inputs[0]); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],sp.inputs[0]); g=n.new('ShaderNodeMapRange'); g.interpolation_type='SMOOTHSTEP'; g.inputs[1].default_value=.48; g.inputs[2].default_value=-.45; l.new(sp.outputs[2],g.inputs[0]); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(a.outputs[0],mu.inputs[0]); l.new(g.outputs[0],mu.inputs[1]); ab=n.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; l.new(sp.outputs[1],ab.inputs[0]); g2=n.new('ShaderNodeMapRange'); g2.interpolation_type='SMOOTHSTEP'; g2.inputs[1].default_value=.5; g2.inputs[2].default_value=.15; l.new(ab.outputs[0],g2.inputs[0]); m3=n.new('ShaderNodeMath'); m3.operation='MULTIPLY'; l.new(mu.outputs[0],m3.inputs[0]); l.new(g2.outputs[0],m3.inputs[1]); m2=n.new('ShaderNodeMath'); m2.operation='MULTIPLY'; l.new(m3.outputs[0],m2.inputs[0]); m2.inputs[1].default_value=0; pv=n.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value=(.85,.94,1,1); l.new(m2.outputs[0],pv.inputs['Density']); ou=n.new('ShaderNodeOutputMaterial'); l.new(pv.outputs[0],ou.inputs['Volume']); o.data.materials.append(m); return o,m2.inputs[1],mp.inputs['Location']
FOGS=nmist((0,-KD_-4.5,2.6),(26,13,5.6),'spill')
def keep(t,op,heat=-1,hs=0,fire=1.,cold=1.):
    a=2.05*op
    for s,o in zip((-1,1),DR): o.rotation_euler=(0,0,s*a)
    show(GT,op<.02); flag(t); f=int(t*24)%128+10; F.frame(f,fire); F2.frame((f+40)%128+8,fire*.9); HF.default_value=heat; HS.default_value=hs; SN1.update(t); SN2.update(t)
    for o,e in zip(COLD,(1200,1100,900)): o.data.energy=e*min(1,op*2.5)*cold
    FOGS[1].default_value=.55*op*cold; FOGS[2].default_value=(.0,.55*t,.10*t); FOGS[0].hide_render=op*cold<.02
def s8(t,f): keep(t,0); u=t/4.95; view(mix3((-30,-74,6.5),(-23,-60,7.5),u),mix3((1.5,0,13.0),(1.0,0,12.6),u),mix3((22.5,0,0),(23.5,0,0),u)[0],11,64,t,.05)
def s9a(t,f): keep(t+5,0); u=ease(t/5.3*.92+.04); view(mix3((27,-46,2.6),(4.5,-50.5,9.0),u),mix3((0,0,14.2),(0,0,12.4),u),18.5,11,46,t,.05)
def s9b(t,f): op=key(t,(.35,0),(2.35,1.)); keep(t+10.3,op); u=ease(t/3.75); view(mix3((4.5,-50.5,9.0),(0,-46,12.2),u),mix3((0,0,12.4),(0,0,11.6),u),key(t,(0,18.5),(2.5,20.)),11,42,t,.05)
def s10(t,f):
    ht=key(t,(.9,-.4),(3.6,2.6),(6.3,3.6)); hs=key(t,(.6,0),(2.2,.10),(4.0,.095),(6.3,.01)); keep(t+14.,1.,ht,hs,key(t,(0,.7),(1.2,1.25),(4.2,1.2),(6.3,.75)),key(t,(0,1.),(1.5,.25),(4.6,.25),(6.3,.8))); u=ease((t-.1)/3.3); w=ease((t-3.3)/3.0); a=mix3((0,-46,12.2),(0,-25.0,10.9),u); b=mix3((0,0,11.6),(0,0,10.6),u); view(a.lerp(Vector((5.6,-20.5,10.8)),w),b.lerp(Vector((8.4,-4,10.7)),w),key(t,(0,20.),(3.3,23.),(6.3,29.)),11,None,t,.03)
for q in('s8','s9a','s9b','s10'): ANIM[q]=globals()[q]
