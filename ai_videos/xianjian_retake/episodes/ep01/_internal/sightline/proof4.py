from film4 import *
from PIL import Image
prog=check3.run('face-across-cut')
points=[]
for name,head,nose,partner in [('37.52',[875,1032,124],[878,183],351),('38.32',[729,865,119],[737,182],415)]:
 p=q/'heads'/(name+'.png')
 m=dict(head=head,nose=nose,partner_x=partner)
 with Image.open(p)as img:
  assert list(img.size)==[1280,720] and img.mode=='RGB'
  v=prog['offset'](img,m)
 points.append(dict(at=name,path=rel(p),sha256=sha(p),marks=m,offset=v))
print([h['offset']for h in points])
assert prog['compare'](*(i['offset']for i in points))
for k in keys2:
 m=read(live(k)/'manifest.json')
 assert m['prompt_sha256']==read(q/'scope.json')['packs'][k]['prompt']
 rec=read(q/'ledger'/(k+'.json'))
 assert sha(root/rec['path'])==rec['sha']
 assert rec['path']in read(stg(2)/'edl.json')['sources']
assert list(sorted(p.stem for p in(q/'ledger').glob('*.json')))==sorted(keys2)
assert all(sha(root/e['file'])==e['sha256'] for e in read(stg(2)/'edl.json')['sources'].values())
assert sha(movie(2))==read(q/'matched.json')['now']
assert read(stg(2)/'speech.json')['sha']==sha(movie(2))
save(q/'final_review.json',dict(at=stamp(),tested=dict(packs=rel(q/'flow.json'),frame_rule='TC-0045',offsets=points,scope='同侧双人镜头，仅判断脸的大方向。',video=sha(movie(2)),independent=rel(work/('sightline_frame_'+sha(movie(2))[:10]+'.json'))),before_after=rel(q/'matched.json'),checkpoints=['S2 8.0秒老板娘看着青年，8.5秒青年回视。迎客保留原三人广角，裁去补拍多余客人。','14.28秒已看向逍遥，约14.43秒呼名，14.58秒青年回头。','37.52及38.32秒首领侧面对画左青年。42.41秒交钱近景仍朝左，45秒青年看向右边首领。','51.9秒听到五百文，远程整段识别漏五百，单条转写完整。'],limitations=['约25–26秒和29–31秒，逍遥回话的正面近景接近镜头方向。','钱串可见，未拍清五个绳结。五百文按人物估价看。'],approval='待导演审看'))

