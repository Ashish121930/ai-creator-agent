import subprocess,numpy as np,json,re,wave
SR=48000
def rd(f): return np.frombuffer(subprocess.run(f'ffmpeg -loglevel error -i {f} -ac 1 -ar {SR} -f f32le -'.split(),capture_output=True).stdout,np.float32).copy()
T=rd('../voice.mp3');X={k:rd(k+'.mp3') for k in 'ABCD'};X['T']=T
W={k:json.load(open(k+'.json')) for k in 'ABC'}
env=lambda x:np.sqrt(np.convolve(x**2,np.ones(480)/480,'same'))
E={k:env(v) for k,v in X.items()}
def quiet(k,a,b):   # quietest 10ms between two times
    i,j=int(a*SR),int(b*SR); return (i+int(np.argmin(E[k][i:j])))/SR
def wt(k,phrase):   # start,end of phrase and end of the previous word
    n=lambda s:re.sub(r"[^a-z']",'',s.lower()); p=[n(q) for q in phrase.split()]; w=W[k]
    for i in range(len(w)-len(p)+1):
        if [n(q['text']) for q in w[i:i+len(p)]]==p: return w[i]['start'],(w[i-1]['end'] if i else 0),w[i+len(p)-1]['end']
    raise SystemExit(phrase)
out=[];pos=0;words=[]
def add(k,a,b,gap=0):
    global pos
    s=X[k][int(a*SR):int(b*SR)].copy(); f=240; s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f)
    for w in W.get(k,[]):
        if a-.05<=w['start']<b: words.append([w['text'],round(pos+w['start']-a,3),round(pos+min(w['end'],b)-a,3)])
    out.append(s); pos+=len(s)/SR
    if gap: out.append(np.zeros(int(gap*SR),np.float32)); pos+=int(gap*SR)/SR
def cut(k,phrase): s,p,_=wt(k,phrase); return quiet(k,p,max(s,p+.05))
G={}
add('T',0,12.6,.40); add('D',8.0,11.6,.42)          # new Tom sentence, same place in the picture
add('T',17.22,34.93); G['hook_insert']=pos
W['T']=[]
a0=cut('A','Even the king'); add('A',0,quiet('A',3.5,4.1),.45)
G['stone']=pos; add('T',34.97,len(X['T'])/SR-.02,.35)
def run(k,marks,first,last):
    pts=[first]+[cut(k,m) for m,_,_ in marks]+[last]
    for i in range(len(pts)-1):
        g=marks[i][1] if i<len(marks) else 0
        add(k,pts[i],pts[i+1],g)
        if i<len(marks): G[marks[i][2]]=pos
G['king']=pos
run('A',[("He's got one shot",.45,'hall'),('Now look at',.15,'smoke'),('Up here',.35,'roof'),('So why bury',.5,'ash'),('In towns',.1,'curfew'),("Now the light's",.3,'dark'),("But Tom isn't",.45,'human'),('So Tom squeezes',.1,'squeeze'),("It doesn't last",.25,'leak')],a0,len(X['A'])/SR-.02)
out.append(np.zeros(int(.7*SR),np.float32));pos+=.7;G['lord']=pos
run('B',[('He turns his back',.3,'bed'),('No wind',1.0,'nowind'),('Same',.1,'glow'),("It's perfect",.6,'pee'),('This is the bathroom',.25,'garderobe'),("By the time he's",.8,'coals'),("Tom's job",.3,'tomjob'),('He picks a corner',.1,'corner'),('A corner Some',.2,'list'),('The lord paid',.35,'paid')],0,len(X['B'])/SR-.02)
out.append(np.zeros(int(1.2*SR),np.float32));pos+=1.2;G['morning']=pos
run('C',[('It even works',.7,'snow'),('Now look at us',.4,'house'),('So quit heating',.1,'quit'),('Tom never',.3,'smaller'),("But here's what",.9,'roman'),("That's next",.35,'cta'),],0,len(X['C'])/SR-.02)
x=np.concatenate(out); G['end']=len(x)/SR
o=wave.open('full.wav','wb');o.setparams((1,2,SR,0,'NONE',''));o.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes());o.close()
json.dump({'marks':G,'words':words},open('times.json','w'))
for k,v in G.items(): print(k,round(v,2),end=' | ')
