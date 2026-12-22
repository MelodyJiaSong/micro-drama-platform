from prep import *
import copy
scope=read(z/'scope.json');a=read(z/'approval.json')
doc=origin_doc(drama/'_internal/motion_reviews.json')
r=doc['reviews'][0]
assert r['shots']==a['material']
tasks=[read(z/'ledger'/(id+'.json'))for id in scope['primary']]
assert all(t.get('sid') for t in tasks)
r.update(approved=True,approval=rel(z/'approval.json'),status='submitted',tasks=[dict(key=t['key'],id=t['sid'])for t in tasks])
save(drama/'_internal/motion_reviews.json',doc)
r0=ep/'_internal/motion_abyss/review.json';snap(r0);q=read(r0)
q.update(state='approved_and_submitted',submitted=True,approval=rel(z/'approval.json'),next='等待正式条画面检查，白模通过不等于成片锁定。')
save(r0,q)
data=read(cc);arm=get(data,'skyblade');h=get(data,'hatch');wedge=get(data,'wedge')
def setimg(a,imgs):
 ns=[dict(label=t,path=rel(f))for t,f in imgs]
 a['images']=ns+[i for i in a['images']if i['path']not in [j['path']for j in ns]]
setimg(arm,[('青穗飞剑 · 本次实物造型',z/'stage_prop.png')])
arm['evidence']='导演已确认开场动作白模。实物造型图用于正式拍摄，整剑和细节白模仅供几何对照。'
setimg(get(data,'drealm'),[('水帘后 · 湿岩与竖井',rock)])
setimg(wedge,[('床脚外侧 · 素木',closed)])
setimg(h,[('地板合拢 · 暗缝',closed),('开口处只有一根木杆',opened)])
setimg(get(data,'bed'),[('地板合拢 · 暗缝',closed),('地板开启 · 竖杆',opened)])
compact(cc,data)
item=white/'preview.json';page=origin_doc(item)
page['tagline']='白模已确认并用作两条长镜头的动作参考。连播含游戏原声，单条无声。'
page['notes'][-1]['title']='卧房修订 · 本轮拍摄要求'
page['images']=[dict(path=i['path'],caption=i['label'])for i in arm['images']+h['images']]
for i in page['items']:i.pop('flag',None)
save(item,page)
save(z/'record.json',dict(recorded=stamp(),submitted=tasks,body=sha(z/'scope.json'),opening_ref=read(z/'videos.json'),total=sum(t['credits']for t in tasks)))
for folder in ('abyss_review_s1','abyss_review_s1_s6','abyss_photo_review'):
 p=ep/'previews'/folder/'audio_preview.json';a=origin_doc(p)
 a['motionStudy'].update(approved=True,images=page['images'])
 a['tagline']='开场白模已确认，已用于两条长镜头。下方故事板留作对照。'
 a['notes'][:3]=page['notes']
 compact(z/'reels'/folder/'audio_preview.json' if False else z/(folder+'.json'),a)
print('approved shots',len(tasks))

