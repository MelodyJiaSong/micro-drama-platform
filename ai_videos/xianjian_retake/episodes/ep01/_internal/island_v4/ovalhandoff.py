from ovalstory import *
import sys
sys.path.insert(0,str(R))
from tools.production_checklist import ProductionChecklist
def mark_archive():
 c=ProductionChecklist()
 s=rd(U/'selection.json'); manifest=Z/'audio_preview.json'
 assert sha(manifest)==s['board']==rd(U/'viewcheck.json')['board']==rd(U/'tested.json')['board']
 assert not s['video_refs'] and not s['motion_refs'] and not s['allow_submission']
 assert [i['image']for i in rd(manifest)['items']if i['referencePacks']]==[r['src']for r in s['candidates']]
 x=E/'EP03-review.md'
 old=x.read_text('utf-8')
 base='http://127.0.0.1:8766'
 doc=f"""## 林战重排 · 本轮审看

[16 张椭圆分镜]({base+s['main']})　·　[5 张候选参考]({base+s['main'].replace('&audio=1','&audio=1&view=references')})　·　[Blender 动作版]({base+s['motion']})　·　[实机扑击和风咒]({base+s['game']})

椭圆只标人物位置。K01 看两只小妖的距离，K04 看树如何隔开第二扑，K09 看大妖从哪儿出来，K11 留出风咒路径，K14 看最后一鞭的距离。各段只选择需要的构图，不要求模型逐张模仿。其余 11 张只供审看。

[可编辑工程和视频](previews/ep03_grove_oval/blender_24s.zip)里的黄衣替身只演节奏。24 秒内有借树、横刀、风咒受击和两次追击。动作参考改编自 [Das Morton 的居合演示](https://commons.wikimedia.org/wiki/File:Iaido_2.webm)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）和 [ColoradoKarateClub 的基本功演示](https://commons.wikimedia.org/wiki/File:Kihon_for_the_6th_kyu_test.ogv)（[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)）。在 Blender 中重定向关节运动，重排步法和攻防。

本轮未经出片确认。Blender 视频、此前的白模、旧分镜和已拍林战均不进入候选参考。下方其他版本涉及林战的部分仅存档。

"""
 if '林战重排 · 本轮审看'not in old:
  idx=old.index('\n')+1;assert old==x.read_text('utf8')
  x.write_text(old[:idx]+'\n'+doc+old[idx:].lstrip('\n'),encoding='utf8')
 f=A/'_internal/review_navigation.json';n=rd(f);sh=sha(f)
 for r in n['scenePreviews']:
  if r['path'].split('/')[-1]in ['ep03_shore_and_grove','ep03_motion_v1','ep05_passage_s33','ep05_passage_s32'] and not r['title'].startswith('旧版'):r['title']='旧版 · '+r['title']
 if n!=rd(f):
  t=f.with_suffix('.oval.tmp');wr(t,n);assert sha(f)==sh;t.replace(f)
 current=D/'production_checklist.json';before=sha(current);state=c.load(D)
 if rel(I/'reed5/production/approval.json')in state['items']['release'].get('evidence',{}):
  backup=U/'before_checklist.json'
  if not backup.exists():shutil.copyfile(current,backup)
  assert before==sha(backup)==sha(current)
  scope=U/'scope.json'
  wr(scope,dict(kind='picture_review',name='林战重排',approval='未确认，禁止提交',stills=[k['src']for k in s['candidates']],excluded=['旧版林战','动作视频','白模','其他审看图'],allow_submission=False))
  assert before==sha(current)
  c.bind(D,[rel(f)for f in [scope,U/'selection.json',manifest,*[R/k['src']for k in s['candidates']]]])
  state=c.load(D);assert state['items']['release']['status']=='pending'
  c.current(D,state)
  print('旧版授权已存档，新版只供看图。')
 else:print('保留现有清单')
if __name__=='__main__':mark_archive()
