exec(open(HERE_+'/set_window.py').read()); show(PANE,True)
M['pil2']=pbr('pil2',rough=.9,noise=.08,nscale=9,bump=.002,bscale=160,spec=.1); GO=(.95,.60,.18); M['gold']=pbr('gold',rough=.24,noise=.12,nscale=7,bump=.002,bscale=40,metal=1)
box('wood',(0,-.32,.62),(1.75,.08,1.0),(.13,.075,.04)); [ball('wood',(s*.86,-.32,1.20),.075,(.13,.075,.04)) for s in(-1,1)]; [cyl('wood',(s*.86,-.32,0),(s*.86,-.32,1.16),.055,(.13,.075,.04),seg=14) for s in(-1,1)]; box('wood',(0,-1.5,.30),(1.75,2.3,.28),(.12,.07,.04)); flush()
o=put(grid('kmt','pil2',lambda u,v:(u*.84,v*1.12,.60+.16*max(0,(1-abs(u)**9)*(1-abs(v)**12))**.35+.008*math.sin(9*u+5*v)),40,40,(.62,.57,.48)),(0,-1.5,0)); o=put(grid('kfur','velv' if 'velv' in M else 'cloth',lambda u,v:(u*.92,v*.75,.80-3.4*max(0,abs(u)-.93)*.9+.012*math.sin(7*u+6*v)+.010*math.sin(15*u-4*v)),50,40,(.22,.03,.025)),(0,-2.05,0))
for x in(-.36,.36): o=put(grid('kp','pil2',kit._pl,28,20,(.70,.66,.58)),(x,-.66,.84),.05*x,sc=1.28); o.rotation_euler=(.42,0,.06*x)
def crown():
    r_=.098
    for i in range(48): a=2*pi*i/48; b_=2*pi*(i+1)/48; h=.052; bt('gold').add([Vector((r_*math.cos(q),r_*math.sin(q),z)) for q,z in((a,0),(b_,0),(b_,h),(a,h))],[(0,1,2,3)],GO,True)
    for i in range(8):
        a=2*pi*i/8; c=Vector((r_*math.cos(a),r_*math.sin(a),0)); t_=Vector((-math.sin(a),math.cos(a),0)); bt('gold').add([c+t_*.030+Vector((0,0,.05)),c-t_*.030+Vector((0,0,.05)),c-t_*.012+Vector((0,0,.082)),c+Vector((0,0,.115)),c+t_*.012+Vector((0,0,.082))],[(0,1,2,3,4)],GO); ball('gold',c+Vector((0,0,.118)),.0085,GO,u=10,v=8); [ball('gold',c+t_*(s*.026)+Vector((0,0,.076)),.008,GO,u=10,v=8) for s in(-1,1)]; ball('glob' if i%2 else 'gem',c*1.03+Vector((0,0,.027)),.0095,(.35,.01,.02) if i%2 else (.02,.05,.30),u=12,v=9)
    for z in(.004,.050): [cyl('gold',(r_*math.cos(2*pi*i/40),r_*math.sin(2*pi*i/40),z),(r_*math.cos(2*pi*(i+1)/40),r_*math.sin(2*pi*(i+1)/40),z),.0045,GO,seg=6,cap=False) for i in range(40)]
M['gem']=pbr('gem',rough=.08,noise=0,spec=1.); M['glob']=M['gem']; CR=group(crown); [o.modifiers.new('t','SOLIDIFY').__setattr__('thickness',.0035) for o in CR.children if o.data.materials[0].name=='gold']; CR.location=(.70,-.66,.985) ; box('wood',(1.28,-.75,.42),(.55,.55,.84),(.12,.07,.04)); box('velv' if 'velv' in M else 'cloth',(1.28,-.75,.87),(.34,.34,.06),(.20,.02,.03)); CR.location=(1.28,-.75,.90); CR.rotation_euler=(.06,.04,.3); flush(); WL=light('AREA',(1.9,-2.6,1.9),(.6,-.5,.9),18,(1,.62,.34),.7,'wl')
IN2=Snow(3600,(-1.2,-2.6,.75),(1.2,.6,2.9),(.15,-2.6,-1.05),r=(.0022,.0058),seed=8,shutter=.30,near=.7)
def kroom(t,pn): # pn 1 glass is in
    HZ.default_value=(-.1*t,.12*t*(1-pn),-.12*t); OUTS.update(t); PANE.location=(0,0,2.2*(1-pn)); show(PANE,pn>.02); INS.o.hide_render=True; IN2.update(t); n=len(IN2.p); X=np.empty(n*36,np.float32); IN2.me.vertices.foreach_get('co',X); X=X.reshape(n,12,3); m=(np.arange(n)>n*(1-pn)*.9)|(X[:,0,2]<.93)|((X[:,0,1]>-.1)&((np.abs(X[:,0,0])>.5)|(X[:,0,2]<1.05))); X[m]=X[m][:,:1]; IN2.me.vertices.foreach_set('co',X.ravel()); IN2.me.update()
    for s,o in zip((-1,1),LV): o.rotation_euler=(0,0,s*(1.95+(1-pn)*.10*math.sin(t*5.3+s)))
    w=1-pn; CL_.data.energy=5*(1+.35*w*math.sin(t*11)+.1*math.sin(t*17)); FLM.rotation_euler=(.55*w*(1+.3*math.sin(t*9)),.2*w*math.sin(t*7),0); FLM.scale=(1,1,1+.15*math.sin(t*13))
def k1(t,f): kroom(t,0.); u=ease(t/4.5); view(mix3((1.55,-3.05,1.62),(.95,-2.45,1.46),u),mix3((.35,-.4,1.28),(.18,-.2,1.36),u),mix3((26,0,0),(28,0,0),u)[0],5,None,t,.005)
def k2(t,f): kroom(t+4.5,ease((t-1.1)/1.7)); u=ease((t-.1)/5.2); view(mix3((-.75,-2.35,1.50),(-.32,-1.62,1.30),u),mix3((.05,-.2,1.42),(.12,-.3,1.18),u),mix3((28,0,0),(31,0,0),u)[0],4.5,None,t,.004)
ANIM['k1']=k1; ANIM['k2']=k2
