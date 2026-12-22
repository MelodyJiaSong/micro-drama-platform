from movies7 import *
def update(k):
 doc=read(cc);rows=read(directory(k)/'preview.json')['items'];mapping={i['shot']:i for i in rows}
 save(w7/('shots_before_%d.json'%k),[x for g in doc['groups']for c in g['cards']for x in c.get('shots',[])if x.get('scene','') in {i['chapter']for i in rows}])
 n=0
 for g in doc['groups']:
  for c in g['cards']:
   for t in c.get('shots',[]):
    key=t.get('scene','')+'_'+t.get('shot','')
    if key not in mapping:continue
    if k==1 and not any(s in t['image']for s in ('s1_pulse_cut','ep01_gaze_cut')):continue
    i=mapping[key];assert (root/i['image']).exists()
    t.update(image=i['image'],title=i['title'].split(' · ',1)[-1]);n+=1
 compact5(cc,doc);print('updated',n)
if __name__=='__main__':update(int(sys.argv[1]))
