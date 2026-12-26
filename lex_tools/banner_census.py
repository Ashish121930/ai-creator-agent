import os,sys,json,requests
O=sys.argv[1]; os.makedirs(O,exist_ok=True); ids=json.load(open('lex_tools/banner_ids.json'))
r=requests.get('https://www.googleapis.com/youtube/v3/channels',params=dict(part='snippet,statistics,brandingSettings',id=','.join(ids),maxResults=50,key=os.environ['YOUTUBE_API_KEY'])).json()
m=[]
for c in r.get('items',[]):
    u=c['brandingSettings'].get('image',{}).get('bannerExternalUrl'); m.append(dict(name=c['snippet']['title'],subs=int(c['statistics'].get('subscriberCount',0)),id=c['id'],banner=bool(u)))
    if u: open(f"{O}/{c['id']}.jpg",'wb').write(requests.get(u+'=w1707-fcrop64=1,00005a57ffffa5a8-k-c0xffffffff-no-nd-rj').content)
json.dump(m,open(O+'/m.json','w')); print(m, r.get('error'))
