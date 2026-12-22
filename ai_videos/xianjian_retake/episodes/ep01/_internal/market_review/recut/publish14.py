from route14 import *
from deliver14 import test
from publish9 import bs,atomic,link
o=read(out/'edit.json');rec=read(out/'decode.json')
def directory(k):return pg/('ep02_river_mix' if k==2 else 'ep02_market_mix')
def build(k):
 media='all' if k==2 else 'town'
 assert rec['edl']==sha(out/'edit.json')and rec['mix']==sha(out/'mix.json')and rec['source_board']==sha(pg/'ep02_arc_v3/audio_preview.json')
 test(o);src=out/(media+'.mp4');sig=rec[media]['sha'];assert sig==sha(src)
 assert read(out/'listening.json')['episode']==rec['all']['sha']
 dst=directory(k);td=dst/'_internal/frames';td.mkdir(exist_ok=True,parents=True)
 f=dst/(dst.name+'_'+sig[:10]+'.mp4')
 if not f.exists():shutil.copy2(src,f)
 assert sha(f)==sig
 dur=rec[media]['duration'];items=[dict(x)for x in o['items']if x['t']<dur];chapters=[dict(x)for x in o['chapters']if x['t']<dur]
 assert abs(items[-1]['end']-dur)<.001
 for j in range(0,len(items),24):
  subset=items[j:j+24];photos=take(f,[round(i['photoAt']*24)for i in subset])
  for i in subset:
   frame=photos[round(i['photoAt']*24)]
   z=td/(i['shot']+'_'+sig[:6]+'.webp')
   assert cv2.imwrite(str(z),cv2.resize(frame,(512,288),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,91])
   i['image']=rel(z)
  del photos
 start=o['split']/24;clock='%02d:%04.1f'%(start//60,start%60)
 title='第 2 集 · 我也会去 · 剪辑预览' if k==2 else '第 2 集 · 从灶间到鱼市'
 tag='从灶间到鱼市为动态镜头，'+clock+' 起为码头与报急的有声故事板。' if k==2 else '动态剪辑 · 逍遥替婶婶去买虾，在井边听到一件怪事。'
 notes=[dict(title='沿路看',items=['秀兰打趣姐姐，香兰这才开口请婶侄来喝粥。','小虎刚追问明天能不能掏鸟窝，一旁的摊主就拿他作榜样。','鱼嫂说没虾，逍遥转头望向渔船。'])]
 if k==2 and not rec['wharf']:
  tag+=' 问虾一句暂用字幕。'
  notes.append(dict(title='码头问虾',items=[clock+' 逍遥问「张四哥，今天有鲜虾吗？」这一句暂用字幕。张四回答时恢复对白。']))
 notes.append(dict(title='场次与版本',items=['按剧情播放，保留原场镜号便于对照。','对照上一剪可看到这次略去的买果子一段。']))
 links=[dict(label='只看动态部分' if k==2 else '看至香兰报急',href=link(directory(3-k))),dict(label='对照上一剪',href=link(pg/('ep02_river_cut'if k==2 else 'ep02_river_market'))),dict(label='原分集故事板',href=link(pg/'ep02_arc_v3')+'&audio=1')]
 doc=dict(title=title,lang='zh',version=dst.name,part='ep02',video=rel(f),sha256=sig,duration=dur,tagline=tag,chapters=chapters,items=items,links=links,notes=notes)
 atomic(dst/'preview.json',doc)
 print(dst.name,len(chapters),len(items),sig[:12],flush=True)
def nav():
 assert read(out/'screen.json')['sha']==rec['all']['sha']and read(out/'screen.json')['result']['conclusion'].lstrip('*').startswith('通过')
 assert not read(out/'browser14.json')['errors']
 for path in (bs/'review_navigation.json',bs/'continuity.json'):
  original=path.read_bytes();d=json.loads(original.decode('utf-8-sig'));before=sha(path)
  for k,sid,old in [(2,'s7-s22','ep02_river_cut'),(1,'s7-s16','ep02_river_market')]:
   j=next(x for x in d['sceneCuts'] if x['id']==sid and x.get('part')=='ep02')
   assert j['path'].split('/')[-1]in [old,directory(k).name]
   j.update(path=rel(directory(k)),title='第 2 集 · '+('我也会去 · 剪辑预览' if k==2 else '灶间到鱼市 · 动态剪辑'))
  backup=out/('before_'+before[:7]+'_'+path.name)
  if not backup.exists():backup.write_bytes(original)
  atomic(path,d,original)
  print('nav',path.name,flush=True)
if __name__=='__main__':
 if 'nav'in sys.argv:nav()
 else:
  for k in [2,1]:build(k)
