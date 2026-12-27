sm('uwat',(.02,.24,.40),.05,alpha=.42,coat=1.,emit=(.01,.15,.32,.15)); sm('ubed',(.42,.27,.15),.85,nor='carpet_n',ns=.06,nst=.4,grime=.3,gs=.04); sm('ubox',(.95,.50,.13),.5,emit=(1,.42,.06,.35)); UO=-243; UN=[]
UN.append(ob(P_().rbox('uwat',(0,UO+60,-7.),(400,120,14),0,1).make('uw'))); UN.append(ob(P_().rbox('ubed',(0,UO+60,-84),(400,120,140),0,1).make('ub'))); p=P_()
for j in range(4): p.rbox('ubox',(0,UO+1.,-25.4-3.7*j),(52,34,3.6),.2,1)
UN.append(ob(p.make('ux'))); UN.append(ob(P_().rbox('ston',(0,UO+1.5,-11),(44,30,25),.2,1).make('us')))
def f2(t,x,u): SEA.hide_render=True; ships(t,False); hide([BR],False); hide(CS+TW9+[CITY]); hide(UN,False); q=smooth(u); view(V3((36-22*q,UO-185+10*q,4-6*q))+hand(t,40),V3((0,UO,1-9*q)),30)
ANIM['f2']=f2
