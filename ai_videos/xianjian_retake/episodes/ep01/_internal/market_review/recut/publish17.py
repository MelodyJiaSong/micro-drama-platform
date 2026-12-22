from touch17 import *
from publish9 import bs,atomic,link
rec=read(out/'verified_all.json');o=read(out/'edit.json')
src=out/'all.mp4';sig=rec['sha'];dst=pg/'ep02_river_soft'
def build():
 check(o);assert sha(src)==sig and rec['edl']==sha(out/'edit.json') and rec['mix']==sha(out/'mix.json')and rec['picture']==sha(out/'picture.json')
 td=dst/'_internal/frames';td.mkdir(exist_ok=True,parents=True)
 f=dst/('ep02_'+sig[:12]+'.mp4')
 if not f.exists():shutil.copy2(src,f)
 assert sha(f)==sig
 items=copy.deepcopy(o['items'])
 for j in range(0,len(items),20):
  subset=items[j:j+20];images=take(f,[round(x['photoAt']*24) for x in subset])
  for x in subset:
   z=td/(x['shot']+'_'+sig[:8]+'.webp')
   frame=images[round(x['photoAt']*24)]
   assert cv2.imwrite(str(z),cv2.resize(frame,(512,288),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,91])
   x['image']=rel(z);x.pop('flag',None)
  del images
 notes=[dict(title='沿路看',items=['婶婶叫逍遥买虾。市场要是没货，就去问船家。','井边说起小虎为父求药，逍遥听了，自己也许下诺言。','两位船家都去过仙灵岛，说的却是两回事。']),dict(title='本次剪辑',items=['晨光、院门、井边、鱼摊和河岸采用短叠化。转场从下一场画面开始出现时计入下一段。','720p · 24 帧 · 立体声 · 中文字幕。整集待审，尚未锁片。'])]
 links=[dict(label='对照上一剪',href=link(pg/'ep02_river_flow')),dict(label='下一集 · 仙灵岛 · 有声故事板',href=link(pg/'ep03_arc_v4')+'&audio=1')]
 doc=dict(title='第 2 集 · 我也会去',lang='zh',version=dst.name,part='ep02',video=rel(f),sha256=sig,duration=rec['duration'],tagline='转场精剪 · 待审　从灶间买虾的嘱托，到香兰带来的急讯。',chapters=o['chapters'],items=items,navigation=links,notes=notes)
 atomic(dst/'preview.json',doc)
 print(len(doc['chapters']),len(items),f,flush=True)
def nav():
 assert read(out/'screen.json')['sha']==sig and read(out/'screen.json')['result']['conclusion'].strip('*').startswith('通过')
 assert read(out/'listening.json')['episode']==sig
 browser=read(out/'browser15.json');assert not browser['errors']and read(dst/'preview.json')['video']in browser['checked'][dst.name][2]
 for path in (bs/'review_navigation.json',bs/'continuity.json'):
  original=path.read_bytes();d=json.loads(original.decode('utf-8-sig'));before=sha(path)
  j=next(x for x in d['sceneCuts']if x['id']=='s7-s22' and x.get('part')=='ep02')
  assert j['path'].split('/')[-1]in ['ep02_river_flow',dst.name],j
  j.update(path=rel(dst),title='第 2 集 · 我也会去 · 转场精剪')
  backup=out/('before_'+before[:7]+'_'+path.name)
  if not backup.exists():backup.write_bytes(original)
  atomic(path,d,original)
  print('nav',path.name,flush=True)
if __name__=='__main__':
 if 'nav' in sys.argv:nav()
 else:build()

