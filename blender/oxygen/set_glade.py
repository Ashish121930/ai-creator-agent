# the Everglades, first light. Nothing else.
world((.4,.5,.6),1.); nt=S.world.node_tree; b=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); ab=nt.nodes.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; nt.links.new(sp.outputs[2],ab.inputs[0]); rp=nt.nodes.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=0; e[0].color=(1.,.52,.26,1); e[1].position=.6; e[1].color=(.07,.13,.26,1); k=e.new(.07); k.color=(.86,.50,.36,1); k=e.new(.22); k.color=(.34,.34,.42,1); nt.links.new(ab.outputs[0],rp.inputs[0]); nt.links.new(rp.outputs[0],b.inputs[0]); b.inputs[1].default_value=.9
sm('water',(.010,.014,.014),.035,nor='plastic_n',ns=.12,nst=.10,spec=.9); sm('saw1',(.16,.15,.045),.7,sss=0); sm('saw2',(.26,.20,.075),.75); sm('tree',(.012,.018,.014),.95)
ob(P_().add([(-900,-60,0),(900,-60,0),(900,1800,0),(-900,1800,0)],[(0,1,2,3)],'water',False).make('w')); g=np.random.default_rng(6)
def blades(n,mt,x0,x1,y0,y1,h0,seed,ch):
    g=np.random.default_rng(seed); x=g.uniform(x0,x1,n); y=y0+(y1-y0)*g.random(n)**1.8; k=ch(x,y); x,y=x[k],y[k]; n=len(x); h=h0*g.uniform(.55,1.25,n); a=g.uniform(0,2*pi,n); w=.010*g.uniform(.7,1.4,n)*(1+y/60); b=g.uniform(.05,.38,n)*h; d=g.uniform(0,2*pi,n); V=np.zeros((n,7,3)); 
    for i,(u,ww) in enumerate(((0,1),(.4,.85),(.75,.5))):
        cx=x+b*u*u*np.cos(d); cy=y+b*u*u*np.sin(d); V[:,2*i]=np.stack([cx-w*ww*np.cos(a),cy-w*ww*np.sin(a),h*u],1); V[:,2*i+1]=np.stack([cx+w*ww*np.cos(a),cy+w*ww*np.sin(a),h*u],1)
    V[:,6]=np.stack([x+b*np.cos(d),y+b*np.sin(d),h],1); I=np.arange(n)[:,None]*7; F=[tuple(q) for q in np.concatenate([I+np.array([[0,1,3,2]]),I+np.array([[2,3,5,4]])]).tolist()]+[tuple(q) for q in (I+np.array([[4,5,6]])).tolist()]; me=bpy.data.meshes.new('b'); me.from_pydata(V.reshape(-1,3).tolist(),[],F); me.materials.append(MT[mt]); return ob(me)
ch=lambda x,y:(np.abs(x-1.2*np.sin(y/9)-.02*y)>1.0+.10*y**.8+.5*np.sin(x*1.3+y*.4))
A_=blades(26000,'saw1',-45,45,3.2,95,1.35,1,ch); B_=blades(17000,'saw2',-45,45,3.2,95,1.5,2,ch)
p=P_()
for i in range(70): x=g.uniform(-420,420); y=g.uniform(330,460); r_=g.uniform(6,17); p.lathe('tree',[(0,r_*g.uniform(.55,.9)),(r_*.6,r_*.55),(r_,r_*.2),(r_*.9,0)],9,Matrix.Translation((x,y,0)))
ob(p.make('t')); SN=bpy.data.lights.new('s','SUN'); SN.energy=2.1; SN.color=(1,.60,.34); SN.angle=.02; so=ob(SN); so.rotation_euler=(pi/2-.13,0,pi-.45)
em('sun',(1,.62,.30),14); ob(P_().lathe('sun',[(0,0),(20,0)],40,Matrix.Translation((190,1500,92))@Matrix.Rotation(pi/2,4,'X')).make('sun'))
bd=P_().add([(0,0,0),(-.5,.05,.16),(-1.,.0,.05),(-.5,-.10,.14),(.5,.05,.16),(1.,.0,.05),(.5,-.10,.14)],[(0,1,2,3),(0,6,5,4)],'tree',False).make('bird'); BR=[ob(bd) for _ in range(5)]
def r1(t,x,u):
    for i,o in enumerate(BR): o.location=(-34+7.5*x+i*3.1+.6*math.sin(i*2),120+i*2.4*(-1)**i,19+1.4*math.sin(i*1.7)+.4*x); o.rotation_euler=(0,0,pi/2*0+.2); f=.55+.45*math.sin(7.*t+i*.9); o.scale=(1.1,1.1,1.1*(2*f-.6))
    A_.rotation_euler=(0,.004*math.sin(1.1*t),0); view(Vector((-.25+.3*u,-1.2+.9*u,1.12+.06*u)),(1.6+.2*u,60,3.4),30,None)
ANIM.update(r1=r1); EXPO=-.1
