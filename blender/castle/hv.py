import sys; sys.argv=['film.py','--jobs','s1a:0','--w','900','--spp','10','--out','prev']
src=open('film.py').read(); k=src.index("os.makedirs(A.out"); exec(src[:k]); r.resolution_y=560
for q in range(0,75,3): men(q/24)
print('ERR',[round(m[0].a.gerr,3) for m in MEN],flush=True)
for i,t in enumerate((.4,1.6)):
    ANIM['s1a'](t,int(t*24))
    for m,(p,x,y,rz,sd,rk) in enumerate(MEN):
        P=p.a.Pw; c=(P[p.a.I['LeftHand']]+P[p.a.I['RightHand']])/2; view(Vector(c)+Vector((.35 if m==0 else -.3,-1.15,.10)),Vector(c)+Vector((0,0,.03)),45,8,None,0,0); FILL.data.energy=400; r.filepath=f'/tmp/hv{m}{i}.png'; bpy.ops.render.render(write_still=True)
