"""finish a Short: python post.py PROJ OUT.mp4   (needs frames in /home/claude/sr/PROJ, the word times and the voice)"""
import sys,os,json,re,subprocess,numpy as np,cv2,importlib.util
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import sfx
from sfx import *
P,OUT=sys.argv[1:3]; sp=importlib.util.spec_from_file_location('cfg',f'{HERE}/../{P}/post_cfg.py'); C=importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
WD=getattr(C,'WIDE',False); W,H,FPS=(1920,1080,24) if WD else (1080,1920,30); FR=f'/home/claude/sr/{P}/'; VO=C.VOICE; D=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',VO],capture_output=True,text=True).stdout); NF=round(D*FPS)
# ---- captions: up to 3 words, the spoken one turns yellow
FIX=dict(getattr(C,'FIX',{})); w=[]
for q,a,b in json.load(open(C.WORDS)):
    q=q.strip()
    if w and q and (q[0] in ',.%\'' or q.startswith('-')) : w[-1][0]+=q; w[-1][2]=b; continue
    for k,v in FIX.items(): q=q.replace(k,v)
    q and w.append([q,a,b])
G=[];g=[]
for x in w:
    if g and (len(g)>=3 or sum(len(q[0])+1 for q in g)+len(x[0])>15 or x[1]-g[-1][2]>.35 or g[-1][0][-1] in '.?!,'): G.append(g); g=[]
    g.append(x)
G.append(g); F=ImageFont.truetype(HERE+'/Montserrat.ttf',86); 
try: F.set_variation_by_axes([900])
except Exception: pass
def pic(g,act):
    T=[q[0].upper().rstrip('.,') for q in g]; sz=86; f=F; sw=lambda f:sum(f.getlength(x) for x in T)+f.getlength(' ')*.9*(len(T)-1); L=sw(f); s=min(1,930/L); im=Image.new('RGBA',(W,200),(0,0,0,0)); d=ImageDraw.Draw(im); f=F.font_variant(size=int(sz*s)); 
    try: f.set_variation_by_axes([900])
    except Exception: pass
    x=(W-sw(f))/2
    for i,q in enumerate(T): d.text((x,100),q,font=f,fill=(255,214,20,255) if i==act else (255,255,255,255),stroke_width=11,stroke_fill=(8,10,18,255),anchor='lm'); x+=f.getlength(q)+f.getlength(' ')*.9
    a=np.asarray(im).astype(np.float32)/255; return a[...,:3],a[...,3:]
CA=[]
for i,g in enumerate([] if WD else G):
    end=min(g[-1][2]+.25,G[i+1][0][1] if i+1<len(G) else 1e9); 
    for j,q in enumerate(g): CA.append((q[1] if j else g[0][1],g[j+1][1] if j+1<len(g) else end,g[0][1],*pic(g,j)))
