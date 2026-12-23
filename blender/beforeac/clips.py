from humans import *; import sys
bvh='/home/claude/ext/bvh/'
for n in sys.argv[1:]:
    b=BVH(bvh+n+'.bvh'); st=max(1,b.fps//40); fr=range(1,len(b.D),st); Gs=[];Ps=[]
    leg=np.linalg.norm(b.off['LeftLeg'])+np.linalg.norm(b.off['LeftFoot'])
    for f in fr: G,p=b.frame(f); Gs.append(np.stack([G[x] for x in b.n])); Ps.append(p)
    P=np.array(Ps); np.savez_compressed(f'hum/clip_{n}.npz',G=np.stack(Gs).astype(np.float32),P=P,fps=b.fps/st,bones=np.array(b.n),leg=leg); print(n,len(Gs),b.fps/st,'dur',round(len(Gs)*st/b.fps,2),'dist/leg',round(np.linalg.norm(P[-1][:2]-P[0][:2])/leg,2),'speed m/s',round(np.linalg.norm(P[-1][:2]-P[0][:2])/leg*.85/(len(Gs)*st/b.fps),2), 'z',P[:,2].min()/leg)
