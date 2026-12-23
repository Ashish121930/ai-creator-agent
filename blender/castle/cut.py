s=open('../hall.py').read()
def cut(a,b): i=s.index(a); return s[i:s.index(b,i)]
o='''"""Castle film: shared materials, people, fire, breath, snow."""
import os,sys,math,time,random
HERE_=os.path.dirname(os.path.abspath(__file__)); NY=next(p for p in(HERE_+'/../beforeac','/home/claude/nyc') if os.path.exists(p+'/kit.py')); sys.path.insert(0,NY); os.environ.setdefault('FOGD','[200,900,0]'); sys.path.insert(0,HERE_)
from moves import *
import kit
from kit import R as KR
pi=math.pi; PL=False; T00=time.time()
sys.path.append('/usr/local/lib/python3.13/dist-packages/bpy/5.3/python/lib/python3.13/site-packages')
for q_ in sys.path[:]:
    if os.path.isdir(q_+'/bpy/5.3/python/lib/python3.13/site-packages'): sys.path.append(q_+'/bpy/5.3/python/lib/python3.13/site-packages')
import openvdb,hairgen
'''
o+=cut("def blocks(","blocks('ash'")+cut("blocks('ash'","# ---- shell")
o+="rr=random.Random(5)\n"+cut("def rock(","for i in range(15): a=2*pi*i/15")
o+=cut("M['log']=pbr","for q in((.35,.92")
o+='''em,ee=emis('ember',(1,.20,.025),22); M['ember']=em
'''
o+=cut("def straw(","def onfloor")
o+=cut("def plainmat","def pallet").replace("PM=plainmat()\n","")
o+=cut("def pallet(","r=random.Random(3)")
o+=cut("M['cloak']=pbr","X=np.load(CF_)['v'];")
open('common.py','w').write(o+open('common_tail.py').read())
