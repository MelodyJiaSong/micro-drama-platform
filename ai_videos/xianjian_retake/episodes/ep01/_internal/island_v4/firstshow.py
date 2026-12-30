from act import *
def publish_inn():
 h=sha(res);c=rd(G/'checkact.json');q=rd(G/'timeline.json')
 assert h==c['sha'] and c['black']==[3115] and not c['holds']and c['frames']==8319
 assert rd(G/'transcripts/master.start.json')['video']==h
 assert (rd(G/'nativecuts.json')['conclusion']).startswith('通过')
 a=rd(G/'supplement.json');assert a['result'].startswith('通过') and a['sha']==h and a['thread']==rd(G/'nativewhole.json')['thread']
 for z in [rd(G/'nativecuts.json'),a]:
  assert all(sha(R/f)==dig for f,dig in rd(R/z['evidence'])['refs'].items())
 if rd(one/'preview.json')['sha256']==h:return
 assert qa==rd(one/'preview.json')and rd(G/'edit.json')['fingerprint']==qa['sha256']
 assert all('crop'not in fx and sha(R/file)==dig for file,j,n,fx,dig in rd(G/'edit.json')['sources'])
 log=dict(film=h,frames=8319,format='1280x720/24',captions=84,edits=[
 dict(range=[3272,3544],minimum='1280x720',problem='原条背袋，后续放大丢掉逍遥和老板娘的关系。新条中间多出一个相同的首领。',use='补拍全幅从迎客保留到随从转身，接同场首领近景反打后回全景，脚步不断。近景为原生画幅水平翻转以保持视线。',limits='婶婶离开长廊时省略了走完余下几步。'),
 dict(range=[4792,5373],minimum='1280x720',problem='切远切近并截出鞋尖，挤掉了逍遥的反应。',use='前半段原条全幅。后半由原条中景承接到第一轮补拍的同向近景，先撒赖、后拒绝、再回身。',omit='舍弃第一条反向院门和第二条坐姿过高的全景，清除两端重叠的残句。'),
 dict(range=[6824,7049],minimum='1280x720',problem='没有听到、走过去、蹲下的完整表演，首次补拍壶口多出侧嘴。',use='用第二次提壶全幅连续镜头，保留停步到蹲下，酒壶为顶口。')],review=['nativecuts.json','nativewhole.json','supplement.json'],humanLock=False)
 save(G/'review.json',log)
 for n,again,note in [(2,False,'迎客全景可用，移除重影部分，另用首领反打。'),(3,False,'仅选约10.4秒后转身讨酒的同向双人镜头。'),(3,True,'未选。门柱方向正确，坐姿比前后高。'),(5,False,'未选。酒壶多出侧流嘴。'),(5,True,'选用入画、停步、走近、蹲下的长镜头。')]:
  p=take(n,again);m=p.parent/'review.md'
  if not m.exists():m.write_text('# 客栈补拍选用记录\n\n'+note+'\n\n结论对应 '+p.name+'。已核对画面、同期声和远程转写。\n','utf8')
 pictures(q['items'],one,h,res);validate(q,8319);assert rd(one/'preview.json')==qa
 save(G/'before.json',qa)
 install(one,res,q)
 save(G/'published.json',q);print(h,one,len(q['items']))
if __name__=='__main__':publish_inn()
