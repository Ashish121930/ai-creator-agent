# the can cut open: a block of salt with a fire line crawling through it
world((.16,.18,.22),.5); ob(P_().rbox('table',(0,0,-.02),(4,3,.04),.004,2).make('table')); ob(P_().rbox('psudark',(0,1.5,.6),(5,.05,2.4),0,1).make('back'))
KA=area((-.45,-.45,.70),(0,0,.08),.35,13,(1,.94,.86)); KB=area((.55,.35,.40),(0,0,.08),.18,10,(.62,.80,1)); KC=area((0,-.2,1.0),(0,0,0),.7,4,(1,1,1)); KD=area((.1,-1.1,.35),(0,0,.12),.9,7,(1,.97,.93)); wl=area((0,1.0,.05),(0,1.5,.6),.5,3,(.35,.55,.9))
sm('salt',(.84,.82,.77),.75,nor='plastic_n',ns=26,nst=1.,sss=.15); sm('wax',(.86,.80,.66),.4,sss=.5); sm('fry',(.80,.50,.13),.5,nor='plastic_n',ns=30,nst=.5,sss=.2); sm('tray',(.62,.05,.04),.5); sm('trayw',(.85,.83,.78),.6); sm('o2',(.03,.22,.95),.22,coat=.6,emit=(.03,.25,1,.22)); sm('capg',(.10,.105,.11),.7)
def core_mat():
    m=bpy.data.materials.new('core'); m.use_nodes=True; nt=m.node_tree; n=nt.nodes; l=nt.links; b=[q for q in n if q.type=='BSDF_PRINCIPLED'][0]; b.inputs['Roughness'].default_value=.8; tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],sp.inputs[0]); z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=70; z.inputs['Detail'].default_value=3; l.new(tc.outputs['Object'],z.inputs[0]); a=n.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; l.new(z.outputs[0],a.inputs[0]); a.inputs[1].default_value=.022; l.new(sp.outputs[0],a.inputs[2]); s=n.new('ShaderNodeMath'); s.operation='SUBTRACT'; l.new(a.outputs[0],s.inputs[0]); F=s.inputs[1]   # x-front: >0 already burned
    def mr(a0,a1,b0,b1): q=n.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; q.inputs[1].default_value=a0; q.inputs[2].default_value=a1; q.inputs[3].default_value=b0; q.inputs[4].default_value=b1; l.new(s.outputs[0],q.inputs[0]); return q.outputs[0]
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(mr(0,.02,0,1),mx.inputs[0]); mx.inputs[6].default_value=(.86,.84,.79,1); mx.inputs[7].default_value=(.40,.385,.37,1); v=n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=260; l.new(tc.outputs['Object'],v.inputs[0]); m2=n.new('ShaderNodeMix'); m2.data_type='RGBA'; m2.blend_type='MULTIPLY'; m2.inputs[0].default_value=.35; l.new(mx.outputs[2],m2.inputs[6]); l.new(v.outputs['Color'],m2.inputs[7]); l.new(m2.outputs[2],b.inputs['Base Color']); bp=n.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.0016; l.new(v.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    up=mr(-.016,.001,0,1); dn=mr(.004,.050,1,0); e=n.new('ShaderNodeMath'); e.operation='MULTIPLY'; l.new(up,e.inputs[0]); l.new(dn,e.inputs[1]); g=n.new('ShaderNodeMath'); g.operation='MULTIPLY'; l.new(e.outputs[0],g.inputs[0]); rp=n.new('ShaderNodeValToRGB'); q=rp.color_ramp.elements; q[0].color=(.5,.02,.002,1); q[1].color=(1,.55,.16,1); k=q.new(.5); k.color=(1,.16,.015,1); l.new(e.outputs[0],rp.inputs[0]); l.new(rp.outputs[0],b.inputs['Emission Color']); l.new(g.outputs[0],b.inputs['Emission Strength']); MT['core']=m; return F,g.inputs[1]
FR,FS=core_mat(); h=GL/2; r_=GR; H0=.155; E_=empty((0,0,H0)); p=P_(); aa,ab=-.42,pi+.62
p.lathe('steel',[(r_*.40,-h),(r_*.80,-h),(r_*.93,-h+.003),(r_,-h+.009),(r_,-h+.020),(r_*1.03,-h+.024),(r_,-h+.028),(r_,h-.028),(r_*1.03,h-.024),(r_,h-.020),(r_,h-.009),(r_*.93,h-.003),(r_*.80,h),(r_*.4,h)],64,RX,aa,ab); p.lathe('steel2',[(r_-.0012,-h+.006),(r_-.0012,h-.006)],64,RX,aa,ab); p.lathe('label',[(r_+.0004,-.050),(r_+.0004,.052)],64,RX,aa,ab,uvs=True)
p.lathe('insul',[(.0290,-h+.022),(r_-.0018,-h+.022),(r_-.0018,h-.018),(.0290,h-.018),(.0290,-h+.022)],56,RX,aa+.05,ab-.05); p.lathe('capg',[(0,-h+.004),(r_-.003,-h+.004),(r_-.003,-h+.018),(0,-h+.018)],56,RX); p.lathe('steel2',[(0,h-.017),(.011,h-.017),(.011,h+.002),(0,h+.002)],32,RX); p.lathe('brass',[(0,h+.0075),(.0042,h+.0075),(.0052,h+.006),(.0052,h)],20,RX)
for i in range(3): a=.15+i*.55; c=Vector((-h+.012,0,0)); d=Vector((0,math.sin(a)*.6,math.cos(a))).normalized(); p.tube('brass',[c+d*(r_-.002),c+d*(r_+.014)],.0032,12); p.tube('brass',[c+d*(r_+.005),c+d*(r_+.007)],.0045,6)
ob(p.make('half'),par=E_); w=.0135; p=P_(); q=RX; p.lathe('alu',[(w,h+.002),(w,h+.060),(w-.002,h+.060),(w-.002,h+.002)],24,q,a0=pi*.08,a1=pi*.92); p.lathe('alu',[(0,h+.058),(w,h+.058),(w,h+.063),(0,h+.063)],24,q); p.lathe('alu',[(.004,h+.001),(w+.004,h+.001),(w+.004,h+.005),(.004,h+.005)],24,q); p.lathe('steel2',[(0,h+.006),(.0022,h+.006),(.0085,h+.011),(.0085,h+.021),(.004,h+.0215),(.004,h+.039),(0,h+.039)],24,q); ob(p.make('fire'),par=E_); SP=Tube('steel',.00085,120,E_); u=np.linspace(0,1,120); SP.set(np.stack([h+.0215+.036*u,.0075*np.cos(2*pi*9*u),.0075*np.sin(2*pi*9*u)],1))
CORE=ob(P_().lathe('core',[(0,-h+.020),(.0280,-h+.020),(.0285,-h+.023),(.0285,h-.021),(.0280,h-.018),(0,h-.018)],72,RX).make('core'),par=E_); STD=ob(P_().rbox('alu',(-.078,0,.055),(.018,.03,.11),.002,2).rbox('alu',(.040,0,.055),(.018,.03,.11),.002,2).rbox('alu',(-.02,0,.004),(.22,.12,.008),.002,2).rbox('alu',(-.078,0,.1125),(.022,.05,.012),.002,2).rbox('alu',(.040,0,.1125),(.022,.05,.012),.002,2).make('stand')); GLW=point((0,-.05,H0),0,(1,.30,.06),.02)
XF=lambda f:h-.018-(GL-.036)*f
def burn(f,s=6.,t=0): FR.default_value=XF(f)+.011; FS.default_value=s*(1+.10*math.sin(13*t)+.06*math.sin(31*t)); GLW.location=(XF(f)+.005,-.055,H0); GLW.data.energy=.10*s/2.2*(1+.12*math.sin(17*t))
CAN=[o for o in E_.children]+[STD]
def showcan(v): [setattr(o,'hide_render',not v) for o in CAN]
# oxygen: two small balls each
_p=P_(); [_p.lathe('o2',[(.0001,-1),(.38,-.92),(.71,-.71),(.92,-.38),(1,0),(.92,.38),(.71,.71),(.38,.92),(.0001,1)],14,Matrix.Translation((sx*.72,0,0))) for sx in(-1,1)]; O2=_p.make('o2pair'); rq=random.Random(4); PR=[ob(O2,sc=.0011) for i in range(70)]; [setattr(o,'hide_render',True) for o in PR]
def stream(t,on=True):
    for i,o in enumerate(PR):
        a=.15+(i%3)*.55; d=Vector((0,math.sin(a)*.6,math.cos(a))).normalized(); y=((t*.55+i*.381)%1.); o.hide_render=not on or y<.02; p_=Vector((-h+.012,0,H0))+d*(r_+.015+.16*y)+Vector((-.05*y+.014*math.sin(i*3+5*y),.012*math.sin(i*5+4*y),.05*y*y)); o.location=p_; o.rotation_euler=(3*y+i,2*y+i*2,i); o.scale=(.0013*(1-.5*y),)*3
# macro crystals, off to the side
CX=Vector((0,8,0)); sm('xtal',(.86,.90,.93),.10,alpha=.16,coat=.8,spec=.7,emit=(1,.35,.08,0)); XB=[q for q in MT['xtal'].node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; rq=random.Random(9); XT_=[]; cub=[P_().rbox('xtal',(0,0,0),(1,1*rq.uniform(.8,1.1),rq.uniform(.8,1.1)),.07,2).make('x%d'%i) for i in range(4)]
for i in range(62):
    z=rq.uniform(-.09,.03); a=rq.uniform(-.24,.24); b_=rq.uniform(-.10,.42); s_=rq.uniform(.055,.095); o=ob(cub[i%4],CX+Vector((a,b_,z+.05*b_)),(rq.uniform(0,3),rq.uniform(0,3),rq.uniform(0,3)),sc=s_); XT_.append((o,s_))
XP=[]; 
for i,(o,s_) in enumerate(XT_):
    if i%5==4: continue
    XP.append((ob(O2,sc=s_*.105),o.location.copy(),s_,rq.uniform(0,6),rq.uniform(0,2.2)))
ob(P_().rbox('psudark',(0,8.15,-.20),(3,3,.05),0,1).rbox('psudark',(0,9.6,0),(6,.05,4),0,1).make('bed')); xl=[area(CX+Vector((-.3,-.25,.45)),CX,.25,0,(1,.96,.9)),area(CX+Vector((.35,.5,.25)),CX,.2,0,(.6,.8,1)),area(CX+Vector((0,.2,-.02)),CX+Vector((0,0,.2)),.3,0,(1,.35,.08))]
def macro(on,hot=0):
    for L_,e in zip(xl,(3.0,3.4,1.6*hot)): L_.data.energy=e*on
    XB.inputs['Emission Strength'].default_value=.16*hot
# table things
p=P_(); g=np.random.default_rng(2); n1=36; V=[];F=[]
for j in range(n1+1):
    for i in range(n1*2): a=2*pi*i/(n1*2); q=j/n1; V.append((.062*q*math.cos(a)*(1+.12*math.sin(3*a)),.045*q*math.sin(a)*(1+.1*math.cos(2*a)),.026*max(0,1-q**1.4)+.0016*g.normal()*(q<1)))
F=[(j*n1*2+i,j*n1*2+(i+1)%(n1*2),(j+1)*n1*2+(i+1)%(n1*2),(j+1)*n1*2+i) for j in range(n1) for i in range(n1*2)]; p.add(V,F,'salt'); 
for i in range(260): a=g.uniform(0,2*pi); q=.050+abs(g.normal())*.030; p.rbox('salt',(q*math.cos(a)*1.25,q*math.sin(a),.0008),(.0016,.0016,.0016),0,1,rot=Matrix.Rotation(a*3,3,'Z'))
PILE=ob(p.make('pile'),(.02,-.13,0)); p=P_()
M_=Matrix.Translation((.215,-.02,0)); p.lathe('glass',[(0,.002),(.019,.002),(.021,.006),(.018,.05),(.0155,.066)],12,M_,sharp=True); p.lathe('salt',[(0,.004),(.0175,.004),(.0165,.040),(0,.042)],24,M_); p.lathe('alu',[(.0165,.064),(.0175,.066),(.0170,.078),(.012,.086),(0,.089)],32,M_); [p.lathe('psudark',[(0,.0005),(.0011,.0004)],8,M_@Matrix.Translation((.006*math.cos(k*1.05),.006*math.sin(k*1.05),.0880))) for k in range(6)]
bx=Vector((.36,.03,0)); p.add([bx+Vector(q) for q in((-.045,-.022,0),(.045,-.022,0),(.045,.022,0),(-.045,.022,0),(-.060,-.034,.085),(.060,-.034,.085),(.060,.034,.105),(-.060,.034,.105))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'tray',False); [p.add([bx+Vector((-.045+x*.018-.003+dz*0,-.0225,0)),bx+Vector((-.045+x*.018+.003,-.0225,0)),bx+Vector((-.060+x*.024+.004,-.0345,.085)),bx+Vector((-.060+x*.024-.004,-.0345,.085))],[(0,1,2,3)],'trayw',False) for x in range(6) for dz in(0,)]
for i in range(46): p.rbox('fry',bx+Vector((g.uniform(-.045,.045),g.uniform(-.020,.022),.078+g.uniform(-.01,.030))),(.0085,.0085,g.uniform(.075,.10)),.0014,2,rot=Euler((g.uniform(-.28,.28),g.uniform(-.38,.38),g.uniform(0,3))).to_matrix())
TBL=[PILE,ob(p.make('food'))]
CDL=Vector((.245,-.03,0)); p=P_(); p.lathe('wax',[(0,.001),(.024,.001),(.025,.004),(.025,.088),(.0235,.091),(.018,.0885),(0,.087)],48,Matrix.Translation(CDL)); p.tube('black',[CDL+Vector((0,0,.086)),CDL+Vector((.001,0,.098)),CDL+Vector((.003,0,.103))],.0011,8); p.lathe('alu',[(0,.0),(.036,.0),(.038,.004),(.036,.005),(0,.003)],48,Matrix.Translation(CDL)); CND=ob(p.make('candle'))
fm=bpy.data.materials.new('flame'); fm.use_nodes=True; nt=fm.node_tree; nt.nodes.clear(); n=nt.nodes; l=nt.links; tc=n.new('ShaderNodeTexCoord'); s3=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],s3.inputs[0]); rp=n.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=.0; e[0].color=(.05,.16,.9,1); e[1].position=1; e[1].color=(1,.42,.08,1); k=e.new(.22); k.color=(1,.50,.12,1); k=e.new(.6); k.color=(1,.72,.30,1); l.new(s3.outputs[2],rp.inputs[0]); em_=n.new('ShaderNodeEmission'); l.new(rp.outputs[0],em_.inputs[0]); em_.inputs[1].default_value=3.2; lw=n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; tr=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader'); l.new(lw.outputs[1],mx.inputs[0]); l.new(em_.outputs[0],mx.inputs[1]); l.new(tr.outputs[0],mx.inputs[2]); o=n.new('ShaderNodeOutputMaterial'); l.new(mx.outputs[0],o.inputs[0]); MT['flame']=fm
FLM=ob(P_().lathe('flame',[(.0001,0),(.10,.03),(.19,.12),(.215,.25),(.18,.45),(.11,.68),(.045,.88),(.0001,1)],28).make('flame'),CDL+Vector((.002,0,.094))); FP=point(CDL+Vector((0,-.01,.125)),0,(1,.55,.2),.008); SMK=[Tube('smoke',.0012,26) for _ in range(0)]
def flame(t,k,lean=0.): FLM.hide_render=k<.03; q=k*(1+.05*math.sin(15*t)+.03*math.sin(29*t)); FLM.scale=(.050*(.6+.4*k),.050*(.6+.4*k),.050*q+.001); FLM.rotation_euler=(.04*math.sin(6*t),lean+.05*math.sin(5*t),0); FP.data.energy=.55*q
def scene(can=True,table=False,candle=False,mac=False): showcan(can); [setattr(o,'hide_render',not table) for o in TBL]; CND.hide_render=not candle; FLM.hide_render=True; FP.data.energy=0; stream(0,False); macro(0); [setattr(o[0],'hide_render',not mac) for o in XT_]; [setattr(o[0],'hide_render',not mac) for o in XP]; [setattr(L_.data,'energy',e) for L_,e in((KA,13),(KB,10),(KC,4),(KD,7))]; E_.rotation_euler=(0,0,0); E_.location=(0,0,H0)
def j1(t,x,u): scene(); burn(.02+.10*smooth((x-.5)/2.6),2.2*smooth((x-.15)/.6),t); view(Vector((.20-.16*u,-.38,.225))+hand(t,.4),(.045-.05*u,0,.153),46,4.5,.40)
def crys(t,x,u,hot):
    scene(can=False,mac=True); macro(1,hot); 
    for o,c,s_,ph,d0 in XP:
        y=max(0,(t-131.9-d0)) if hot>0 else 0; o.location=c+Vector((.03*y*math.sin(ph+3*y)+.002*math.sin(9*t+ph)*(1+3*hot),-.05*y,.10*y+.12*y*y)); o.rotation_euler=(ph+2*y+.2*math.sin(3*t+ph),ph*2+1.5*y,ph)
def j2(t,x,u): crys(t,x,u,0); view(CX+Vector((-.10+.12*u,-.36+.05*u,.20-.02*u)),CX+Vector((.01,.06,.0)),42,9,.36-.04*u)
def j3(t,x,u): crys(t,x,u,smooth(x/1.6)); view(CX+Vector((.02+.05*u,-.30,.15+.03*u)),CX+Vector((.0,.05,.01+.05*u)),40,9,.33)
def j4(t,x,u): scene(True,True); burn(1.25,0,t); E_.location=(-.10,.05,H0); STD.location=(-.10,.05,0); view(Vector((.02+.14*smooth(u),-.72+.05*u,.30))+hand(t,.4),(.09+.05*smooth(u),0,.075),38,5,.72)
def j5(t,x,u):
    scene(True,False,True); burn(.32+.05*u,2.2,t); KA.data.energy=4; KD.data.energy=2.5; KC.data.energy=1.2; w=t-143.55; b=smooth(w/.25); fl=1-smooth((w-.22)/.22); flame(t,fl,1.05*b); view(Vector((.09+.05*u,-.58+.05*u,.215))+hand(t,.4),(.075,0,.130),42,4.5,.58)
def k3(t,x,u): scene(); burn(.12+.80*u,2.3,t); KA.data.energy=6; KD.data.energy=3.5; stream(t); view(Vector((-.03,-.47,.215))+hand(t,.3),(-.012,0,.158),44,5,.47)
def s5(t,x,u): scene(); burn(.10+.35*u,2.4,t); KA.data.energy=6; KD.data.energy=3; KC.data.energy=2; stream(t); a=smooth(u); view(Vector((.24-.40*a,-.40+.03*a,.24-.02*a))+hand(t,.4),(.03-.06*a,0,.155),42,4.5,.44)
def _r(F): return lambda t,x,u:(setattr(STD,'location',(0,0,0)),F(t,x,u))
ANIM.update(j1=_r(j1),j2=j2,j3=j3,j4=j4,j5=_r(j5),k3=_r(k3),s5=_r(s5)); EXPO=.6
