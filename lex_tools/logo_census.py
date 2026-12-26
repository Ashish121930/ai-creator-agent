"""Collect the logos of 3D / how-it-works channels, big and small, with their numbers."""
import os,sys,json,requests,time
K=os.environ['YOUTUBE_API_KEY']; B='https://www.googleapis.com/youtube/v3/'; O=sys.argv[1]; os.makedirs(O,exist_ok=True)
def g(p,**q):
    r=requests.get(B+p,params={**q,'key':K},timeout=30); 
    if r.status_code!=200: print(p,r.status_code,r.text[:200]); return {}
    return r.json()
H='zackdfilms JaredOwen Lesics BranchEducation ProfessorofHow Animagraffs Deconstructed Thomas_Schwenke BlenderGuru kurzgesagt veritasium TheInfographicsShow RealEngineering primalspace practicalengineering MegaBuilds SmarterEveryDay neoexplains fern-tv hoogyoutube 3DLivingStudio AiTelly SabinCivil NewMindChannel InterestingEngineering Sciencephile RiddleTV WIREDUK Art-of-engineering EngineeringExplained howstuffworks TechVision MechanicalAnimations simplehistory Mustard ScienceABC BrightSide WhatIf RealScience nucleusmedicalmedia warrenfilms Imperial_War HowItsMade StuffMadeHere Wendoverproductions lookinside'.split()
C={}
def add(d,src):
    for c in d.get('items',[]):
        s=c['statistics']; C.setdefault(c['id'],dict(id=c['id'],name=c['snippet']['title'],handle=c['snippet'].get('customUrl',''),subs=int(s.get('subscriberCount',0)),videos=int(s.get('videoCount',0)),desc=c['snippet']['description'][:160],logo=c['snippet']['thumbnails']['high']['url'],src=src))
for h in H: add(g('channels',part='snippet,statistics',forHandle='@'+h),'handle')
Q=['3d animation how it works','how it works 3d cutaway explained','3d documentary animation explained shorts','what is inside 3d animation','engineering explained 3d animation','how things work 3d shorts','history explained in 3d animation','science explained 3d animation shorts']
n={}
for q in Q:
    for o in('relevance','viewCount'):
        d=g('search',part='snippet',type='video',q=q,order=o,maxResults=50,relevanceLanguage='en',regionCode='US',publishedAfter='2025-01-01T00:00:00Z')
        for i in d.get('items',[]): c=i['snippet']['channelId']; n[c]=n.get(c,0)+1
L=[c for c,_ in sorted(n.items(),key=lambda x:-x[1]) if c not in C][:200]
for i in range(0,len(L),50): add(g('channels',part='snippet,statistics',id=','.join(L[i:i+50])),'search')
R=sorted(C.values(),key=lambda c:-c['subs'])
for c in R:
    c['hits']=n.get(c['id'],0)
    try: open(f"{O}/{c['id']}.jpg",'wb').write(requests.get(c['logo'],timeout=30).content)
    except Exception as e: print(c['name'],e)
json.dump(R,open(O+'/channels.json','w'),ensure_ascii=False,indent=1); print(len(R))
