"""sleepers built from hum/bed_*.npz, instanced"""
import kit; from kit import *; from actor import *
class H_: pass
_h={}
BEDS={'a':['man0','man1','man2','man3','wom0','wom1'],'k':['kid0','kid1','kid2']}
def actor_stub(an):
    if an not in _h: h=H_(); h.d=np.load(HR+an+'.npz'); h.name=an; _h[an]=h
    return _h[an]
_bm={}
def bedmeshes(n,sub=0,own=False):
    key=(n,sub)
    if key in _bm and not own: return _bm[key]
    b=np.load(HR+f'bed_{n}.npz'); an=str(b['actor']); h=actor_stub(an); d=h.d; out=[]
    for q in [str(x) for x in b['names']]:
        if q[:4]=='eye_': continue
        mt=str(d[q+'/mat']); kind,nm=('skin',mt) if q=='body' else ('cloth',mt) if mt.endswith('_suit') else ('hair',q) if mt=='hair' else ('bun',mt[5:]) if mt.startswith('hair:') else (mt,q) if mt in('eyebrows','eyelashes') else ('hairstrand','strand') if mt=='hairstrand' else ('stock','stock')
        o=bmesh('bed_'+n+q,b[q],d[q+'/n'],d[q+'/f'],d[q+'/uv'],material(kind,nm,h),0); me=o.data; bpy.data.objects.remove(o); out.append((me,kind in('skin','cloth')))
    if not own: _bm[key]=(out,b['head'])
    return out,b['head']
def blanket(n,k,m):
    key=(f'B_{n}{k}',m)
    if key not in kit._MC:
        d=np.load(HR+f'B_{n}{k}.npz'); v,f=d['v'],d['f']; nn,mm=d['n']; uv=np.stack(np.meshgrid(np.arange(nn+1)/nn,np.arange(mm+1)/nn),-1).reshape(-1,2)[f.ravel()]; o=bmesh(key[0],v,np.full(len(f),4),f.ravel(),uv,M[m],0); me=o.data; bpy.data.objects.remove(o); ca=me.color_attributes.new('tint','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.ones(len(v)*4,np.float32)); kit._MC[key]=me
    return kit._MC[key]
OLD=dict(man0='man0',man1='man1',wom0='wom0',wom1='wom1',kid0='kid0',kid1='kid1',kid2='kid2')
def sleeper(x,y,z,rz,sc=1.0,mat_=True,who=None,blk=None,bm=None,bc=None,sub=0,breathe=None):
    R=kit.R; who=who or R.choice(BEDS['k'] if sc<.8 else BEDS['a']); loc=(x,y,z); R.uniform(0,1); out=[]
    out.append(put(grid('mattress','tick',kit._mt,28,44,(.62,.57,.48)),loc,rz,jit((1,1,1),.10)))
    ms,hd=bedmeshes(who,sub,own=breathe is not None); Q=Matrix.Rotation(rz,3,'Z'); p=Vector(loc)+Q@Vector((float(hd[0])*.8,float(hd[1])+.02,float(hd[2])-.078)); out.append(put(grid('pillow','pil',kit._pl,22,16,(.66,.62,.54)),p,rz+R.uniform(-.12,.12),jit((1,1,1),.08)))
    for me,sm in ms:
        o=put(me,loc,rz); out.append(o)
        if sub and sm: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    k=R.choice([0,1]) if blk is None else blk; k=1 if who in('wom0','wom1','kid1') else k; m=bm or R.choice(['bl0','bl0','bl1','bl2','bl3']); me=blanket(who,k,m); 
    if breathe is not None: me=me.copy()
    o=put(me,loc,rz,bc or jit(R.choice(CLF),.18)); out.append(o)
    if breathe is not None:
        for me in [q[0] for q in ms]+[me]:
            v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); w=np.exp(-((v[:,1]-.22)/.26)**2-(v[:,0]/.30)**2)*np.clip((v[:,2]-.17)/.15,0,1); breathe.append((me,v,w))
    return out
def breath(L,t,ph=0,per=4.2):
    a=.5-.5*math.cos(2*math.pi*(t/per+ph)); a=a**.8*.011
    for me,v,w in L: x=v.copy(); x[:,2]+=w*a; x[:,1]-=w*a*.3; me.vertices.foreach_set('co',x.ravel()); me.update()
kit.sleeper=sleeper
