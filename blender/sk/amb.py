"""beds of sound that follow the sets of a long film, plus a soft whoosh on the cuts that need one"""
import re
def shots(film):
    s=open(film).read(); g=re.search(r"SH=dict\((.*?)\)\n",s,re.S).group(1); return [(k,z,float(a),float(b)) for k,z,a,b in re.findall(r"(\w+)=\('(\w+)',([\d.]+),([\d.]+)\)",g)]
def runs(SH):
    R=[]
    for k,z,a,b in SH:
        if R and R[-1][0]==z: R[-1][2]=b
        else: R.append([z,a,b])
    return R
def beds(m,s,SH,T):
    for z,a,b in runs(SH):
        for fn,g in T.get(z,()): m.add(a,fn(b-a+.35),g)
def cuts(m,s,SH,skip=(),g=.10):
    for i,(k,z,a,b) in enumerate(SH):
        if i and k not in skip: m.add(max(0,a-.16),s.whoosh(.42,220+60*(i%4),1500+350*(i%5)),g*(1.25 if z!=SH[i-1][1] else .7))