CA=[] if WD else CA
Y0=getattr(C,'CAPY',1310); LB=getattr(C,'LABELS',[]); _lc={}
def lab(txt,sz):
    if (txt,sz) not in _lc:
        f=F.font_variant(size=sz); f.set_variation_by_axes([900]); im=Image.new('RGBA',(W,sz*2),(0,0,0,0)); ImageDraw.Draw(im).text((W/2,sz),txt,font=f,fill=(255,255,255,255),stroke_width=max(8,sz//12),stroke_fill=(8,10,18,255),anchor='mm'); a=np.asarray(im).astype(np.float32)/255; _lc[txt,sz]=(a[...,:3],a[...,3:])
    return _lc[txt,sz]
# ---- sound
m=Mix(D); C.sound(m,sfx); vo=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',VO,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float); vo=vo/np.abs(vo).max()*.86; L=int(D*SR); vo=np.pad(vo,(0,max(0,L-len(vo))))[:L]

def _mus(f,ss,d):
    q=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-stream_loop','-1','-ss',str(ss),'-i',f,'-t',str(d),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float); return q/(np.sqrt((q**2).mean())+1e-9)
if hasattr(C,'MUSEG'):   # (start, end, file, seconds into the file, level)
    mu=np.zeros(L+SR*9)
    for a,b,f,ss,g_ in C.MUSEG: q=_mus(f,ss,b-a+3); k=len(q); q=q*np.minimum(1,np.arange(k)/(SR*2.5))*np.minimum(1,(k-np.arange(k))/(SR*3.)); i=int(a*SR); q=q[:len(mu)-i]; mu[i:i+len(q)]+=q*g_*.030
    mu=mu[:L]
else: mu=_mus(C.MUSIC,getattr(C,'MUS_AT',0),D+1); mu=np.pad(mu,(0,max(0,L-len(mu))))[:L]*.030*getattr(C,'MUS',1.)
_c=np.cumsum(np.r_[0,vo**2]); _i=np.arange(L); e=np.sqrt(np.maximum(0,(_c[np.minimum(L,_i+2400)]-_c[np.maximum(0,_i-2400)])/4800)); duck=1-.45*np.clip(e/.08,0,1); mu*=duck; ed=np.minimum(1,np.arange(L)/2400)*np.minimum(1,(L-np.arange(L))/(SR*.5)); x=(vo+(mu+m.x[:L]*getattr(C,'SFX',.8)*(1-.35*np.clip(e/.08,0,1)))*ed); x=np.tanh(x*1.05)/1.05
import wave; wf=wave.open(f'/tmp/{P}.wav','wb'); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((np.clip(x,-1,1)*32000).astype(np.int16).tobytes()); wf.close()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'/tmp/{P}.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000','-t',str(NF/FPS),'-c:v','libx264','-preset','medium','-crf','17','-maxrate','18M','-bufsize','30M','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-ac','2','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vg=1-.16*np.clip(((xx/W-.5)**2*1.4+(yy/H-.5)**2*1.6),0,1); vg=np.repeat(vg[...,None],3,2); last=np.zeros((H,W,3),np.uint8); miss=0; BL=getattr(C,'BLOOM',.28)
for i in range(NF):
    im=cv2.imread(FR+'%05d.png'%i)
    if im is None: miss+=1; im=last
    if im.shape[1]!=W: im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4); im=cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),1.1),-.35,0)
    last=im; T=i/FPS; o=cv2.multiply(im,vg,dtype=cv2.CV_8U); b=cv2.GaussianBlur(cv2.resize(cv2.subtract(im,(175,)*4),(W//4,H//4)),(0,0),6); o=cv2.addWeighted(o,1,cv2.resize(b,(W,H)),BL,0); o=cv2.cvtColor(o,cv2.COLOR_BGR2RGB)
    for a,b_,g0,c,al in CA:
        if a<=T<b_:
            k=min(1,(T-g0+.034)/.12); s=.82+.18*(1-(1-k)**3)+.05*np.sin(np.pi*k)
            if k<1: M=np.float32([[s,0,(1-s)*W/2],[0,s,(1-s)*100]]); c=cv2.warpAffine(c,M,(W,200)); al=cv2.warpAffine(al,M,(W,200))[...,None]
            r=o[Y0-100:Y0+100].astype(np.float32); o[Y0-100:Y0+100]=np.clip(r*(1-al)+c*al*255,0,255).astype(np.uint8); break
    for a,b_,txt,y,sz in LB:
        if a<=T<b_:
            c,al=lab(txt(T) if callable(txt) else txt,sz); k=min(1,(T-a+.034)/.16)*min(1,(b_-T)/.12); dy=int(30*(1-k)**2); y0=y-sz+dy; r=o[y0:y0+2*sz].astype(np.float32); o[y0:y0+2*sz]=np.clip(r*(1-al*k)+c*al*255*k,0,255).astype(np.uint8)
    if hasattr(C,'overlay'): o=C.overlay(o,T)
    for a,b_,big,sm_ in getattr(C,'NOTES',[]):   # small honest notes, lower left
        if a<=T<b_:
            if (big,sm_) not in _lc:
                im=Image.new('L',(W,150),0); d=ImageDraw.Draw(im); y=8
                if big: f=F.font_variant(size=42); f.set_variation_by_axes([800]); d.text((80,y),big,font=f,fill=255); y+=60
                f=F.font_variant(size=26); f.set_variation_by_axes([600]); d.text((82,y),sm_,font=f,fill=225); q=np.asarray(im).astype(np.float32)/255; _lc[big,sm_]=(q[...,None],cv2.GaussianBlur(q,(0,0),7)[...,None]*.8)
            q,s=_lc[big,sm_]; k=min(1,(T-a)/.35)*min(1,(b_-T)/.35); r=o[H-190:H-40].astype(np.float32)*(1-s*k); o[H-190:H-40]=np.clip(r*(1-q*k)+q*k*np.float32([240,244,248]),0,255).astype(np.uint8)
    p.stdin.write(o.tobytes())
p.stdin.close(); p.wait(); print('done missing',miss,'of',NF)
