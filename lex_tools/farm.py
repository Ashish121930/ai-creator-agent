"""LookInside render farm: split a film evenly over free GitHub machines, bring the frames back, render only what is missing.
  python farm.py go PROJECT OUT [--shots u2,b1] [--head N] [--machines 20] [--spp 28] [--w 1920]
  python farm.py plan PROJECT "u2:0-99;b1:0-20" MACHINES      (runs inside the workflow)
PROJECT = folder in blender/ whose film.py has SH=dict(shot=('set',t0,t1),...). blender/PROJECT/costs.json holds measured seconds per frame.
Each machine gets an equal share of measured WORK (not frames), as consecutive frames of as few sets as possible, so scenes load once."""
import sys,os,re,json,subprocess,time,argparse,zipfile,io,glob
R='Ashish121930/ai-creator-agent'; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LOAD=25
def shots(proj):
    q=open(f'{ROOT}/blender/{proj}/film.py').read(); f=re.search(r'^FPS=(\d+)',q,re.M); f=int(f[1]) if f else 24
    return {m[0]:(m[1],round(float(m[2])*f),round(float(m[3])*f)) for m in re.findall(r"(\w+)=\('(\w+)',([\d.]+),([\d.]+)\)",q)}
def costs(proj):
    try: return json.load(open(f'{ROOT}/blender/{proj}/costs.json'))
    except OSError: return {}
def ranges(L):
    o=[]
    for x in sorted(L):
        if o and x==o[-1][1]+1: o[-1][1]=x
        else: o.append([x,x])
    return ','.join(f'{a}-{b}' for a,b in o)
def parse(j):
    for q in j.split(';'):
        if q:
            s,f=q.split(':'); yield s,[x for p in f.split(',') for x in range(int(p.split('-')[0]),int(p.split('-')[-1])+1)]
def plan(proj,jobs,n):
    S=shots(proj); C=costs(proj); d=sorted(C.values())[len(C)//2] if C else 120.
    F=[(S[s][0],s,f,C.get(s,d)) for s,fr in parse(jobs) for f in fr]; F.sort(key=lambda x:x[0]); tot=sum(x[3] for x in F); n=max(1,min(n*3 if tot>n*1800 else n,len(F),240)); P=[[] for _ in range(n)]; w=0
    for x in F: P[min(n-1,int((w+x[3]/2)/tot*n))].append(x); w+=x[3]
    out=[]
    for p in P:
        if not p: continue
        g={}
        for st,s,f,c in p: g.setdefault(st,{}).setdefault(s,[]).append(f)
        out.append(dict(jobs='/'.join(';'.join(f'{s}:{ranges(f)}' for s,f in q.items()) for q in g.values()),est=round((sum(x[3] for x in p)+LOAD*len(g))/60,1)))
    return out
def api(*a,raw=False):
    for k in range(5):
        r=subprocess.run(['gh','api',*a],capture_output=True)
        if r.returncode==0: return r.stdout if raw else r.stdout.decode()
        time.sleep(3*(k+1))
    raise SystemExit(r.stderr.decode()[:400])
def missing(proj,out,only,head):
    S=shots(proj); j=[]
    for s,(st,a,b) in S.items():
        if only and s not in only: continue
        m=[f for f in range(b-a)[:head or None] if not os.path.exists(f'{out}/{a+f:05d}.png')]
        if m: j.append(f'{s}:{ranges(m)}')
    return ';'.join(j)
def go(A):
    os.makedirs(A.out,exist_ok=True); only=A.shots.split(',') if A.shots else None
    for att in range(3):
        j=missing(A.proj,A.out,only,A.head)
        if not j: print('all frames ready'); return
        P=plan(A.proj,j,A.machines); print(f'round {att+1}: {sum(len(f) for _,f in parse(j))} frames, {len(P)} machines, about {sum(p["est"] for p in P)/min(len(P),A.machines):.0f} min of rendering',flush=True)
        h=sum(p['est'] for p in P)/min(len(P),A.machines)/60
        if h>A.max_hours:
            C=costs(A.proj); fr={s:len(f) for s,f in parse(j)}; n=sum(fr.values()); lim=A.max_hours*3600*A.machines/n
            print(f'STOPPED: about {h:.1f} h, limit {A.max_hours} h. Average must be {lim:.0f} s per frame. Scenes to make lighter first:')
            for s in sorted(fr,key=lambda s:-C.get(s,120)*fr[s])[:12]: print(f'  {s}: {C.get(s,120):.0f} s x {fr[s]} frames = {C.get(s,120)*fr[s]/3600/A.machines:.1f} h')
            return
        t0=time.time(); W=f'repos/{R}/actions/workflows/farm.yml'; old=api(W+'/runs?per_page=1','-q','.workflow_runs[0].id // 0').strip()
        api('-X','POST',W+'/dispatches','-f','ref=main','-f',f'inputs[proj]={A.proj}','-f',f'inputs[jobs]={j}','-f',f'inputs[machines]={A.machines}','-f',f'inputs[spp]={A.spp}','-f',f'inputs[w]={A.w}')
        while (i:=api(W+'/runs?per_page=1','-q','.workflow_runs[0].id // 0').strip())==old: time.sleep(4)
        print('run',i,flush=True); got=set(); end=False
        while True:
            for l in api('--paginate',f'repos/{R}/actions/runs/{i}/artifacts?per_page=100','-q','.artifacts[]|(.id|tostring)').split():
                if l in got: continue
                z=zipfile.ZipFile(io.BytesIO(api(f'repos/{R}/actions/artifacts/{l}/zip',raw=True))); got.add(l)
                for n in z.namelist():
                    if re.fullmatch(r'\d{5}\.png',n): open(f'{A.out}/{n}','wb').write(z.read(n))
                print(f'{(time.time()-t0)/60:.1f} min: {len(got)}/{len(P)} machines done, {len(glob.glob(A.out+"/*.png"))} frames here',flush=True)
            if end: break
            end=api(f'repos/{R}/actions/runs/{i}','-q','.status').strip()=='completed'; end or time.sleep(15)
    print('still missing:',missing(A.proj,A.out,only,A.head)[:500])
if __name__=='__main__':
    if sys.argv[1]=='plan': print(json.dumps(plan(sys.argv[2],sys.argv[3],int(sys.argv[4])))); sys.exit()
    p=argparse.ArgumentParser(); p.add_argument('cmd'); p.add_argument('proj'); p.add_argument('out'); p.add_argument('--shots'); p.add_argument('--head',type=int,default=0); p.add_argument('--machines',type=int,default=20); p.add_argument('--max-hours',type=float,default=5); p.add_argument('--spp',type=int,default=28); p.add_argument('--w',type=int,default=1920); go(p.parse_args())
