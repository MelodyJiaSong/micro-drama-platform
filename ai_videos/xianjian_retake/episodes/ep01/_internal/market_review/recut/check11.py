from route11 import *
for i,inds in [(7,[365,390,405,430,447,456,465,480,490,500,520,535]),(17,[1,8,17,26,36,45,52,62,75,88,99,115]),(13,[1,18,32,56,70,104,121,140]),(10,[350,360,383,406,427,439,476,491])]:
 p=ed[i]['source'];n=round(float(next(k for k in probe(p) if k['codec_type']=='video')['duration'])*24);print(i,n);ix=[h for h in inds if h<n]
 p=part(dict(path=p,sha=sha(p),frames=[0,max(ix)+1],count=max(ix)+1,key=ed[i]['key'],fx=''))
 sheet('cl11_'+str(i),take(p,ix),[(k,str(k))for k in ix],4,294)
for i in [7,8,11,14]:
 x=have(i);print(i,x['path'],probe(x['path'])[0]['duration'])
print([(x['id'],x['text'],round(x['a'],1),round(x['b'],1)) for x in read(out/'edit.json')['cues']if x['a']<155])
