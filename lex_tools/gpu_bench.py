"""Time the castle film's frames on a free Kaggle GPU and bring the pictures back.  python gpu_bench.py --out out"""
import argparse,json,os,subprocess,tempfile,time
ap=argparse.ArgumentParser(); ap.add_argument('--out',default='out'); ap.add_argument('--ref',default='main'); ap.add_argument('--quick',action='store_true'); A=ap.parse_args()
U='thedetectivelex'; K='lookinside-gpu-quick' if A.quick else 'lookinside-gpu-bench'
def sh(*c):
    r=subprocess.run(c,capture_output=True,text=True); return (r.stdout+r.stderr).strip()
CODE=r'''
import subprocess,os,time
def run(c,**k): print('$',c,flush=True); t=time.time(); r=subprocess.run(c,shell=True,capture_output=True,text=True,**k); print((r.stdout+r.stderr)[-2500:],round(time.time()-t),'s',flush=True)
run('nvidia-smi -L; nproc; free -g|head -2')
run('git clone -q --depth 1 -b REF https://github.com/Ashish121930/ai-creator-agent /tmp/r')
run('pip install -q uv; uv venv -q -p 3.13 /tmp/v; uv pip install -q -p /tmp/v/bin/python bpy==5.3.1 numpy scipy opencv-python-headless')
run('apt-get update -qq; apt-get install -y -qq libegl1 libgl1 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 >/dev/null')
O='/kaggle/working'
J=['hall2|u2:0.3,120,121,122','bed2|b1:0.3,60,61,62','gard|c2:0.3,60,61,62','igloo|g1:0.3,60,61,62']
def job(dev,name,j,spp,env,to=900):
    e=dict(os.environ,CUDA_VISIBLE_DEVICES=str(dev),**env); f=open(f'{O}/{name}.txt','w')
    return subprocess.Popen(['timeout',str(to),'/tmp/v/bin/python','film.py','--jobs',j.split('|')[1],'--w','1920','--spp',str(spp),'--out',f'{O}/{name}'],cwd='/tmp/r/blender/castle',env=e,stdout=f,stderr=subprocess.STDOUT)
Q=[]; QUICK=0; TB=time.time()
for j in J:
    s=j.split('|')[0]
    Q+=[(f'{s}_optix28',j,28,dict(GPU='OPTIX')),(f'{s}_optix96',j,96,dict(GPU='OPTIX')),(f'{s}_eevee64',j,64,dict(ENG='EEVEE'))]
if QUICK: Q=[('gard_cuda28','x|c2:60,61,62',28,dict(GPU='CUDA'),240),('gard_optix28','x|c2:60,61,62',28,dict(GPU='OPTIX'),240),('hall2_cuda28','x|u2:120,121,122',28,dict(GPU='CUDA'),300),('hall2_optix28','x|u2:120,121,122',28,dict(GPU='OPTIX'),300),('gard_eevee','x|c2:60,61,62',32,dict(ENG='EEVEE'),120)]
slot=[None,None]
while Q or any(slot):
    for i in (0,1):
        if slot[i] and slot[i][0].poll() is not None:
            n=slot[i][1]; print('==',n,round(time.time()-TB),flush=True); run(f'tail -c 1500 {O}/{n}.txt'); slot[i]=None
        if not slot[i] and Q: q=Q.pop(0); slot[i]=(job(i,*q),q[0])
    time.sleep(2)
print('ALLDONE')
'''.replace('REF',A.ref).replace('QUICK=0','QUICK=%d'%A.quick)
d=tempfile.mkdtemp(); open(d+'/k.py','w').write(CODE)
json.dump(dict(id=f'{U}/{K}',title=K,code_file='k.py',language='python',kernel_type='script',is_private=True,enable_gpu=True,enable_internet=True,dataset_sources=[],competition_sources=[],kernel_sources=[]),open(d+'/kernel-metadata.json','w'))
print(sh('kaggle','quota')[:600]); print(sh('kaggle','kernels','push','-p',d,'--accelerator','NvidiaTeslaT4'),flush=True); t0=time.time(); last=''
while time.time()-t0<(25 if A.quick else 100)*60:
    time.sleep(20); s=sh('kaggle','kernels','status',f'{U}/{K}').splitlines()[-1]
    if s!=last: print(round(time.time()-t0),s,flush=True); last=s
    if any(x in s.lower() for x in('complete','error','cancel')): break
os.makedirs(A.out,exist_ok=True); print(sh('kaggle','kernels','output',f'{U}/{K}','-p',A.out)[-1500:])
for f in sorted(os.listdir(A.out)):
    if f.endswith('.log'):
        try: print(''.join(x['data'] for x in json.load(open(A.out+'/'+f)) if x.get('stream_name')=='stdout'))
        except Exception as e: print(open(A.out+'/'+f).read()[-9000:])
