from tidereel import *
from leafvoice import L,BR,dest,utterances,phrases

import tidereel as reel
O=reel.O=L;DUB=L/'used';DUB.mkdir(exist_ok=True)
allclips=reel.allclips=intro+[(BR/f'motion{n}.mp4',0,720,'null','动作预演','')for n in (32,33)]+tail
vt=[(24.73,29.38),(33.32,35.63),(37.30,40.05),(40.38,41.96)]
vwords=phrases
wordline=reel.wordline=speech0+[[x,y,('（心声）'if i in (0,1) else '')+text] for i,((x,y),text) in enumerate(zip(vt,phrases))]
old='eb70c02ba9281f1c4c486595068381a7280398fa4ccb1d736e70d24670aa69d3'
def edit():
 assert rd(tpath/'preview.json')['sha256']==old
 assert sha(BR/'draft.mp4')==old
 assert rd(BR/'timing.json')['assets']==[sha(p)for p,*_ in allclips]
 save(L/'before.json',rd(tpath/'preview.json'))
 plan=rd(BR/'plan.json')
 plan['tide32']['shots'][11]='咬牙迎战'
 save(L/'plan.json',plan)
 groups=[dict(id=k+1,text=utterances[k],parts=[dict(start=vt[j][0],end=vt[j][1],text=phrases[j])for j in segment])for k,segment in enumerate([[0],[1,2,3]])]
 assert all(''.join(y['text']for y in g['parts'])==g['text']for g in groups)
 save(L/'script.json',dict(thoughts=groups,dialogue=speech0,sourceMotion=rd(BR/'handoff.json')['allowedMotion'],audioRequest=rd(dest/'request.json')['request_id']))
 assert vt[1][0]>33.04 and vt[1][1]<35.826<36.67<vt[2][0] and vt[-1][1]<42.09
 film()
if __name__=='__main__':edit()

