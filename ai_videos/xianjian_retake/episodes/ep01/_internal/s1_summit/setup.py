from common_s import *
import copy
from tools import reference_use as guard
from playwright.sync_api import sync_playwright
assets=drama/'2_世界观人设'
ch=assets/'characters/c1_李逍遥'
eye=ch/'_internal/recast_X48/eye_review'
actor=eye.parent/'B_selected'
mug=actor/'identity.png'
front=actor/'X48B_views.png'
adir=assets/'background/dream'
outdoor=[adir/k/'views/summit'/f'{n}.png'for k,n in [('bg88_山林空地','runway'),('bg89_云海孤峰','gorge'),('bg90_玄岩深洞','falls'),('bg90_玄岩深洞','turn')]]
bp=ep/'storyboard/storyboard.json';pp=ep/'prompts.json'
cc=assets/'_internal/continuity.json';nav=cc.parent/'review_navigation.json'
reg=guard.policy_for(ep);pre=work/'before'
def back(f):
 path=pre/f.relative_to(drama)
 if not path.exists():
  path.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,path)
 return path
def compact(f,obj):
 temp=f.with_suffix('.part');temp.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8',newline='\n')
 assert temp.stat().st_size<1000000
 temp.replace(f)
def stage():
 assert next(m for m in read(work/'models.json')['models']if m['id']=='jimeng_video')['available']
 for f in [bp,pp,cc,nav,reg,drama/'production_checklist.json',drama/'production_checklist.md']:back(f)
 if not front.exists():shutil.copyfile(eye/'B/B_6.png',front)
 assert sha(front)==sha(eye/'B/B_6.png')
 save(actor/'decision.json',dict(choice='X48 B',second='ZL10 A',when=stamp(),instruction=auth,wardrobe=rel(front),sheet=sha(front),identity=sha(mug),voice=read(eye.parent/'decision.json')['voice'],usage='仅选定的服装三视图与独立中性正脸可作身份依据。表情组和整张人物卡只供审看。'))
 d=read(back(pp));s=d['content']['scenes'][0]
 assert len(s['groups'])==8 and read(pp)['content']['scenes'][1:]==d['content']['scenes'][1:]
 order=[7,24,15,20,19,26,20,17]
 face='同一位二十二岁男伙计，清俊机敏，眼裂舒展，睁眼时目光有焦点，嘴角带点狡黠，眼周正常肤色。黑高马尾、米白布带，米色麻布短衫、白色长袖、黑色护腕、黑腰封、黑绑腿和布靴。面貌依正面定妆，体态与服装依三视图。'
 common='写实真人古装院线电影，16:9满幅，摄影机跟随现场动作，正常速度，表情自然生长。外观参考只管身份衣物和场地质感，不复刻参考构图。'
 air='大银幕山地实景，清晨雨后左侧浅金斜阳，背阴青灰。真实气流扯动衣摆发带，光影随穿过云层和山阴连续变化。远山移动极缓，近松树、岩石、雾丝擦镜飞过。全程不摆拍，不悬停，不慢镜，无游戏镜头、塑料皮肤和发光轮廓。朝画右飞，一柄长直钢剑，剑尖在右，红缠柄在左。'
 body=[
 '开场即在动。林崖上青年朝右急奔，侧后方贴地跟移，咻的一声银剑从他左后追到脚边，松针被带起。仅跨一步，他轻跳，两只布靴一前一后迅速踩稳水平剑身，膝盖一屈，剑就托着他飞离悬崖。助跑至踏实一口气两秒内完成，绝不停顿。镜头伴随从侧方稍稍落在他身后，他掠过迎面松梢，崖边突然落空，大江在脚下变得很细。让一束松枝高速划过镜前收尾。',
 '紧接崖外。开场青年已站在飞剑上疾飞，双膝微屈，重心前倾，双臂不平举。近处松枝向左掠出，摄影机从侧后方一气穿出，斜俯冲越过山肩。让人物缩到全画高约二十分之一，在巨峰间划过，露出脚下千米峡谷、一线江流和下方流云。约五秒完整看见山河展开。短切侧脸，他迎风刚露一点得意，忽听背后尖啸。反向长焦中景揭开追兵，一名瘦削的银发高髻紫衣老妖婆破云追来，右边大袖横甩，甩出一弯极薄的暗紫风刃，镜头跟刃而去。第一击贴着他后脚掠过，他屈膝侧倾避开，剑尾下云海被剖开，白雾向两边翻卷。回看妖婆紧逼，再次向前挥袖，第二击越过他，猛烈砸中前方右侧山腰瀑布上方突出的岩檐。碎岩从高处倾落，崩尘遮掉前路，脚下瀑布边只剩一处黑色裂洞。让观众在一个侧全景里看清坠石和洞口的位置。他主动压低剑尖急降，贴着崖壁冲过水帘钻入洞内。切到洞内朝外看小小的人影带着水花冲入，结束在进洞的撞风声上。法术只在挥袖和撞击一瞬亮起，靠云层分开、树梢折伏、碎岩水沫显现威力，短促反光照在脸上，避免激光束和满屏紫烟。风声突然断开再接崩岩巨响。',
 '带着上一镜的水雾冲进岩廊。镜头在他的右侧，瀑布口的天光从左后掠过。突然急弯，前方湿黑岩壁扑来。他看到石壁，仰身刹停已晚。从侧面中远景一口气看清速度与距离。剑尖扎进岩台上方的一道天然斜裂缝，石屑爆开，剑向前骤停、红柄上下震动。借惯性两脚顺剑身向前滑脱，人跌上下面的岩台，剑尖始终留在同一条裂缝里，红柄伸向左。稍停，他一边仰头一边踮脚伸手，指尖离红柄还差一寸。身后一道银发老妖的暗紫大袖随风罩住镜头。先从梦外传来女人第一声轻唤。借袖子遮暗直接切真实客栈清晨床上的空手攥住被角，醒梦衔接。婶婶站在床右，右手垂握铁锅铲，俯身喊第二声。醒后只有卧房里的物件。']
 pitches=['','龙吟般的风啸、破水、落石声按距离远近变化。','']
 def update(h,i,isgrp):
  n=int(h['id'].split('st')[-1]) if not isgrp else 0
  refs=h['refs']
  for ref in refs:
   key=ref['key'].split('_')[0]
   if key=='c1'and ref['kind']=='image':ref['path']=rel(front)
   if key in ['bg88','bg89','bg90']:ref['path']=rel(outdoor[{'bg88':0,'bg89':1,'bg90':2 if i==1 else 3}[key]])
  if any(r['path']==rel(front)for r in refs):refs.insert(1,dict(key='c1B_中性正脸',role='人物定妆',kind='image',path=rel(mug)))
  if i==1:refs[:]=[r for r in refs if not r['key'].startswith('bg88')]
  t=h['text'];seconds=order[i]if isgrp or n in (24,25)else int(t.splitlines()[1][3:-1])
  h['duration']=seconds
  head='\n'.join([h['id'],f'时长：{seconds}秒','比例：16:9','参考：'+'、'.join(chr(96)+r['key']+'=>@'+chr(96)for r in refs)])
  tail=t.split('\n',4)[4]
  if i<3:
   act=body[i] if isgrp or i else ('轻捷奔跑，银剑掠过松针，跟着布靴。'if n==1 else '一跃踩上朝右的银剑，马上飞出松林悬崖。')
   tail=common+face+air+'\n表演：'+act+'\n声音：'+pitches[i]+t.split('声音：',1)[1]
  elif isgrp:
   tail=common+face+'和人说话时较多用眼神和嘴角，不挤眼、不咧嘴傻笑，保留自然肤色与真实眼神光。'+('\n空间与连续性：'+tail.split('空间与连续性：',1)[1])
  elif any(r['path']==rel(front)for r in refs):tail=face+tail
  h['text']=head+'\n'+tail
 for i,g in enumerate(s['groups']):
  update(g,i,True)
  for t in s['shots']:
   if t['id']in g['shots']:update(t,i,False)
 plan=dict(scope=auth,shots=[dict(id=g['id'],seconds=g['duration'],text=g['text'])for g in s['groups']],subtitles=read(lastcut/'plan.json')['subtitles'])
 save(work/'plan.json',plan)
 policy=read(back(reg))
 allowed=set(map(rel,[mug,front]+outdoor))
 for g in s['groups']+s['shots']:
  for ref in g['refs']:
   if ref['path']not in allowed:continue
   src=ref['path'];f=root/src;identity=sha(f)
   if src in policy['assets']:continue
   assert identity not in policy['review']
   p=work/'packrefs'/f.stem;p.mkdir(parents=True,exist_ok=True)
   (p/'upload').mkdir(exist_ok=True)
   row=dict(file='01_'+f.name,tag='@图片1',kind='image')
   shutil.copy2(f,p/row['file'])
   up=sha(p/shot_pack.upload_copy(p,row))
   assert up not in policy['review']
   use='identity'if src in [rel(front),rel(mug)]else'plate'
   policy['assets'][src]=dict(sha256=identity,upload=up,use=use,bindings=[[ref['key'],ref['role']]])
   policy['allowed'][identity]=[use]
 assert allowed<=set(policy['assets'])
 save(reg,policy);save(pp,d)
 files={r['path']:r['key']for g in s['groups']for r in g['refs']if r['kind']=='image'}
 with sync_playwright()as pw:
  br=pw.chromium.launch(channel='chrome')
  page=br.new_page(viewport={'width':1180,'height':1270})
  html='<meta charset="utf-8"><style>*{box-sizing:border-box;margin:0}body{display:grid;grid-template-columns:repeat(4,1fr);background:#1e2020;color:white;gap:5px;font:14px Microsoft YaHei}img{width:100%;height:174px;object-fit:contain;display:block}</style>'
  for file,key in files.items():html+='<div><img src="'+(root/file).as_uri()+'">'+key+'</div>'
  f=work/'refs.html';f.write_text(html,encoding='utf8')
  page.goto(f.as_uri());page.wait_for_function('()=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
  page.locator('body').screenshot(path=str(work/'refs.jpg'),type='jpeg',quality=94);br.close()
 print(stamp(),'prepared',len(files))
if __name__=='__main__':stage()

