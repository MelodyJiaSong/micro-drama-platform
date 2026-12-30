from inventory import *
plans=read(w/'design.json')
for k,sc,sid,n,a,b,f,v in iterate():
 if k=='s44':continue
 r=plans[k][n]
 if k=='ep03_s31' and a['id'] in ('st20','st22'):
  a['characterPackages']={'绿叶小妖':'c72_base-01'}
  r['actors']=[dict(plans[k][18]['actors'][0],face='前方偏左',target=None,x=0,y=0)]
  r.update(eye=.51,dist=2.15,lens=52+n*.04,close=True)
 if k=='s45' and n in [3,5]:r['actors'][0]['face']='前方偏左'
 if a['unresolved'] and (sc['part']!='extra' or (k,n+1) in [('s151',1),('s184',1),('s252',2),('s304',5),('s304',7)] or k=='s194'):
  a['unresolved']=[]
save(sel,doc);save(w/'design.json',plans)
