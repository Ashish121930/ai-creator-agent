env('studio_small_03_1k',.12,1.0,(.0015,.002,.005),(.0008,.001,.003)); EXPO=.1; SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=5.; SUN.angle=.008; so=ob(SUN); so.rotation_euler=(.95,.25,.75)
sm('iswh',(.72,.73,.74),.45,nor='plastic_n',ns=1.,nst=.3); sm('isgr',(.32,.33,.35),.5,.4); sm('sol',(.055,.035,.16),.25,.3,coat=.6); sm('solf',(.70,.48,.14),.35,.8); sm('capw',(.80,.80,.80),.3,coat=.5); sm('capb',(.05,.05,.055),.5); em('star',(1,1,1),2.5)
import cv2; r=np.random.default_rng(4); n=1024; q=np.zeros((n//2,n),np.float32); 
for k,w in((4,1.),(9,.6),(20,.4),(48,.25),(110,.14)): q+=w*cv2.resize(r.uniform(-1,1,(k//2+1,k)).astype(np.float32),(n,n//2),interpolation=cv2.INTER_CUBIC)
c=np.zeros((n//2,n),np.float32)
for k,w in((10,1.),(26,.7),(64,.5),(150,.35)): c+=w*cv2.resize(r.uniform(-1,1,(k//2+1,k)).astype(np.float32),(n,n//2),interpolation=cv2.INTER_CUBIC)
L=np.clip((q-.25)*6,0,1)[...,None]; im=np.array([.62,.26,.05])*(1-L)+np.array([.22,.42,.30])*L; cl=np.clip((c-.15)*1.6,0,1)[...,None]; im=im*(1-cl)+np.array([.95,.95,.95])*cl; cv2.imwrite('/tmp/earth.png',(np.clip(im,0,1)*255).astype(np.uint8))
m=bpy.data.materials.new('earth'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t_=nt.nodes.new('ShaderNodeTexImage'); t_.image=bpy.data.images.load('/tmp/earth.png'); nt.links.new(t_.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.6; lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.12; ml=nt.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=1.6; nt.links.new(lw.outputs[1],ml.inputs[0]); nt.links.new(ml.outputs[0],b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value=(.15,.45,1,1)
bpy.ops.mesh.primitive_uv_sphere_add(segments=160,ring_count=80,radius=600,location=(0,140,-655)); EA=bpy.context.object; EA.data.materials.append(m); [setattr(f,'use_smooth',True) for f in EA.data.polygons]; EA.rotation_euler=(.5,.2,0)
IS=empty(); p=P_(); [p.lathe('iswh',[(0,-L_/2-.5) if False else (0,-l/2),(1.7,-l/2+.5),(2.1,-l/2+.9),(2.1,l/2-.9),(1.7,l/2-.5),(0,l/2)],36,Matrix.Translation(c)@R_) for l,c,R_ in((13,(0,0,0),Matrix.Rotation(pi/2,4,'X')),(11,(0,-12.2,0),Matrix.Rotation(pi/2,4,'X')),(9,(6.4,-7,0),Matrix.Rotation(pi/2,4,'Y')),(9,(-6.4,-7,0),Matrix.Rotation(pi/2,4,'Y')),(6,(0,-7,-4.6),Matrix.Identity(4)))]
[p.rbox('isgr',(x,1.5,4.2),(5.6,1.9,1.9),.1,1) for x in range(-36,37,6)]; [p.tube('isgr',[(0,1.5,2),(0,1.5,3.4)],.6,12)]
for s in(-1,1):
    for x in(23,35):
        p.tube('isgr',[(s*x,1.5,4.2),(s*x,-20,4.2)],.18,8); p.tube('isgr',[(s*x,1.5,4.2),(s*x,23,4.2)],.18,8)
        for sy in(-1,1): 
            for w in(-1,1): p.rbox('sol',(s*x+w*2.4,1.5+sy*12.5,4.2),(4.2,19,.08),0,1); [p.rbox('solf',(s*x+w*2.4,1.5+sy*(3.6+1.9*i),4.25),(4.2,.10,.04),0,1) for i in range(11)]; p.rbox('solf',(s*x+w*2.4,1.5+sy*12.5,4.25),(.10,19,.04),0,1)
    p.rbox('iswh',(s*9,8,3.8),(6,11,.12),0,1)
ob(p.make('iss'),par=IS); CPS=empty(); p=P_(); p.lathe('capw',[(0,3.),(.7,2.8),(1.3,2.0),(1.95,.0),(2.0,-.6)],44); p.lathe('capw',[(2.,-.6),(2.,-4.)],44); p.lathe('capb',[(2.0,-4.),(0,-4.)],44); [p.rbox('capb',(1.62*math.sin(a),-1.62*math.cos(a),1.05),(.5,.10,.6),.05,2,Matrix.Rotation(a,3,'Z')) for a in(-.9,-.3,.3,.9)]; [p.rbox('sol',(2.03*math.sin(a),-2.03*math.cos(a),-2.3),(.7,.03,3.),0,1,Matrix.Rotation(a,3,'Z')) for a in L_(.9,2*pi-.9,8)]; ob(p.make('cap'),par=CPS); sq=r.normal(0,1,(420,3)); sq/=np.linalg.norm(sq,axis=1)[:,None]; ST_=Dots('star',1.6,420,1); ST_.set(sq*np.array([1,1,1])*3500)
def a6(t,x,u): IS.location=(0,0,0); IS.rotation_euler=(.12,.05,.55+.05*u); d=.35*x+1.6*max(0,x-.4)**1.6; v=V3((3.2,-19.5,-3.)); CPS.location=v+V3((.55,-.75,-.38))*d*2.2; CPS.rotation_mode='QUATERNION'; CPS.rotation_quaternion=V3((-.5,.75,.40)).to_track_quat('Z','Y'); q=smooth(u); view(V3((26-4*q,-58-3*q,9))+hand(t,30),V3((3+3*q,-9-2*q,-2.5-2*q)),30)
ANIM['a6']=a6
