from scan9 import *
z=read(pg/'ep03_arc_v1/preview.json');v3=read(pg/'ep02_arc_v3/audio_preview.json');ch=[s for s in v3['items']if int(s['chapter'][1:])>=17]
print(len(z['items']),len(ch),z['sha256']==sha(z['video']),z['video'])
for x,y in zip(z['items'],ch):
 if x['chapter']!=y['chapter'] or abs(x['t']-(y['t']-303.9166667))>.01:print('drift',x['title'],y['title'])
pairs=[(round(t*24),str(t)) for t in [0.5,22,38.5,65,108,111,116,151,196.8,210,220,228.6]]
data=take(z['video'],[k for k,_ in pairs]);sheet('v3test',data,pairs,4,290)
print('tail',z['items'][-1]['end'])
print([z['title']for z in v3['chapters'][-6:]])

